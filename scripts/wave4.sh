#!/usr/bin/env bash
# Wave 4 — End-to-End Strategy Experiment
# Runs all 4 strategies across all task types (10 runs each = 320 min runs)
#
# Usage:
#   ./scripts/wave4.sh                    # full run
#   ./scripts/wave4.sh --dry-run          # preview what will run
#   ./scripts/wave4.sh --strategy local-routed          # one strategy only
#   ./scripts/wave4.sh --task sql_complex               # one task only
#   ./scripts/wave4.sh --strategy local-routed --task sql_complex  # one cell

set -euo pipefail
RALPH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="/Users/loki/.pyenv/versions/3.14.3/bin/python3"
RUNNER="$RALPH_DIR/run_strategy.py"
RUNS_PER_CELL=10

DRY_RUN=""
FILTER_STRATEGY=""
FILTER_TASK=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN="--dry-run" ;;
    --strategy) FILTER_STRATEGY="$2"; shift ;;
    --task) FILTER_TASK="$2"; shift ;;
    *) echo "Unknown arg: $1"; exit 1 ;;
  esac
  shift
done

STRATEGIES=("local-single" "local-routed" "hybrid-routed" "cloud-only")
TASKS=(
  "sql_complex"
  "structured_json"
  "debugging"
  "code_generation"
  "bug_repair"
  "instruction_following"
  "math_algorithmic"
  "data_generation"
)

# Apply filters
if [[ -n "$FILTER_STRATEGY" ]]; then
  STRATEGIES=("$FILTER_STRATEGY")
fi
if [[ -n "$FILTER_TASK" ]]; then
  TASKS=("$FILTER_TASK")
fi

TOTAL=$((${#STRATEGIES[@]} * ${#TASKS[@]} * RUNS_PER_CELL))
echo "========================================"
echo "Wave 4 — Strategy Experiment"
echo "Strategies: ${STRATEGIES[*]}"
echo "Tasks: ${TASKS[*]}"
echo "Runs per cell: $RUNS_PER_CELL"
echo "Total planned runs: $TOTAL"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "========================================"
echo ""

CELL=0
TOTAL_CELLS=$((${#STRATEGIES[@]} * ${#TASKS[@]}))

for STRATEGY in "${STRATEGIES[@]}"; do
  for TASK in "${TASKS[@]}"; do
    CELL=$((CELL + 1))
    echo ""
    echo "── Cell $CELL/$TOTAL_CELLS: strategy=$STRATEGY task=$TASK ──"
    
    "$PYTHON" "$RUNNER" \
      --strategy "$STRATEGY" \
      --task "$TASK" \
      --runs "$RUNS_PER_CELL" \
      ${DRY_RUN}
    
    echo "  Cell $CELL done."
    sleep 1
  done
done

echo ""
echo "========================================"
echo "Wave 4 complete."
echo ""
echo "Next steps:"
echo "  python scoreboard.py strategy         # four-frontier scorecard"
echo "  python scoreboard.py strategy --task sql_complex"
echo "========================================"
