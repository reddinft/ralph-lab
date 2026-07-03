#!/usr/bin/env python3
"""
Cross-judge validation for ReddiRalph.

Re-scores existing run directories with alternative LLM judges (GPT, Mistral, etc.)
and writes judge_result_<model_slug>.json alongside the original judge_result.json.
Results are recorded to scores.db for correlation analysis.

Usage:
    python cross_judge.py --judge openai/gpt-4o --runs 50 --sample stratified
    python cross_judge.py --judge mistral/mistral-large-latest --all
    python cross_judge.py --analyze   # print correlation table
"""

import argparse
import json
import os
import random
import re
import sqlite3
import sys
import math
from pathlib import Path
from typing import Optional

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


def model_slug(model: str) -> str:
    """Convert model name to a filesystem-safe slug."""
    return re.sub(r'[^a-zA-Z0-9]', '_', model)


def load_rubric(rubric_name: str) -> str:
    rubric_path = RALPH_LAB_DIR / "rubrics" / f"{rubric_name}.md"
    if rubric_path.exists():
        return rubric_path.read_text()
    return "Score the submission on correctness, completeness, code quality, and robustness (0-10 each)."


def collect_submitted_files(run_dir: Path) -> str:
    """Collect all submitted output files for judging."""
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
    if not parts: raise ValueError("no_output_files")
    return "\n\n".join(parts)


def load_task_description(run_dir: Path, task_name: str) -> str:
    task_dir = RALPH_LAB_DIR / "tasks" / task_name
    prompt_file = task_dir / "PROMPT.md"
    if prompt_file.exists():
        return prompt_file.read_text()[:2000]
    return f"Complete the task: {task_name}"


def call_judge(model: str, prompt: str, system: str) -> dict:
    """Call the appropriate LLM judge API."""
    provider = model.split("/")[0] if "/" in model else "openai"
    model_name = model.split("/", 1)[1] if "/" in model else model

    if provider == "openai" or model_name.startswith("gpt"):
        return call_openai(model_name, prompt, system)
    elif provider == "mistral" or "mistral" in model_name.lower():
        return call_mistral(model_name, prompt, system)
    elif provider == "anthropic" or "claude" in model_name.lower():
        return call_anthropic(model_name, prompt, system)
    else:
        raise ValueError(f"Unknown provider for model: {model}")


def call_openai(model: str, prompt: str, system: str) -> dict:
    import openai
    key = os.environ.get("OPENAI_API_KEY") or _op_read("op://OpenClaw/OpenAI API Credentials/credential")
    client = openai.OpenAI(api_key=key)
    # Newer OpenAI models (o-series, gpt-5.x) use max_completion_tokens
    use_completion_tokens = any(x in model for x in ["o1", "o3", "o4", "gpt-5", "5."])
    kwargs = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ]
    }
    if use_completion_tokens:
        kwargs["max_completion_tokens"] = 1024
    else:
        kwargs["max_tokens"] = 1024
        kwargs["temperature"] = 0.0
    response = client.chat.completions.create(**kwargs)
    raw = response.choices[0].message.content.strip()
    # Strip markdown code fences if present
    raw = re.sub(r"^```(?:json)?\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    raw = raw.strip()
    return json.loads(raw)


def call_mistral(model: str, prompt: str, system: str) -> dict:
    import requests
    key = os.environ.get("MISTRAL_API_KEY") or _op_read("op://OpenClaw/Mistral API Credentials/credential")
    resp = requests.post(
        "https://api.mistral.ai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "temperature": 0.0,
            "max_tokens": 1024,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ]
        },
        timeout=60
    )
    resp.raise_for_status()
    raw = resp.json()["choices"][0]["message"]["content"].strip()
    raw = re.sub(r"^```(?:json)?\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    raw = raw.strip()
    return json.loads(raw)


def call_anthropic(model: str, prompt: str, system: str) -> dict:
    import anthropic
    key = os.environ.get("ANTHROPIC_API_KEY") or _op_read("op://OpenClaw/Anthropic API Credentials/credential")
    client = anthropic.Anthropic(api_key=key)
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )
    raw = response.content[0].text.strip()
    return json.loads(raw)


def _op_read(path: str) -> str:
    import subprocess
    result = subprocess.run(["op", "read", path], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"1Password read failed: {result.stderr}")
    return result.stdout.strip()


