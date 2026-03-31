#!/usr/bin/env python3
"""
Wave 4 strategy runner — resolves model from strategy + task_type and runs ralph.

Usage:
  python run_strategy.py --strategy local-routed --task sql_complex --runs 10
  python run_strategy.py --strategy cloud-only --task code_generation --runs 5 --dry-run

Strategies:
  cloud-only      Sonnet for every task type
  local-single    qwen2.5-coder for every task type
  local-routed    Per KIT-ROUTING-SPEC: best proven local model per task type
  hybrid-routed   Local by default, Sonnet where local confidence is low
"""

import argparse
import subprocess
import sys
import time
from pathlib import Path

RALPH_DIR = Path(__file__).parent.resolve()
TASKS_DIR = RALPH_DIR / "tasks"

# ── Model constants ────────────────────────────────────────────────────────────
SONNET = "claude-sonnet-4-6"   # cloud model (used via Anthropic API or OpenClaw routing)
QC = "qwen2.5-coder:latest"    # best single local generalist
Q3 = "qwen3:8b"                # SQL + bug repair specialist
M3 = "ministral-3:8b"          # debugging + data generation specialist
DR = "deepseek-r1:8b"          # structured output specialist
G4 = "granite4:tiny-h"         # floor/boilerplate

# ── Task type → task directory mapping ────────────────────────────────────────
TASK_TYPE_TO_DIR = {
    "sql_complex":          "sql-generation-hard",
    "sql_simple":           "sql-generation",
    "structured_json":      "json-schema",
    "debugging":            "bug-finding-hard",
    "code_generation":      "fizzbuzz",        # representative code gen task
    "code_complex":         "code-complex",    # W5-E: multi-file realistic code task
    "bug_repair":           "bug-finding-hard",
    "instruction_following":"instruction-following",
    "math_algorithmic":     "math-solver",
    "algorithm":            "algorithmic-hard",
    "data_generation":      "json-transform",  # closest proxy in current task set
    "mmlu":                 "hf-mmlu",
}

# ── Routing tables ─────────────────────────────────────────────────────────────

def resolve_model(strategy: str, task_type: str) -> str:
    """Return the model to use for a given strategy + task_type."""

    if strategy == "cloud-only":
        return SONNET

    if strategy == "local-single":
        return QC

    if strategy == "local-routed":
        return LOCAL_ROUTING.get(task_type, QC)

    if strategy == "hybrid-routed":
        return HYBRID_ROUTING.get(task_type, LOCAL_ROUTING.get(task_type, QC))

    if strategy == "hybrid-w5a":
        # W5-A experiment: hybrid-routed with debugging → Sonnet (not Fireworks)
        return HYBRID_W5A_ROUTING.get(task_type, LOCAL_ROUTING.get(task_type, QC))

    raise ValueError(f"Unknown strategy: {strategy}")


LOCAL_ROUTING = {
    "code_generation":      QC,
    "bug_detection":        QC,
    "bug_repair":           Q3,
    "debugging":            M3,
    "schema_generation":    QC,
    "schema_repair":        Q3,
    "sql_simple":           Q3,
    "sql_complex":          Q3,
    "structured_json":      DR,
    "instruction_following":QC,
    "data_generation":      M3,
    "math_algorithmic":     QC,
    "algorithm":            QC,
    "mmlu":                 QC,
    "boilerplate_floor":    G4,
}

# Cloud model IDs — verified live as of 2026-03-29
# Fireworks free tier only has 12 models (R1-distill + Ministral NOT in free catalogue)
# Together.ai has both DeepSeek-R1 and Mistral-Small-24B confirmed working
TG_DR1    = "together/deepseek-ai/DeepSeek-R1"                           # $3/$7 per M — full 671B
TG_MIN3   = "together/mistralai/Mistral-Small-24B-Instruct-2501"         # $0.10/$0.30 per M — Ministral substitute (24B)
GROQ_L8B  = "groq/llama-3.1-8b-instant"                                  # $0.05/$0.08 per M — free tier

