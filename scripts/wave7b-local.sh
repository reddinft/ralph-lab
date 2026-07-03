#!/usr/bin/env bash
# Wave 7b — Structured Output — LOCAL MODELS ONLY
# Runs 8 struct-* tasks against ministral-3:8b + gemma4:e4b, 5 runs each = 80 runs
# Sonnet excluded — run wave7b-sonnet.sh separately after approval.
#
# Usage:
#   bash scripts/wave7b-local.sh            # full run
#   bash scripts/wave7b-local.sh --dry-run  # preview only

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
  "struct-openapi"
  "struct-typescript"
  "struct-sql-ddl"
  "struct-yaml-config"
  "struct-zod-schema"
  "struct-api-envelope"
  "struct-nested-json"
  "struct-array-constraints"
)

LOCAL_MODELS=("ministral-3:8b" "gemma4:e4b")
TOTAL=$(( ${#TASKS[@]} * ${#LOCAL_MODELS[@]} * RUNS_PER_CELL ))

echo "========================================"
echo "Wave 7b — Structured Output (LOCAL ONLY)"
echo "Tasks: ${#TASKS[@]}"
echo "Models: ${LOCAL_MODELS[*]}"
echo "Runs per cell: $RUNS_PER_CELL"
echo "Total planned runs: $TOTAL (Sonnet excluded)"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "========================================"
echo ""

cd "$RALPH_DIR"

CELL=0
TOTAL_CELLS=$(( ${#TASKS[@]} * ${#LOCAL_MODELS[@]} ))

for TASK in "${TASKS[@]}"; do
  for MODEL in "${LOCAL_MODELS[@]}"; do
    CELL=$((CELL + 1))

    EXISTING=$(sqlite3 "$RALPH_DIR/scores.db" \
      "SELECT COUNT(*) FROM runs WHERE task='$TASK' AND model='$MODEL';" 2>/dev/null || echo 0)

    NEEDED=$(( RUNS_PER_CELL - EXISTING ))
    if [[ $NEEDED -le 0 ]]; then
      echo "── Cell $CELL/$TOTAL_CELLS: $TASK / $MODEL ── SKIP (already $EXISTING/$RUNS_PER_CELL)"
      continue
    fi

    echo ""
    echo "── Cell $CELL/$TOTAL_CELLS: $TASK / $MODEL ── ($EXISTING existing, running $NEEDED more)"

    for RUN in $(seq 1 $NEEDED); do
      echo "  Run $RUN/$NEEDED:"
      if [[ -n "$DRY_RUN" ]]; then
        echo "    [DRY RUN] bash run.sh $TASK $MODEL --strategy local-routed"
      else
        bash "$RALPH_DIR/run.sh" "$TASK" "$MODEL" --strategy local-routed || \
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
echo "Wave 7b LOCAL complete!"
echo ""
echo "Results:"
sqlite3 "$RALPH_DIR/scores.db" \
  "SELECT task, model, COUNT(*) as n, ROUND(AVG(total_score),2) as avg \
   FROM runs WHERE task LIKE 'struct-%' AND model != 'claude-sonnet-4-6' \
   GROUP BY task, model ORDER BY task, avg DESC;"
echo "========================================"