def get_all_run_dirs() -> list[tuple[Path, dict]]:
    """Walk runs/ and return all dirs that have a judge_result.json."""
    runs_dir = RALPH_LAB_DIR / "runs"
    results = []
    for task_dir in sorted(runs_dir.iterdir()):
        if not task_dir.is_dir():
            continue
        for model_dir in sorted(task_dir.iterdir()):
            if not model_dir.is_dir():
                continue
            for run_dir in sorted(model_dir.iterdir()):
                if not run_dir.is_dir():
                    continue
                judge_file = run_dir / "judge_result.json"
                meta_file = run_dir / "meta.json"
                if judge_file.exists() and meta_file.exists():
                    try:
                        meta = json.loads(meta_file.read_text())
                        judge = json.loads(judge_file.read_text())
                        results.append((run_dir, {**meta, "original_score": judge.get("total_score")}))
                    except Exception:
                        pass
    return results


def stratified_sample(all_runs: list, n: int) -> list:
    """Sample n runs stratified by task_type to ensure coverage."""
    by_type = {}
    for run_dir, meta in all_runs:
        tt = meta.get("task_type", "unknown")
        by_type.setdefault(tt, []).append((run_dir, meta))

    # Allocate slots proportionally, minimum 3 per type
    total = len(all_runs)
    sampled = []
    per_type = max(3, n // len(by_type))
    for tt, runs in by_type.items():
        take = min(per_type, len(runs))
        sampled.extend(random.sample(runs, take))

    random.shuffle(sampled)
    return sampled[:n]


def judge_run_with_model(run_dir: Path, meta: dict, judge_model: str) -> Optional[dict]:
    """Score a single run with the given judge model. Returns None if already scored."""
    slug = model_slug(judge_model)
    out_file = run_dir / f"judge_result_{slug}.json"

    if out_file.exists():
        return json.loads(out_file.read_text())  # already done

    task_name = meta.get("task", run_dir.parent.parent.name)
    task_type = meta.get("task_type", "code")
    rubric_name = "reasoning" if task_type in ("mmlu", "math", "instruction-following") else "code"

    task_desc = load_task_description(run_dir, task_name)
    rubric = load_rubric(rubric_name)

    # Skip runs with no output files
    try:
        submitted = collect_submitted_files(run_dir)
    except ValueError:
        return None

    prompt = JUDGE_PROMPT_TEMPLATE.format(
        task_description=task_desc,
        rubric_content=rubric,
        submitted_files=submitted
    )

    try:
        result = call_judge(judge_model, prompt, JUDGE_SYSTEM)
        result["judge_model"] = judge_model
        result["run_dir"] = str(run_dir)
        result["task"] = task_name
        result["task_type"] = task_type
        result["original_model"] = meta.get("model")
        result["original_score"] = meta.get("original_score")
        out_file.write_text(json.dumps(result, indent=2))
        return result
    except json.JSONDecodeError as e:
        print(f"  ⚠️  JSON parse error for {run_dir.name}: {e}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"  ❌ Error judging {run_dir.name}: {e}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"  ❌ Error judging {run_dir.name}: {e}", file=sys.stderr)
        return None


def analyze_correlation(judge_model: str = None):
    """Print correlation table between original Sonnet scores and cross-judge scores."""
    all_runs = get_all_run_dirs()
    slug = model_slug(judge_model) if judge_model else None

    print(f"\n{'='*60}")
    print("CROSS-JUDGE CORRELATION ANALYSIS")
    print(f"{'='*60}\n")

    # Collect paired scores by task type
    by_type = {}
    for run_dir, meta in all_runs:
        # Find all cross-judge results
        patterns = [f"judge_result_{s}.json" for s in ([slug] if slug else [])]
        if not slug:
            patterns = [f.name for f in run_dir.glob("judge_result_*.json")]

        for pattern in patterns:
            xj_file = run_dir / (pattern if pattern.endswith(".json") else pattern)
            if not xj_file.exists():
                continue
            try:
                xj = json.loads(xj_file.read_text())
                orig_score = meta.get("original_score")
                xj_score = xj.get("total_score")
                if orig_score is None or xj_score is None:
                    continue
                tt = meta.get("task_type", "unknown")
                jm = xj.get("judge_model", pattern)
                key = (tt, jm)
                by_type.setdefault(key, []).append((orig_score, xj_score))
            except Exception:
                pass

    if not by_type:
        print("No cross-judge results found. Run with --judge <model> first.")
        return

    # Compute Pearson r per task type per judge
    print(f"{'Task type':<25} {'Judge model':<35} {'n':>5} {'r':>8} {'mean_orig':>10} {'mean_xj':>10} {'mean_delta':>11}")
    print("-" * 100)

    all_orig, all_xj = [], []
    for (tt, jm), pairs in sorted(by_type.items()):
        n = len(pairs)
        if n < 3:
            continue
        xs = [p[0] for p in pairs]
        ys = [p[1] for p in pairs]
        mx, my = sum(xs)/n, sum(ys)/n
        all_orig.extend(xs)
        all_xj.extend(ys)
        num = sum((x-mx)*(y-my) for x,y in zip(xs,ys))
        denom = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
        r = num/denom if denom > 0 else float('nan')
        delta = my - mx
        print(f"  {tt:<23} {jm:<35} {n:>5} {r:>8.3f} {mx:>10.2f} {my:>10.2f} {delta:>+11.2f}")

    # Overall
    if all_orig:
        n = len(all_orig)
        mx, my = sum(all_orig)/n, sum(all_xj)/n
        num = sum((x-mx)*(y-my) for x,y in zip(all_orig,all_xj))
        denom = math.sqrt(sum((x-mx)**2 for x in all_orig) * sum((y-my)**2 for y in all_xj))
        r = num/denom if denom > 0 else float('nan')
        print(f"\n  {'OVERALL':<23} {'(all judges)':<35} {n:>5} {r:>8.3f} {mx:>10.2f} {my:>10.2f} {my-mx:>+11.2f}")

    print(f"\n  Interpretation: r > 0.90 = strong agreement, > 0.95 = very strong")
    print(f"  mean_delta > 0 = cross-judge scores higher than Sonnet; < 0 = lower")


def main():
    parser = argparse.ArgumentParser(description="Cross-judge validation for ReddiRalph")
    parser.add_argument("--judge", help="Judge model e.g. openai/gpt-4o, mistral/mistral-large-latest")
    parser.add_argument("--runs", type=int, default=50, help="Number of runs to score (default 50)")
    parser.add_argument("--sample", choices=["stratified", "random", "all"], default="stratified")
    parser.add_argument("--all", action="store_true", help="Score all runs (overrides --runs)")
    parser.add_argument("--analyze", action="store_true", help="Print correlation table and exit")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)

    if args.analyze:
        analyze_correlation(args.judge)
        return

    if not args.judge:
        parser.error("--judge is required unless --analyze is specified")

    print(f"Cross-judge validation: {args.judge}")
    all_runs = get_all_run_dirs()
    print(f"  Found {len(all_runs)} scored runs total")

    if args.all or args.sample == "all":
        to_score = all_runs
    elif args.sample == "stratified":
        to_score = stratified_sample(all_runs, args.runs)
    else:
        to_score = random.sample(all_runs, min(args.runs, len(all_runs)))

    # Filter out already-scored
    slug = model_slug(args.judge)
    remaining = [(d, m) for d, m in to_score if not (d / f"judge_result_{slug}.json").exists()]
    already = len(to_score) - len(remaining)
    print(f"  Target: {len(to_score)} | Already done: {already} | To score: {len(remaining)}")

    success, failed = 0, 0
    for i, (run_dir, meta) in enumerate(remaining, 1):
        task = meta.get("task", "?")
        model = meta.get("model", "?")
        orig = meta.get("original_score", "?")
        print(f"  [{i}/{len(remaining)}] {task} / {model} (Sonnet: {orig}) ... ", end="", flush=True)
        result = judge_run_with_model(run_dir, meta, args.judge)
        if result:
            xj_score = result.get("total_score", "?")
            delta = f"{xj_score - orig:+.1f}" if isinstance(orig, (int, float)) and isinstance(xj_score, (int, float)) else "?"
            print(f"{args.judge.split('/')[-1]}: {xj_score} (Δ{delta})")
            success += 1
        else:
            print("FAILED")
            failed += 1

    print(f"\n  Done: {success} scored, {failed} failed")
    print(f"\nRun 'python cross_judge.py --analyze --judge {args.judge}' for correlation report")


if __name__ == "__main__":
    main()
