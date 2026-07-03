#!/usr/bin/env bash
# Wave 7c — SQL Batch Experiment
# Runs 8 sql-* tasks against 3 models, 5 runs each = 120 total runs
#
# Models:
#   ministral-3:8b   — local-routed (strong baseline on SQL)
#   gemma4:e4b       — local-routed (new candidate, 100% on sql-generation smoke test)
#   claude-sonnet-4-6 — cloud-only (ceiling reference)
#
# Usage:
#   bash scripts/wave7c.sh                  # full run
#   bash scripts/wave7c.sh --dry-run        # preview only

set -euo pipefail

RALPH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="/Users/loki/.pyenv/versions/3.14.3/bin/python3"
RUNS_PER_CELL=5

DRY_RUN=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN="yes" ;;
    *) echo "Unknown arg: $1"; exit 1 ;;
  esac
  shift
done

TASKS=(
  "sql-simple-select"
  "sql-aggregation"
  "sql-two-join"
  "sql-multi-join"
  "sql-window-functions"
  "sql-cte-recursive"
  "sql-data-modification"
  "sql-query-optimisation"
)

# gemma4:e4b added 2026-04-04 after smoke test (100% on sql-generation)
MODELS=("ministral-3:8b" "gemma4:e4b" "claude-sonnet-4-6")
STRATEGIES=("local-routed" "local-routed" "cloud-only")

TOTAL=$(( ${#TASKS[@]} * ${#MODELS[@]} * RUNS_PER_CELL ))

echo "========================================"
echo "Wave 7c — SQL Batch Experiment"
echo "Tasks: ${#TASKS[@]} (sql-simple-select through sql-query-optimisation)"
echo "Models: ministral-3:8b (local), gemma4:e4b (local), claude-sonnet-4-6 (cloud)"
echo "Runs per cell: $RUNS_PER_CELL"
echo "Total planned runs: $TOTAL"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "========================================"
echo ""

cd "$RALPH_DIR"

export ANTHROPIC_API_KEY=$(op read "op://OpenClaw/Anthropic API Key/notesPlain" 2>/dev/null)
if [ -z "$ANTHROPIC_API_KEY" ]; then
  echo "❌ ERROR: Could not read Anthropic API key from 1Password"
  exit 1
fi
echo "✅ API key loaded (last 8: ...${ANTHROPIC_API_KEY: -8})"

CELL=0
TOTAL_CELLS=$(( ${#TASKS[@]} * ${#MODELS[@]} ))

for TASK in "${TASKS[@]}"; do
  for IDX in 0 1 2; do
    MODEL="${MODELS[$IDX]}"
    STRATEGY="${STRATEGIES[$IDX]}"
    CELL=$((CELL + 1))

    EXISTING=0
    if [[ -z "$DRY_RUN" ]]; then
      EXISTING=$(sqlite3 "$RALPH_DIR/scores.db" \
        "SELECT COUNT(*) FROM runs WHERE task='$TASK' AND model='$MODEL';" 2>/dev/null || echo 0)
    fi

    NEEDED=$(( RUNS_PER_CELL - EXISTING ))
    if [[ $NEEDED -le 0 ]]; then
      echo ""
      echo "── Cell $CELL/$TOTAL_CELLS: task=$TASK model=$MODEL ── SKIP (already have $EXISTING/$RUNS_PER_CELL runs)"
      continue
    fi

    echo ""
    echo "── Cell $CELL/$TOTAL_CELLS: task=$TASK model=$MODEL strategy=$STRATEGY ── ($EXISTING existing, running $NEEDED more)"

    for RUN in $(seq 1 $NEEDED); do
      echo "  Run $RUN/$NEEDED:"
      if [[ -n "$DRY_RUN" ]]; then
        echo "    [DRY RUN] bash run.sh $TASK $MODEL --strategy $STRATEGY"
      else
        bash "$RALPH_DIR/run.sh" "$TASK" "$MODEL" --strategy "$STRATEGY" || \
          echo "  ⚠️  run.sh exited non-zero for $TASK $MODEL run $RUN (continuing)"
        sleep 2
      fi
    done

    echo "  Cell $CELL done."
    sleep 1
  done
done

echo ""
echo "========================================"
echo "Wave 7c complete! $CELL cells processed."
echo "Check results:"
echo "  sqlite3 $RALPH_DIR/scores.db \"SELECT task, model, COUNT(*) as n, ROUND(AVG(total_score),2) as avg FROM runs WHERE task LIKE 'sql-%' AND task != 'sql-generation' AND task != 'sql-generation-hard' GROUP BY task, model ORDER BY task, model;\""
echo "========================================"
