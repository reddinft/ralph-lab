#!/usr/bin/env bash
# gap-fill-sonnet.sh — Fill all missing Sonnet (claude-sonnet-4-6) runs to n=10
# ⚠️  COSTS CREDITS (~$24 est.) — run with explicit approval only.
#
# Usage:
#   bash scripts/gap-fill-sonnet.sh
#   bash scripts/gap-fill-sonnet.sh --dry-run

set -euo pipefail

RALPH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="/Users/loki/.pyenv/versions/3.14.3/bin/python3"
RUNS_PER_CELL=10
DRY_RUN=""
MODEL="claude-sonnet-4-6"

while [[ $# -gt 0 ]]; do
  case "$1" in --dry-run) DRY_RUN="yes" ;; *) echo "Unknown: $1"; exit 1 ;; esac
  shift
done

cd "$RALPH_DIR"

export ANTHROPIC_API_KEY=$(op read "op://OpenClaw/Anthropic API Key/notesPlain" 2>/dev/null)
if [[ -z "$ANTHROPIC_API_KEY" ]]; then
  echo "❌ Could not load Anthropic API key"; exit 1
fi
echo "✅ API key loaded (...${ANTHROPIC_API_KEY: -8})"

# Tasks where Sonnet needs runs — cheapest/fastest first
TASKS=(
  # Core benchmarks
  "bug-finding"
  "json-parser"
  "math"
  "math-solver"
  "sql-generation"
  "instruction-following"   # top up to n=10
  "algorithmic-hard"        # top up to n=10
  "bug-finding-hard"        # top up to n=10
  "hf-gsm8k"                # top up to n=10
  # Struct wave — missing or partial
  "struct-api-envelope"
  "struct-array-constraints"
  "struct-nested-json"
  "struct-yaml-config"
  "struct-zod-schema"
  "struct-sql-ddl"          # needs 7 more (has 3/10)
  "struct-openapi"          # needs 5 more (has 5/10)
  "struct-typescript"       # needs 5 more (has 5/10)
  # Wave 7c — new SQL tasks
  "sql-simple-select"
  "sql-aggregation"
  "sql-two-join"
  "sql-multi-join"
  "sql-window-functions"
  "sql-cte-recursive"
  "sql-data-modification"
  "sql-query-optimisation"
  "sql-generation-hard"     # top up to n=10
)

TOTAL_CELLS=0
TOTAL_RUNS=0

echo "========================================================"
echo "Gap Fill — SONNET (target n=$RUNS_PER_CELL)"
echo "⚠️  THIS COSTS CREDITS — est. ~\$24 total"
echo "Tasks: ${#TASKS[@]}"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "========================================================"

for TASK in "${TASKS[@]}"; do
  if [ ! -d "$RALPH_DIR/tasks/$TASK" ]; then
    echo "⚠️  No task dir for $TASK — skip"
    continue
  fi

  EXISTING=$(sqlite3 "$RALPH_DIR/scores.db" \
    "SELECT COUNT(*) FROM runs WHERE task='$TASK' AND model='$MODEL';" 2>/dev/null || echo 0)
  NEEDED=$(( RUNS_PER_CELL - EXISTING ))
  [[ $NEEDED -le 0 ]] && { echo "SKIP $TASK (already $EXISTING/$RUNS_PER_CELL)"; continue; }

  TOTAL_CELLS=$((TOTAL_CELLS + 1))
  TOTAL_RUNS=$((TOTAL_RUNS + NEEDED))
  echo ""
  echo "── $TASK / $MODEL ($EXISTING existing → need $NEEDED)"

  if [[ -n "$DRY_RUN" ]]; then
    for i in $(seq 1 $NEEDED); do echo "  [DRY] run $i/$NEEDED"; done
    continue
  fi

  for i in $(seq 1 $NEEDED); do
    echo "  Run $i/$NEEDED..."
    bash "$RALPH_DIR/run.sh" "$TASK" "$MODEL" --strategy cloud-only || \
      echo "  ⚠️  non-zero exit (continuing)"
    sleep 3
  done
done

echo ""
echo "========================================================"
echo "Done. Cells: $TOTAL_CELLS | Runs: $TOTAL_RUNS"
if [[ -z "$DRY_RUN" ]]; then
  $PYTHON "$RALPH_DIR/scoreboard.py" show
fi
echo "========================================================"
