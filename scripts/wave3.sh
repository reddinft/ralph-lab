#!/usr/bin/env bash
# Wave 3 experiment runner
# Runs targeted tasks to fill data gaps
# Usage: ./scripts/wave3.sh [--dry-run]
#
# Targets:
#   SQL tasks                     → 15+ runs per model
#   Structured output             → 10+ runs per model
#   Reasoning (deepseek focus)    → 10+ runs per model
#   Instruction following top-up  →  5+ runs per model

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAB_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
DB="$LAB_DIR/scores.db"
LOG="/tmp/wave3-progress.log"

DRY_RUN=false
if [[ "${1:-}" == "--dry-run" ]]; then
    DRY_RUN=true
fi

MODELS=(
    "qwen2.5-coder:latest"
    "qwen3:8b"
    "qwen3:1.7b"
    "ministral-3:8b"
    "deepseek-r1:8b"
    "granite4:tiny-h"
)

# Format: "task:target:group"
TASKS=(
    # SQL — target 15
    "sql-generation:15:sql"
    "sql-generation-hard:15:sql"
    # Structured output — target 10
    "json-schema:10:structured-output"
    "json-schema-py:10:structured-output"
    "json-transform:10:structured-output"
    # Reasoning — target 10
    "math-solver:10:reasoning"
    "hf-mmlu:10:reasoning"
    "mmlu-mixed:10:reasoning"
    # Instruction following top-up — target 5
    "instruction-following:5:instruction-following"
    "instruction-following-medium:5:instruction-following"
    "instruction-following-simple:5:instruction-following"
)

get_run_count() {
    local task="$1"
    local model="$2"
    local count
    count=$(sqlite3 "$DB" "SELECT COUNT(*) FROM runs WHERE task='${task}' AND model='${model}';" 2>/dev/null)
    echo "${count:-0}"
}

ran=0
skipped=0
RAN_ITEMS=()
SKIPPED_ITEMS=()

echo "=== Wave 3 Experiment Runner ===" | tee "$LOG"
if $DRY_RUN; then
    echo "Mode: DRY RUN" | tee -a "$LOG"
else
    echo "Mode: LIVE" | tee -a "$LOG"
fi
echo "Started: $(date)" | tee -a "$LOG"
echo "" | tee -a "$LOG"

cd "$LAB_DIR"

for entry in "${TASKS[@]}"; do
    task="${entry%%:*}"
    rest="${entry#*:}"
    target="${rest%%:*}"
    group="${rest#*:}"

    for model in "${MODELS[@]}"; do
        current=$(get_run_count "$task" "$model")
        needed=$(( target - current ))

        if [[ $needed -le 0 ]]; then
            echo "[SKIP] $task × $model — already at $current/$target" | tee -a "$LOG"
            skipped=$(( skipped + 1 ))
            SKIPPED_ITEMS+=("$task × $model ($current runs, target $target)")
        else
            echo "[RUN]  $task × $model — has $current, need $needed more to reach $target" | tee -a "$LOG"
            RAN_ITEMS+=("$task × $model (currently $current → target $target, will run $needed)")
            ran=$(( ran + 1 ))

            for i in $(seq 1 $needed); do
                if $DRY_RUN; then
                    echo "  [DRY RUN] ./run.sh $task $model  (run $i/$needed)" | tee -a "$LOG"
                else
                    echo "  Running: ./run.sh $task $model  ($i/$needed)" | tee -a "$LOG"
                    ./run.sh "$task" "$model" >> "$LOG" 2>&1
                fi
            done
        fi
    done
    echo "" | tee -a "$LOG"
done

echo "=== Wave 3 Summary ===" | tee -a "$LOG"
echo "Completed: $(date)" | tee -a "$LOG"
echo "" | tee -a "$LOG"

echo "✅ Already sufficient ($skipped task×model pairs):" | tee -a "$LOG"
for item in "${SKIPPED_ITEMS[@]}"; do
    echo "   - $item" | tee -a "$LOG"
done

echo "" | tee -a "$LOG"
if $DRY_RUN; then
    echo "📋 Would run ($ran task×model pairs needing more data):" | tee -a "$LOG"
else
    echo "🚀 Ran ($ran task×model pairs):" | tee -a "$LOG"
fi
for item in "${RAN_ITEMS[@]}"; do
    echo "   - $item" | tee -a "$LOG"
done

echo "" | tee -a "$LOG"
echo "Log written to: $LOG"
