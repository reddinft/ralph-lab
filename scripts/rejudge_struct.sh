#!/usr/bin/env bash
# Re-judge all struct-* runs that scored 0.0 (judge bug — applied pytest to YAML/JSON/TS files)
# Safe to re-run: overwrites judge_result.json and updates DB via scoreboard.py

set -euo pipefail

RALPH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="/Users/loki/.pyenv/versions/3.14.3/bin/python3"

export ANTHROPIC_API_KEY=$(op read "op://OpenClaw/Anthropic API Key/notesPlain" 2>/dev/null)
if [ -z "$ANTHROPIC_API_KEY" ]; then
  echo "❌ ERROR: Could not read Anthropic API key"
  exit 1
fi
echo "✅ API key loaded"

# Find all struct-* run dirs where total_score = 0.0 in DB
ZERO_RUNS=$(sqlite3 "$RALPH_DIR/scores.db" \
  "SELECT run_id, task, model FROM runs WHERE task LIKE 'struct-%' AND total_score = 0.0;")

if [ -z "$ZERO_RUNS" ]; then
  echo "No zero-scored struct runs found."
  exit 0
fi

echo "Re-judging zero-scored struct runs..."
echo "$ZERO_RUNS"
echo ""

COUNT=0
while IFS='|' read -r RUN_ID TASK MODEL; do
  # Normalise model name for dir path (colons → underscores)
  MODEL_DIR=$(echo "$MODEL" | tr ':' '_')
  RUN_DIR="$RALPH_DIR/runs/$TASK/$MODEL_DIR/$RUN_ID"

  if [ ! -d "$RUN_DIR" ]; then
    echo "⚠️  Run dir not found: $RUN_DIR — skipping"
    continue
  fi

  echo "── Re-judging: $TASK / $MODEL / $RUN_ID"

  # Re-judge with correct rubric (auto-detected via TASK_TYPE)
  $PYTHON "$RALPH_DIR/judge.py" "$RUN_DIR" --task "$TASK" 2>&1

  # Re-record in DB (scoreboard.py record will UPDATE existing row)
  TASK_TYPE=$(cat "$RALPH_DIR/tasks/$TASK/TASK_TYPE" 2>/dev/null || echo "code")
  $PYTHON "$RALPH_DIR/scoreboard.py" record "$RUN_DIR" --task-type "$TASK_TYPE" 2>&1 || true

  COUNT=$((COUNT + 1))
  sleep 2  # rate limit buffer
done <<< "$ZERO_RUNS"

echo ""
echo "✅ Re-judged $COUNT runs."
echo ""
echo "Updated scores:"
sqlite3 "$RALPH_DIR/scores.db" \
  "SELECT task, model, COUNT(*) as n, ROUND(AVG(total_score),2) as avg FROM runs WHERE task LIKE 'struct-%' GROUP BY task, model ORDER BY task, model;"
