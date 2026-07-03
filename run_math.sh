#!/bin/bash
# run_math.sh — Math task runner (uses math_judge.py instead of LLM judge)
# Usage: ./run_math.sh <task> <model> [--strategy <strategy>]
set -e
TASK=$1
MODEL=$2
shift 2

PYTHON=/Users/loki/.pyenv/versions/3.14.3/bin/python3
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -z "$TASK" ] || [ -z "$MODEL" ]; then
    echo "Usage: ./run_math.sh <task> <model> [--strategy <strategy>]"
    exit 1
fi

cd "$SCRIPT_DIR"

# Parse --strategy from extra args
STRATEGY="local-routed"
REMAINING_ARGS=()
while [[ $# -gt 0 ]]; do
    if [[ "$1" == "--strategy" ]]; then
        STRATEGY="$2"
        shift 2
    else
        REMAINING_ARGS+=("$1")
        shift
    fi
done

echo "🔁 Running ralph loop..."
RUN_DIR=$($PYTHON ralph.py "tasks/$TASK" --model "$MODEL" --strategy "$STRATEGY" "${REMAINING_ARGS[@]}" 2>/dev/null | tail -1)

if [ -z "$RUN_DIR" ]; then
    echo "❌ ERROR: ralph.py did not return a run directory"
    exit 1
fi

echo "  Run dir: $RUN_DIR"

echo "🧪 Running tests..."
TEST_RESULT="$RUN_DIR/test_result.json"
$PYTHON run_tests.py "$RUN_DIR" | tee "$TEST_RESULT"

echo "⚖️ Math judging (no LLM)..."
$PYTHON math_judge.py "$RUN_DIR"

echo "📊 Recording..."
$PYTHON scoreboard.py record "$RUN_DIR" --task-type "math"
