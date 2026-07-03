#!/usr/bin/env python3
"""
Targeted cross-judge validation for instruction-following runs.
Uses gpt-5.4 as alternative judge. Balanced sample: up to 20 cloud + 20 local runs.
"""

import json
import os
import re
import random
import sqlite3
import math
import sys
from pathlib import Path

RALPH_LAB_DIR = Path(__file__).parent.resolve()
DB_PATH = RALPH_LAB_DIR / "scores.db"

JUDGE_SYSTEM = """You are an expert AI evaluator. You evaluate AI agent submissions objectively and fairly.
Respond with ONLY valid JSON — no markdown, no explanation outside the JSON."""

JUDGE_PROMPT_TEMPLATE = """You are evaluating an AI agent's completed work. Score it on these dimensions:

TASK: {task_description}

RUBRIC:
{rubric_content}

SUBMITTED FILES:
{submitted_files}

Respond with ONLY valid JSON (no markdown code blocks, no extra text):
{{
  "total_score": 7.5,
  "dimensions": {{
    "correctness": 8,
    "completeness": 7,
    "code_quality": 8,
    "robustness": 7
  }},
  "reasoning": "brief explanation",
  "pass": true
}}

Rules:
- total_score is 0-10
- pass is true if total_score >= 6.0
- If no files were submitted, score everything 0
- Be strict but fair
"""

CLOUD_MODELS = {"claude-sonnet-4-6", "claude-3-7-sonnet-20250219", "gpt-4o", "gpt-4-turbo"}
JUDGE_MODEL = "gpt-5.4"
JUDGE_SLUG = "openai_gpt_5_4"


def load_rubric(rubric_name: str) -> str:
    rubric_path = RALPH_LAB_DIR / "rubrics" / f"{rubric_name}.md"
    if rubric_path.exists():
        return rubric_path.read_text()
    return "Score the submission on correctness, completeness, code quality, and robustness (0-10 each)."


def load_task_description(task_name: str) -> str:
    task_dir = RALPH_LAB_DIR / "tasks" / task_name
    prompt_file = task_dir / "PROMPT.md"
    if prompt_file.exists():
        return prompt_file.read_text()[:2000]
    return f"Complete the task: {task_name}"


def collect_submitted_files(run_dir: Path) -> str:
    skip = {"run.log", "meta.json", "judge_result.json", "test_result.json", ".gitkeep"}
    skip_patterns = {"judge_result_", "test_result"}
    parts = []
    for f in sorted(run_dir.iterdir()):
        if f.name in skip or f.suffix in {".pyc"} or any(f.name.startswith(p) for p in skip_patterns):
            continue
        if f.is_file() and f.suffix in {".py", ".sql", ".json", ".md", ".txt", ".ts", ".js"}:
            try:
                parts.append(f"=== {f.name} ===\n{f.read_text()[:3000]}")
            except Exception:
                pass
    if not parts:
        raise ValueError("no_output_files")
    return "\n\n".join(parts)


