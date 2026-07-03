#!/usr/bin/env bash
# Wave 8 — gemma4:e4b full coverage on original task types
# Target tasks: fizzbuzz, code-complex, mmlu-mixed (n=10 each)
# Also: sql-aggregation (currently n=9, needs 1 more)
#
# Usage:
#   bash scripts/wave8-gemma4.sh            # full run
#   bash scripts/wave8-gemma4.sh --dry-run  # preview only

set -euo pipefail

RALPH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="/Users/loki/.pyenv/versions/3.14.3/bin/python3"
TARGET_N=10

DRY_RUN=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN="yes" ;;
    *) echo "Unknown arg: $1"; exit 1 ;;
  esac
  shift
done

MODEL="gemma4:e4b"
TASKS=("fizzbuzz" "code-complex" "mmlu-mixed" "sql-aggregation")

TOTAL_CELLS=${#TASKS[@]}

echo "========================================"
echo "Wave 8 — gemma4:e4b Full Coverage"
echo "Model: $MODEL"
echo "Tasks: ${TASKS[*]}"
echo "Target n per task: $TARGET_N"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "========================================"

cd "$RALPH_DIR"

CELL=0
for TASK in "${TASKS[@]}"; do
  CELL=$((CELL + 1))

  EXISTING=$(sqlite3 "$RALPH_DIR/scores.db" \
    "SELECT COUNT(*) FROM runs WHERE task='$TASK' AND model='$MODEL';" 2>/dev/null || echo 0)

  NEEDED=$(( TARGET_N - EXISTING ))
  if [[ $NEEDED -le 0 ]]; then
    echo "── Cell $CELL/$TOTAL_CELLS: $TASK / $MODEL ── SKIP (already $EXISTING/$TARGET_N)"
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

echo ""
echo "========================================"
echo "Wave 8 gemma4 complete!"
echo ""
echo "Results:"
sqlite3 "$RALPH_DIR/scores.db" \
  "SELECT task, model, COUNT(*) as n, ROUND(AVG(total_score),2) as avg \
   FROM runs WHERE task IN ('fizzbuzz','code-complex','mmlu-mixed','sql-aggregation') \
   AND model = 'gemma4:e4b' \
   GROUP BY task ORDER BY task;"
echo "========================================"
