#!/usr/bin/env python3
"""
Wave 4 Resume Runner — sequential, idempotent, skips completed cells.
Runs ONE task at a time to avoid Ollama contention.

Usage:
  python scripts/wave4-resume.py                    # all strategies
  python scripts/wave4-resume.py --strategy local-single
  python scripts/wave4-resume.py --dry-run
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

RALPH_DIR = Path(__file__).parent.parent.resolve()
PYTHON = sys.executable
TARGET = 10  # runs per cell

# Strategy order: local-only first, then cloud
ALL_STRATEGIES = ["local-single", "local-routed", "hybrid-routed", "cloud-only"]

# task_type → db task_type stored in meta.json
# Maps run_strategy.py task_type key → TASK_TYPE value written to meta.json by ralph.py
# (ralph.py reads TASK_TYPE file from the task directory)
DB_TASK_TYPES = {
    "sql_complex":          "sql",
    "structured_json":      "structured-output",
    "debugging":            "debugging",
    "code_generation":      "code",
    "instruction_following":"instruction-following",
    "algorithm":            "algorithm",   # algorithmic-hard/TASK_TYPE = "algorithm"
    # NOTE: data_generation (json-transform) and math_algorithmic (math-solver)
    # both have TASK_TYPE=code — already captured under code_generation. Skip them.
}

TASK_TYPES = list(DB_TASK_TYPES.keys())

# Wave 4 cutoff — only count runs after this point
CUTOFF_META = RALPH_DIR / "runs/sql-generation-hard/qwen3_8b/20260329_073845/meta.json"


def get_cutoff_time() -> float:
    return CUTOFF_META.stat().st_mtime


def count_completed(strategy: str, db_task_type: str) -> int:
    """Count completed runs from meta.json files (source of truth before judging)."""
    cutoff = get_cutoff_time()
    count = 0
    for meta_file in (RALPH_DIR / "runs").rglob("meta.json"):
        try:
            if meta_file.stat().st_mtime <= cutoff:
                continue
            meta = json.loads(meta_file.read_text())
            if (meta.get("strategy") == strategy and
                    meta.get("task_type") == db_task_type):
                count += 1
        except Exception:
            continue
    return count


def run_one(strategy: str, task_type: str, dry_run: bool) -> bool:
    """Run a single evaluation. Returns True on success."""
    if dry_run:
        print(f"    [DRY RUN] run_strategy.py --strategy {strategy} --task {task_type} --runs 1")
        return True
    try:
        result = subprocess.run(
            [PYTHON, str(RALPH_DIR / "run_strategy.py"),
             "--strategy", strategy, "--task", task_type, "--runs", "1"],
            timeout=700,
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"    ❌ Timeout on {strategy}/{task_type}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"    ❌ Error: {e}", file=sys.stderr)
        return False


def print_grid(strategies: list[str]):
    """Print current completion grid."""
    print(f"\n{'Strategy':<16} {'Runs':>5} {'Done':>6}  " + "  ".join(f"{t[:5]:<5}" for t in TASK_TYPES))
    print("-" * (16 + 6 + 8 + len(TASK_TYPES) * 8))
    for s in strategies:
        cells = []
        total = 0
        done = 0
        for task_type in TASK_TYPES:
            db_type = DB_TASK_TYPES[task_type]
            n = count_completed(s, db_type)
            total += n
            if n >= TARGET:
                done += 1
            cells.append("✅" if n >= TARGET else str(n))
        print(f"{s:<16} {total:>5} {done:>4}/7  " + "  ".join(f"{c:<5}" for c in cells))
    print()


def main():
    parser = argparse.ArgumentParser(description="Wave 4 sequential resume runner")
    parser.add_argument("--strategy", help="Run only this strategy")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    strategies = [args.strategy] if args.strategy else ALL_STRATEGIES

    print("=" * 60)
    print("Wave 4 Resume — Sequential Runner")
    print(f"Target: {TARGET} runs per cell | Strategies: {strategies}")
    if args.dry_run:
        print("MODE: DRY RUN")
    print("=" * 60)

    print_grid(strategies)

    queued = skipped = ran = failed = 0

    for strategy in strategies:
        print(f"\n━━━ Strategy: {strategy} ━━━")
        for task_type in TASK_TYPES:
            db_type = DB_TASK_TYPES[task_type]
            current = count_completed(strategy, db_type)
            need = TARGET - current

            if need <= 0:
                print(f"  ✅ {task_type:<25} {current}/{TARGET} — skip")
                skipped += 1
                continue

            print(f"  ▶  {task_type:<25} {current}/{TARGET} — running {need} more")
            queued += need

            for i in range(1, need + 1):
                print(f"     Run {i}/{need}...", end=" ", flush=True)
                ok = run_one(strategy, task_type, args.dry_run)
                if ok:
                    ran += 1
                    print("✅")
                else:
                    failed += 1
                    print("❌")

                # Re-check — stop early if target hit
                if not args.dry_run:
                    current = count_completed(strategy, db_type)
                    if current >= TARGET:
                        print(f"     ✅ Target reached ({current}/{TARGET})")
                        break
                time.sleep(1)

    print("\n" + "=" * 60)
    print(f"Done. Ran: {ran} | Failed: {failed} | Skipped cells: {skipped}")
    print("\nFinal grid:")
    print_grid(strategies)
    print("Next: judge runs → python scoreboard.py strategy")
    print("=" * 60)


if __name__ == "__main__":
    main()
