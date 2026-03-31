#!/usr/bin/env python3
"""
Batch judge all Wave 4 runs, then import to DB and print scoreboard.

Usage:
  python3 scripts/batch_judge_wave4.py
  python3 scripts/batch_judge_wave4.py --dry-run
  python3 scripts/batch_judge_wave4.py --import-only   # skip judging, just import existing results
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

RALPH_DIR = Path(__file__).parent.parent.resolve()
PYTHON = "/Users/loki/.pyenv/versions/3.14.3/bin/python3"
CUTOFF_META = RALPH_DIR / "runs/sql-generation-hard/qwen3_8b/20260329_073845/meta.json"

TASK_TYPE_RUBRIC = {
    "sql": "code",
    "structured-output": "code",
    "debugging": "code",
    "code": "code",
    "instruction-following": "code",
    "algorithm": "code",
    "data_generation": "code",
    "math": "reasoning",
}

TASK_TYPE_TO_TASK = {
    "sql": "sql-generation-hard",
    "structured-output": "json-schema",
    "debugging": "bug-finding-hard",
    "code": "fizzbuzz",
    "instruction-following": "instruction-following",
    "algorithm": "algorithmic-hard",
    "data_generation": "json-transform",
    "math": "math-solver",
}

# Task directories to EXCLUDE from Wave 4 import.
# These were run as part of early wave4 experiments but are NOT part of the
# 4-strategy × 6-task-type matrix. Including them contaminates the code task type.
EXCLUDED_TASK_DIRS = {"json-transform", "math-solver"}


def get_cutoff_time():
    return CUTOFF_META.stat().st_mtime


def find_wave4_runs():
    cutoff = get_cutoff_time()
    runs = []
    for f in sorted(RALPH_DIR.glob("runs/*/*/*/meta.json")):
        if f.stat().st_mtime <= cutoff:
            continue
        # Exclude task directories that are not part of the 4-strategy matrix
        task_dir = f.parent.parent.parent.name  # runs/<task>/<model>/<ts>/meta.json
        if task_dir in EXCLUDED_TASK_DIRS:
            continue
        try:
            d = json.loads(f.read_text())
        except Exception:
            continue
        if not d.get("strategy"):
            continue
        runs.append((f.parent, d))
    return runs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--import-only", action="store_true", help="Skip judging, only import existing judge_result.json")
    args = parser.parse_args()

    runs = find_wave4_runs()
    print(f"Wave 4 runs found: {len(runs)}")

    to_judge = [(d, m) for d, m in runs if not (d / "judge_result.json").exists()]
    pre_judged = [(d, m) for d, m in runs if (d / "judge_result.json").exists()]

    print(f"  Already judged (have judge_result.json): {len(pre_judged)}")
    print(f"  Need judging: {len(to_judge)}")

    if args.dry_run:
        print("\n[DRY RUN] Would judge:")
        for d, m in to_judge[:5]:
            print(f"  {d.parent.name}/{d.name}  strategy={m.get('strategy')}  task_type={m.get('task_type')}")
        if len(to_judge) > 5:
            print(f"  ... and {len(to_judge)-5} more")
        return

    # --- Step 1: Judge runs that need it ---
    if not args.import_only and to_judge:
        print(f"\n{'='*60}")
        print(f"Step 1: Judging {len(to_judge)} runs")
        print(f"{'='*60}")

        failed = []
        for i, (run_dir, meta) in enumerate(to_judge, 1):
            task_type = meta.get("task_type", "code")
            rubric = TASK_TYPE_RUBRIC.get(task_type, "code")
            task_name = TASK_TYPE_TO_TASK.get(task_type, task_type)

            print(f"\n[{i}/{len(to_judge)}] {run_dir.parent.name}/{run_dir.name}  strategy={meta.get('strategy')}  task_type={task_type}", flush=True)

            cmd = [
                PYTHON, str(RALPH_DIR / "judge.py"),
                str(run_dir),
                "--rubric", rubric,
                "--task", task_name,
            ]
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                if result.returncode != 0:
                    print(f"  ❌ FAILED: {result.stderr[-300:]}")
                    failed.append(run_dir)
                else:
                    # Extract score from output
                    for line in result.stderr.splitlines():
                        if "Total Score" in line or "LLM judge" in line:
                            print(f"  {line.strip()}")
            except subprocess.TimeoutExpired:
                print(f"  ❌ TIMEOUT after 120s")
                failed.append(run_dir)
            except Exception as e:
                print(f"  ❌ ERROR: {e}")
                failed.append(run_dir)

            # Small pause to avoid rate limits
            if i % 10 == 0:
                print(f"\n  --- {i}/{len(to_judge)} done, pausing 2s ---\n")
                time.sleep(2)

        print(f"\n✅ Judging complete. Failed: {len(failed)}")
        if failed:
            print("Failed runs:")
            for f in failed:
                print(f"  {f}")

    # --- Step 2: Import all to DB ---
    print(f"\n{'='*60}")
    print(f"Step 2: Importing all wave4 results to DB")
    print(f"{'='*60}")

    all_judged = [(d, m) for d, m in find_wave4_runs() if (d / "judge_result.json").exists()]
    print(f"Runs with judge_result.json: {len(all_judged)}")

    import_failed = []
    for i, (run_dir, meta) in enumerate(all_judged, 1):
        task_type = meta.get("task_type", "code")
        # Derive actual task name from run_dir path (runs/<task>/<model>/<timestamp>)
        # This prevents json-transform/math-solver runs from being mislabelled as fizzbuzz
        actual_task = run_dir.parent.parent.name  # e.g. "fizzbuzz", "json-transform"
        cmd = [
            PYTHON, str(RALPH_DIR / "scoreboard.py"),
            "record", str(run_dir),
            "--task-type", task_type,
            "--task", actual_task,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            import_failed.append((run_dir, result.stderr[-200:]))
        else:
            print(result.stdout.strip())

    print(f"\n✅ Import complete. Failed: {len(import_failed)}")
    if import_failed:
        for d, err in import_failed[:5]:
            print(f"  {d.name}: {err}")

    # --- Step 3: Scoreboard ---
    print(f"\n{'='*60}")
    print(f"Step 3: Strategy Scorecard")
    print(f"{'='*60}")
    result = subprocess.run(
        [PYTHON, str(RALPH_DIR / "scoreboard.py"), "strategy"],
        capture_output=False, text=True
    )


if __name__ == "__main__":
    main()
