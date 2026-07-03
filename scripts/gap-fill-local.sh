#!/usr/bin/env bash
# gap-fill-local.sh — Fill all missing LOCAL model runs to n=10
# Models: ministral-3:8b + gemma4:e4b
# Zero Sonnet calls. Safe to run any time.
#
# Usage:
#   bash scripts/gap-fill-local.sh
#   bash scripts/gap-fill-local.sh --dry-run

set -euo pipefail

RALPH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="/Users/loki/.pyenv/versions/3.14.3/bin/python3"
RUNS_PER_CELL=10
DRY_RUN=""

while [[ $# -gt 0 ]]; do
  case "$1" in --dry-run) DRY_RUN="yes" ;; *) echo "Unknown: $1"; exit 1 ;; esac
  shift
done

cd "$RALPH_DIR"

# Export API key so judge.py can score runs
export ANTHROPIC_API_KEY=$(op read "op://OpenClaw/Anthropic API Key/notesPlain" 2>/dev/null)
if [[ -z "$ANTHROPIC_API_KEY" ]]; then
  echo "❌ Could not load Anthropic API key"; exit 1
fi
echo "✅ API key loaded (...${ANTHROPIC_API_KEY: -8})"

LOCAL_MODELS=("ministral-3:8b" "gemma4:e4b")

# All tasks — ordered: core benchmarks, struct, wave7c SQL
TASKS=(
  "algorithmic-hard"
  "bug-finding"
  "bug-finding-hard"
  "hf-gsm8k"
  "instruction-following"
  "json-parser"
  "json-schema"
  "json-transform"
  "math"
  "math-solver"
  "sql-generation"
  "sql-generation-hard"
  "struct-api-envelope"
  "struct-array-constraints"
  "struct-nested-json"
  "struct-openapi"
  "struct-sql-ddl"
  "struct-typescript"
  "struct-yaml-config"
  "struct-zod-schema"
  "sql-simple-select"
  "sql-aggregation"
  "sql-two-join"
  "sql-multi-join"
  "sql-window-functions"
  "sql-cte-recursive"
  "sql-data-modification"
  "sql-query-optimisation"
)

TOTAL_CELLS=0
TOTAL_RUNS=0

echo "========================================================"
echo "Gap Fill — LOCAL MODELS ONLY (target n=$RUNS_PER_CELL)"
echo "Models: ${LOCAL_MODELS[*]}"
echo "Tasks: ${#TASKS[@]}"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "========================================================"

for TASK in "${TASKS[@]}"; do
  if [ ! -d "$RALPH_DIR/tasks/$TASK" ]; then
    echo "⚠️  No task dir for $TASK — skip"
    continue
  fi
  for MODEL in "${LOCAL_MODELS[@]}"; do
    EXISTING=$(sqlite3 "$RALPH_DIR/scores.db" \
      "SELECT COUNT(*) FROM runs WHERE task='$TASK' AND model='$MODEL';" 2>/dev/null || echo 0)
    NEEDED=$(( RUNS_PER_CELL - EXISTING ))
    [[ $NEEDED -le 0 ]] && continue

    TOTAL_CELLS=$((TOTAL_CELLS + 1))
    TOTAL_RUNS=$((TOTAL_RUNS + NEEDED))
    echo ""
    echo "── $TASK / $MODEL ($EXISTING existing → need $NEEDED more)"

    if [[ -n "$DRY_RUN" ]]; then
      for i in $(seq 1 $NEEDED); do echo "  [DRY] run $i/$NEEDED"; done
      continue
    fi

    for i in $(seq 1 $NEEDED); do
      echo "  Run $i/$NEEDED..."
      bash "$RALPH_DIR/run.sh" "$TASK" "$MODEL" --strategy local-routed || \
        echo "  ⚠️  non-zero exit (continuing)"
      sleep 2
    done
  done
done

echo ""
echo "========================================================"
echo "Done. Cells: $TOTAL_CELLS | Runs: $TOTAL_RUNS"
if [[ -z "$DRY_RUN" ]]; then
  $PYTHON "$RALPH_DIR/scoreboard.py" show
fi
echo "========================================================"
