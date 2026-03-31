#!/bin/bash
set -e
TASK=$1
MODEL=$2
shift 2

PYTHON=/Users/loki/.pyenv/versions/3.14.3/bin/python3
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -z "$TASK" ] || [ -z "$MODEL" ]; then
    echo "Usage: ./run.sh <task> <model> [--max-iter N]"
    echo "Example: ./run.sh string-utils qwen2.5-coder:latest"
    echo ""
    echo "Available tasks:"
    ls "$SCRIPT_DIR/tasks/"
    echo ""
    echo "Available models (from ollama list):"
    ollama list 2>/dev/null | tail -n +2 | awk '{print "  " $1}' || echo "  (ollama not running?)"
    exit 1
fi

cd "$SCRIPT_DIR"

echo "🔮 Predicting best model..."
$PYTHON predict.py "tasks/$TASK" || true

echo "🔁 Running ralph loop..."
RUN_DIR=$($PYTHON ralph.py "tasks/$TASK" --model "$MODEL" "$@" 2>/dev/null | tail -1)

if [ -z "$RUN_DIR" ]; then
    echo "❌ ERROR: ralph.py did not return a run directory"
    exit 1
fi

echo "  Run dir: $RUN_DIR"

echo "🧪 Running tests..."
TEST_RESULT="$RUN_DIR/test_result.json"
$PYTHON run_tests.py "$RUN_DIR" | tee "$TEST_RESULT"

echo "⚖️ Judging..."
$PYTHON judge.py "$RUN_DIR" --task "$TASK" --test-result "$TEST_RESULT" 2>/dev/null

echo "📊 Recording..."
TASK_TYPE_FILE="$SCRIPT_DIR/tasks/$TASK/TASK_TYPE"
TASK_TYPE=$([ -f "$TASK_TYPE_FILE" ] && cat "$TASK_TYPE_FILE" || echo "code")
$PYTHON scoreboard.py record "$RUN_DIR" --task-type "$TASK_TYPE"

echo "🏆 Scoreboard:"
$PYTHON scoreboard.py show
