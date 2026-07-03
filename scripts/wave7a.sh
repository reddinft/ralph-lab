#!/usr/bin/env bash
# Wave 7a — Math Batch Experiment
# Runs hf-gsm8k-b2 through hf-gsm8k-b10 against 2 models, 5 runs each = 90 total runs
#
# Usage:
#   bash scripts/wave7a.sh                  # full run
#   bash scripts/wave7a.sh --dry-run        # preview only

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
  "hf-gsm8k-b2"
  "hf-gsm8k-b3"
  "hf-gsm8k-b4"
  "hf-gsm8k-b5"
  "hf-gsm8k-b6"
  "hf-gsm8k-b7"
  "hf-gsm8k-b8"
  "hf-gsm8k-b9"
  "hf-gsm8k-b10"
)

# Model + strategy pairs
MODELS=("ministral-3:8b" "claude-sonnet-4-6")
STRATEGIES=("local-routed" "cloud-only")

TOTAL=$(( ${#TASKS[@]} * ${#MODELS[@]} * RUNS_PER_CELL ))

echo "========================================"
echo "Wave 7a — Math Batch Experiment"
echo "Tasks: ${#TASKS[@]} (hf-gsm8k-b2 through hf-gsm8k-b10)"
echo "Models: ministral-3:8b (local-routed), claude-sonnet-4-6 (cloud-only)"
echo "Runs per cell: $RUNS_PER_CELL"
echo "Total planned runs: $TOTAL"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "========================================"
echo ""

cd "$RALPH_DIR"

# Use the working Anthropic API key (override env var which may have depleted credits)
export ANTHROPIC_API_KEY=$(op read "op://OpenClaw/Anthropic API Key/notesPlain" 2>/dev/null)
if [ -z "$ANTHROPIC_API_KEY" ]; then
  echo "❌ ERROR: Could not read Anthropic API key from 1Password"
  exit 1
fi
echo "✅ API key loaded (last 8: ...${ANTHROPIC_API_KEY: -8})"

CELL=0
TOTAL_CELLS=$(( ${#TASKS[@]} * ${#MODELS[@]} ))

for TASK in "${TASKS[@]}"; do
  for IDX in 0 1; do
    MODEL="${MODELS[$IDX]}"
    STRATEGY="${STRATEGIES[$IDX]}"
    CELL=$((CELL + 1))

    # Count existing runs in scoreboard for this task+model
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
        echo "    [DRY RUN] ./run_math.sh $TASK $MODEL --strategy $STRATEGY"
      else
        bash "$RALPH_DIR/run_math.sh" "$TASK" "$MODEL" --strategy "$STRATEGY" || \
          echo "  ⚠️  run_math.sh exited non-zero for $TASK $MODEL run $RUN (continuing)"
        sleep 2
      fi
    done

    echo "  Cell $CELL done."
    sleep 1
  done
done

echo ""
echo "========================================"
echo "Wave 7a complete! $CELL cells processed."
echo "Check results:"
echo "  sqlite3 $RALPH_DIR/scores.db \"SELECT task, model, COUNT(*) as n, ROUND(AVG(total_score),2) as avg FROM runs WHERE task LIKE 'hf-gsm8k-b%' GROUP BY task, model ORDER BY task, model;\""
echo "========================================"
