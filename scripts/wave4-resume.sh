#!/usr/bin/env bash
# Wave 4 Resume Runner — sequential, idempotent, skips completed cells
# Runs ONE task at a time to avoid Ollama contention
# Usage: ./scripts/wave4-resume.sh [--dry-run] [--strategy <s>]

set -euo pipefail
RALPH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="/Users/loki/.pyenv/versions/3.14.3/bin/python3"
DB="$RALPH_DIR/scores.db"
LOG="/tmp/wave4-resume.log"
TARGET=10  # runs per cell

DRY_RUN=""
FILTER_STRATEGY=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)   DRY_RUN="--dry-run" ;;
    --strategy)  FILTER_STRATEGY="$2"; shift ;;
    *) echo "Unknown: $1"; exit 1 ;;
  esac
  shift
done

# Strategy order: local-* first (Ollama only), then hybrid (mixed), cloud-only last
STRATEGIES=("local-single" "local-routed" "hybrid-routed" "cloud-only")
if [[ -n "$FILTER_STRATEGY" ]]; then
  STRATEGIES=("$FILTER_STRATEGY")
fi

# task_type → task_dir mapping (must match run_strategy.py TASK_TYPE_TO_DIR)
declare -A TASK_DIRS; TASK_DIRS=(
  [sql_complex]="sql-generation-hard"
  [structured_json]="json-schema"
  [debugging]="bug-finding-hard"
  [code_generation]="fizzbuzz"
  [bug_repair]="bug-finding-hard"
  [instruction_following]="instruction-following"
  [math_algorithmic]="math-solver"
  [data_generation]="json-transform"
)

# task_type → db task_type label (how scores.db stores it)
declare -A DB_TASK_TYPES; DB_TASK_TYPES=(
  [sql_complex]="sql"
  [structured_json]="structured-output"
  [debugging]="debugging"
  [code_generation]="code"
  [bug_repair]="debugging"
  [instruction_following]="instruction-following"
  [math_algorithmic]="math"
  [data_generation]="data_generation"
)

TASK_TYPES=(
  "sql_complex"
  "structured_json"
  "debugging"
  "code_generation"
  "instruction_following"
  "data_generation"
  "math_algorithmic"
)

get_count() {
  local strategy="$1"
  local db_task_type="$2"
  # Count from meta.json files (source of truth — DB only populated after judging)
  find "$RALPH_DIR/runs" -name "meta.json" -newer "$RALPH_DIR/runs/sql-generation-hard/qwen3_8b/20260329_073845/meta.json" \
    2>/dev/null | \
  xargs grep -l "\"strategy\": \"${strategy}\"" 2>/dev/null | \
  xargs grep -l "\"task_type\": \"${db_task_type}\"" 2>/dev/null | \
  wc -l | tr -d ' '
}

echo "========================================"
echo "Wave 4 Resume — Sequential Runner"
echo "Target: $TARGET runs per cell"
echo "Log: $LOG"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "========================================"

TOTAL_QUEUED=0
TOTAL_SKIPPED=0

for STRATEGY in "${STRATEGIES[@]}"; do
  echo ""
  echo "━━━ Strategy: $STRATEGY ━━━"
  for TASK_TYPE in "${TASK_TYPES[@]}"; do
    DB_TYPE="${DB_TASK_TYPES[$TASK_TYPE]}"
    CURRENT=$(get_count "$STRATEGY" "$DB_TYPE")
    NEED=$((TARGET - CURRENT))

    if [[ $NEED -le 0 ]]; then
      echo "  ✅ $TASK_TYPE — $CURRENT/$TARGET done, skipping"
      TOTAL_SKIPPED=$((TOTAL_SKIPPED + 1))
      continue
    fi

    echo ""
    echo "  ▶ $TASK_TYPE — $CURRENT/$TARGET done, running $NEED more run(s)"
    TOTAL_QUEUED=$((TOTAL_QUEUED + NEED))

    for ((i=1; i<=NEED; i++)); do
      echo "    Run $i/$NEED for $STRATEGY/$TASK_TYPE..."
      if [[ -n "$DRY_RUN" ]]; then
        echo "    [DRY RUN] python run_strategy.py --strategy $STRATEGY --task $TASK_TYPE --runs 1"
      else
        "$PYTHON" "$RALPH_DIR/run_strategy.py" \
          --strategy "$STRATEGY" \
          --task "$TASK_TYPE" \
          --runs 1 \
          2>&1 | tee -a "$LOG"
        # Re-check count after each run to handle interruptions gracefully
        CURRENT=$(get_count "$STRATEGY" "$DB_TYPE")
        if [[ $CURRENT -ge $TARGET ]]; then
          echo "    ✅ Reached target ($CURRENT/$TARGET) — moving on"
          break
        fi
      fi
      sleep 1
    done
  done
done

echo ""
echo "========================================"
echo "Wave 4 resume complete."
echo "  Cells queued: $TOTAL_QUEUED"
echo "  Cells skipped (already done): $TOTAL_SKIPPED"
echo ""
echo "Next: judge all runs, then:"
echo "  python scoreboard.py strategy"
echo "========================================"