def call_openai(model: str, prompt: str, system: str) -> dict:
    import openai
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY not set")
    client = openai.OpenAI(api_key=key)
    kwargs = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "max_completion_tokens": 1024,
    }
    response = client.chat.completions.create(**kwargs)
    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```(?:json)?\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    return json.loads(raw.strip())


def judge_run(run_dir: Path, task: str, task_type: str, orig_score: float, model: str) -> dict | None:
    out_file = run_dir / f"judge_result_{JUDGE_SLUG}.json"
    if out_file.exists():
        return json.loads(out_file.read_text())

    rubric = load_rubric("reasoning")
    task_desc = load_task_description(task)
    try:
        submitted = collect_submitted_files(run_dir)
    except ValueError:
        print("  ⚠️  No output files, skipping")
        return None

    prompt = JUDGE_PROMPT_TEMPLATE.format(
        task_description=task_desc,
        rubric_content=rubric,
        submitted_files=submitted
    )

    try:
        result = call_openai(JUDGE_MODEL, prompt, JUDGE_SYSTEM)
        result["judge_model"] = f"openai/{JUDGE_MODEL}"
        result["run_dir"] = str(run_dir)
        result["task"] = task
        result["task_type"] = task_type
        result["original_model"] = model
        result["original_score"] = orig_score
        out_file.write_text(json.dumps(result, indent=2))
        return result
    except json.JSONDecodeError as e:
        print(f"  ⚠️  JSON parse error: {e}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"  ❌ Error: {e}", file=sys.stderr)
        return None


def get_if_runs():
    db = sqlite3.connect(str(DB_PATH))
    rows = db.execute("""
        SELECT task, task_type, model, total_score, run_dir
        FROM runs
        WHERE task_type = 'instruction-following'
          AND run_dir IS NOT NULL
          AND total_score IS NOT NULL
        ORDER BY model, task
    """).fetchall()
    db.close()
    return rows


def pearson_r(xs, ys):
    n = len(xs)
    if n < 2:
        return float('nan')
    mx, my = sum(xs)/n, sum(ys)/n
    num = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    denom = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return num/denom if denom > 0 else float('nan')


def analyze(pairs_by_group: dict):
    print(f"\n{'='*70}")
    print("CROSS-JUDGE RESULTS: instruction-following (gpt-5.4 vs Sonnet)")
    print(f"{'='*70}\n")
    print(f"{'Group':<35} {'n':>4} {'r':>7} {'Sonnet avg':>10} {'GPT-5.4 avg':>12} {'delta':>8}")
    print("-" * 80)

    all_orig, all_xj = [], []
    for group, pairs in sorted(pairs_by_group.items()):
        n = len(pairs)
        xs = [p[0] for p in pairs]
        ys = [p[1] for p in pairs]
        r = pearson_r(xs, ys)
        mx, my = sum(xs)/n, sum(ys)/n
        delta = my - mx
        all_orig.extend(xs)
        all_xj.extend(ys)
        print(f"  {group:<33} {n:>4} {r:>7.3f} {mx:>10.2f} {my:>12.2f} {delta:>+8.2f}")

    if all_orig:
        n = len(all_orig)
        r = pearson_r(all_orig, all_xj)
        mx, my = sum(all_orig)/n, sum(all_xj)/n
        print(f"\n  {'OVERALL':<33} {n:>4} {r:>7.3f} {mx:>10.2f} {my:>12.2f} {my-mx:>+8.2f}")

    print(f"\n  Key: delta>0 = gpt-5.4 scores higher than Sonnet")
    return all_orig, all_xj


def main():
    random.seed(42)
    rows = get_if_runs()

    cloud_runs = [(t, tt, m, s, d) for t, tt, m, s, d in rows if m in CLOUD_MODELS and Path(d).exists()]
    local_runs = [(t, tt, m, s, d) for t, tt, m, s, d in rows if m not in CLOUD_MODELS and Path(d).exists()]

    print(f"Found {len(cloud_runs)} cloud IF runs, {len(local_runs)} local IF runs")

    # Balance: up to 20 each
    sample_cloud = random.sample(cloud_runs, min(20, len(cloud_runs)))
    sample_local = random.sample(local_runs, min(20, len(local_runs)))
    to_score = sample_cloud + sample_local

    # Check already done
    slug = JUDGE_SLUG
    already = [(t, tt, m, s, d) for t, tt, m, s, d in to_score
               if (Path(d) / f"judge_result_{slug}.json").exists()]
    remaining = [(t, tt, m, s, d) for t, tt, m, s, d in to_score
                 if not (Path(d) / f"judge_result_{slug}.json").exists()]

    print(f"Target: {len(to_score)} | Already done: {len(already)} | To score: {len(remaining)}")

    success, failed = 0, 0
    for i, (task, task_type, model, orig_score, run_dir) in enumerate(remaining, 1):
        routing = "☁️ cloud" if model in CLOUD_MODELS else "💻 local"
        print(f"  [{i}/{len(remaining)}] {model} ({routing}) Sonnet={orig_score} ... ", end="", flush=True)
        result = judge_run(Path(run_dir), task, task_type, orig_score, model)
        if result:
            xj = result.get("total_score", "?")
            delta = f"{xj - orig_score:+.1f}" if isinstance(xj, (int, float)) else "?"
            print(f"gpt-5.4={xj} (Δ{delta})")
            success += 1
        else:
            print("FAILED")
            failed += 1

    print(f"\nDone: {success} scored, {failed} failed")

    # Collect all scored pairs for analysis
    all_scored = to_score + [(t, tt, m, s, d) for t, tt, m, s, d in rows
                              if (t, tt, m, s, d) not in to_score
                              and (Path(d) / f"judge_result_{slug}.json").exists()]

    pairs_cloud = []
    pairs_local = []
    pairs_by_model = {}

    all_to_analyze = cloud_runs + local_runs
    for task, task_type, model, orig_score, run_dir in all_to_analyze:
        xj_file = Path(run_dir) / f"judge_result_{slug}.json"
        if not xj_file.exists():
            continue
        try:
            xj = json.loads(xj_file.read_text())
            xj_score = xj.get("total_score")
            if xj_score is None:
                continue
            routing = "cloud" if model in CLOUD_MODELS else "local"
            if routing == "cloud":
                pairs_cloud.append((orig_score, xj_score))
            else:
                pairs_local.append((orig_score, xj_score))
            pairs_by_model.setdefault(f"{routing}:{model}", []).append((orig_score, xj_score))
        except Exception:
            pass

    groups = {"cloud (Sonnet 4.6)": pairs_cloud, "local (all models)": pairs_local}
    groups.update(pairs_by_model)

    all_orig, all_xj = analyze(groups)

    # Cloud vs local gap analysis
    if pairs_cloud and pairs_local:
        cloud_sonnet_avg = sum(p[0] for p in pairs_cloud) / len(pairs_cloud)
        local_sonnet_avg = sum(p[0] for p in pairs_local) / len(pairs_local)
        cloud_gpt54_avg = sum(p[1] for p in pairs_cloud) / len(pairs_cloud)
        local_gpt54_avg = sum(p[1] for p in pairs_local) / len(pairs_local)

        print(f"\n{'='*70}")
        print("LOCAL vs CLOUD GAP ANALYSIS (instruction-following)")
        print(f"{'='*70}")
        print(f"\n  {'Metric':<35} {'Sonnet judge':>12} {'GPT-5.4 judge':>14} {'Match?':>8}")
        print(f"  {'-'*70}")
        gap_sonnet = cloud_sonnet_avg - local_sonnet_avg
        gap_gpt54 = cloud_gpt54_avg - local_gpt54_avg
        direction_match = "✅" if (gap_sonnet > 0) == (gap_gpt54 > 0) else "❌"
        print(f"  {'Cloud avg':<35} {cloud_sonnet_avg:>12.2f} {cloud_gpt54_avg:>14.2f}")
        print(f"  {'Local avg':<35} {local_sonnet_avg:>12.2f} {local_gpt54_avg:>14.2f}")
        print(f"  {'Cloud - Local gap':<35} {gap_sonnet:>+12.2f} {gap_gpt54:>+14.2f} {direction_match:>8}")
        print(f"\n  Direction agreement: {direction_match}")
        if direction_match == "✅":
            print(f"  → Both judges confirm cloud > local on instruction-following")
            print(f"  → Tier 3 routing cross-validated ✅")
        else:
            print(f"  → Judges DISAGREE on direction — investigate further")


if __name__ == "__main__":
    main()
