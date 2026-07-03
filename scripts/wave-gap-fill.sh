#!/usr/bin/env bash
# wave-gap-fill.sh — Fill all missing model × task combinations
#
# Strategy:
#   LOCAL_MODELS  → run immediately, free
#   SONNET        → gated: only runs if INCLUDE_SONNET=1 is set
#
# Usage:
#   bash scripts/wave-gap-fill.sh                     # local models only
#   INCLUDE_SONNET=1 bash scripts/wave-gap-fill.sh    # all including Sonnet
#   bash scripts/wave-gap-fill.sh --dry-run           # preview only

set -euo pipefail

RALPH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="/Users/loki/.pyenv/versions/3.14.3/bin/python3"
RUNS_PER_CELL=5
INCLUDE_SONNET="${INCLUDE_SONNET:-0}"
DRY_RUN=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN="yes" ;;
    *) echo "Unknown arg: $1"; exit 1 ;;
  esac
  shift
done

cd "$RALPH_DIR"

# ── Model definitions ──────────────────────────────────────────────────────────
LOCAL_MODELS=("ministral-3:8b" "gemma4:e4b")
SONNET="claude-sonnet-4-6"

# ── Task groups ───────────────────────────────────────────────────────────────
# Core tasks where we want ALL models (local + Sonnet)
CORE_TASKS=(
  "algorithmic-hard"
  "bug-finding-hard"
  "instruction-following"
  "json-schema"
  "json-transform"
  "sql-generation"
  "sql-generation-hard"
  "math-solver"
)

# Structured output wave (Wave 7b)
STRUCT_TASKS=(
  "struct-openapi"
  "struct-typescript"
  "struct-sql-ddl"
  "struct-yaml-config"
  "struct-zod-schema"
  "struct-api-envelope"
  "struct-nested-json"
  "struct-array-constraints"
)

# Wave 7c — new SQL tasks (no runs for any model yet)
WAVE7C_TASKS=(
  "sql-simple-select"
  "sql-aggregation"
  "sql-two-join"
  "sql-multi-join"
  "sql-window-functions"
  "sql-cte-recursive"
  "sql-data-modification"
  "sql-query-optimisation"
)

# HumanEval batch — local models only (n=1 spot checks, not full 5-run cells)
# Skipping these for now — too many tasks (33), low signal at n=1
# Add to a dedicated wave if needed.

ALL_LOCAL_TASKS=("${CORE_TASKS[@]}" "${STRUCT_TASKS[@]}" "${WAVE7C_TASKS[@]}")
ALL_SONNET_TASKS=("${CORE_TASKS[@]}" "${STRUCT_TASKS[@]}" "${WAVE7C_TASKS[@]}")

# ── Helper ────────────────────────────────────────────────────────────────────
run_cell() {
  local TASK=$1 MODEL=$2 STRATEGY=$3
  local TASK_DIR="$RALPH_DIR/tasks/$TASK"

  if [ ! -d "$TASK_DIR" ]; then
    echo "  ⚠️  Task dir missing: $TASK_DIR — skip"
    return
  fi

  local EXISTING
  EXISTING=$(sqlite3 "$RALPH_DIR/scores.db" \
    "SELECT COUNT(*) FROM runs WHERE task='$TASK' AND model='$MODEL';" 2>/dev/null || echo 0)
  local NEEDED=$(( RUNS_PER_CELL - EXISTING ))

  if [[ $NEEDED -le 0 ]]; then
    echo "  SKIP $TASK / $MODEL (already $EXISTING/$RUNS_PER_CELL)"
    return
  fi

  echo "  RUN  $TASK / $MODEL ($EXISTING existing, need $NEEDED more)"
  [[ -n "$DRY_RUN" ]] && return

  for RUN in $(seq 1 $NEEDED); do
    bash "$RALPH_DIR/run.sh" "$TASK" "$MODEL" --strategy "$STRATEGY" || \
      echo "  ⚠️  run.sh non-zero for $TASK $MODEL run $RUN (continuing)"
    sleep 2
  done
}

# ── Header ────────────────────────────────────────────────────────────────────
echo "================================================================"
echo "Wave Gap Fill — $(date '+%Y-%m-%d %H:%M')"
echo "Local models: ${LOCAL_MODELS[*]}"
echo "Sonnet: $([ "$INCLUDE_SONNET" = "1" ] && echo "INCLUDED" || echo "EXCLUDED (set INCLUDE_SONNET=1 to enable)")"
[[ -n "$DRY_RUN" ]] && echo "MODE: DRY RUN"
echo "================================================================"
echo ""

# ── Local model gap fill ──────────────────────────────────────────────────────
echo "── LOCAL MODELS ──"
for TASK in "${ALL_LOCAL_TASKS[@]}"; do
  for MODEL in "${LOCAL_MODELS[@]}"; do
    run_cell "$TASK" "$MODEL" "local-routed"
  done
done

# ── Sonnet gap fill (gated) ───────────────────────────────────────────────────
if [[ "$INCLUDE_SONNET" == "1" ]]; then
  echo ""
  echo "── SONNET ──"
  export ANTHROPIC_API_KEY=$(op read "op://OpenClaw/Anthropic API Key/notesPlain" 2>/dev/null)
  if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "❌ ERROR: Could not read Anthropic API key"
    exit 1
  fi
  echo "✅ Sonnet API key loaded"
  for TASK in "${ALL_SONNET_TASKS[@]}"; do
    run_cell "$TASK" "$SONNET" "cloud-only"
  done
fi

# ── Final scoreboard ──────────────────────────────────────────────────────────
echo ""
echo "================================================================"
echo "Gap fill complete!"
if [[ -z "$DRY_RUN" ]]; then
  echo ""
  $PYTHON "$RALPH_DIR/scoreboard.py" show
fi
echo "================================================================"