# Hybrid: cloud for task types where local confidence is low or gap is small
# deepseek-r1 and ministral-3 are offloaded to Together.ai to free Mac Mini RAM
HYBRID_ROUTING = {
    **LOCAL_ROUTING,
    # RAM offload via Together.ai (verified working 2026-03-29)
    "structured_json":       TG_DR1,    # DeepSeek-R1 → Together (frees ~5GB RAM locally)
    "debugging":             SONNET,    # W5-A confirmed: Sonnet closes 2.51pt gap; Fireworks saves $0.007 but costs 2.43pts
    "data_generation":       M3,        # W5-D: Together Mistral-24B scored 6.84 vs local ministral-3 8.18 — local wins
    # Low local confidence: escalate to Sonnet
    "instruction_following": SONNET,   # local gap small (0.53 pts)
    "math_algorithmic":      SONNET,   # local unconfirmed (n=1)
    "algorithm":             SONNET,   # local unconfirmed
    "mmlu":                  QC,        # W5-C confirmed: all local models 9.0–10.0 on hf-mmlu — Sonnet escalation unnecessary
}


# W5-A: hybrid with debugging → Sonnet instead of Fireworks Ministral
HYBRID_W5A_ROUTING = {
    **HYBRID_ROUTING,
    "debugging": SONNET,   # W5-A: escalate debugging to Sonnet to test 2.51pt gap closure
}


def get_task_dir(task_type: str) -> Path:
    """Resolve task directory from task type."""
    task_dirname = TASK_TYPE_TO_DIR.get(task_type)
    if not task_dirname:
        raise ValueError(f"No task directory mapped for task_type: {task_type}")
    task_dir = TASKS_DIR / task_dirname
    if not task_dir.exists():
        raise FileNotFoundError(f"Task directory not found: {task_dir}")
    return task_dir


def run_once(strategy: str, task_type: str, dry_run: bool = False) -> bool:
    """Run a single evaluation. Returns True on success."""
    model = resolve_model(strategy, task_type)
    task_dir = get_task_dir(task_type)

    print(f"  [{strategy}] {task_type} → {model}", flush=True)

    if dry_run:
        print(f"    [DRY RUN] would call: ralph.py {task_dir} --model {model} --strategy {strategy}")
        return True

    try:
        result = subprocess.run(
            [sys.executable, str(RALPH_DIR / "ralph.py"), str(task_dir),
             "--model", model, "--strategy", strategy, "--max-iter", "10"],
            capture_output=False,
            timeout=700,
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"    ❌ Timeout running {model} on {task_type}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"    ❌ Error: {e}", file=sys.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(description="Wave 4 strategy runner")
    parser.add_argument("--strategy", required=True,
                        choices=["cloud-only", "local-single", "local-routed", "hybrid-routed", "hybrid-routed-final", "hybrid-w5a"],
                        help="Strategy to run")
    parser.add_argument("--task", required=True,
                        help=f"Task type to run. Options: {', '.join(TASK_TYPE_TO_DIR)}")
    parser.add_argument("--runs", type=int, default=10,
                        help="Number of runs (default: 10)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print what would run without executing")
    parser.add_argument("--resolve", action="store_true",
                        help="Just print the model that would be used and exit")
    args = parser.parse_args()

    if args.resolve:
        model = resolve_model(args.strategy, args.task)
        task_dir = get_task_dir(args.task)
        print(f"strategy={args.strategy} task_type={args.task}")
        print(f"  model   → {model}")
        print(f"  task_dir→ {task_dir}")
        return

    print(f"\nWave 4 — Strategy: {args.strategy} | Task: {args.task} | Runs: {args.runs}")
    print(f"Model: {resolve_model(args.strategy, args.task)}")
    print("-" * 60)

    passed = 0
    failed = 0
    for i in range(1, args.runs + 1):
        print(f"\nRun {i}/{args.runs}:")
        ok = run_once(args.strategy, args.task, dry_run=args.dry_run)
        if ok:
            passed += 1
        else:
            failed += 1
        if i < args.runs and not args.dry_run:
            time.sleep(2)

    print(f"\n{'='*60}")
    print(f"Done: {passed} succeeded, {failed} failed / {args.runs} total")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
