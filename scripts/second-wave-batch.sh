#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
MAX_ITER="${MAX_ITER:-6}"
DRY_RUN="${DRY_RUN:-0}"

run_cmd() {
    echo "+ $*"
    if [ "$DRY_RUN" = "1" ]; then
        return 0
    fi
    "$@"
}

run_triplicate() {
    local task="$1"
    local model="$2"
    for n in 1 2 3; do
        printf "\n=== [%s/3] task=%s model=%s ===\n" "$n" "$task" "$model"
        run_cmd "$ROOT_DIR/run.sh" "$task" "$model" --max-iter "$MAX_ITER"
    done
}

run_repeat() {
    local count="$1"
    local task="$2"
    local model="$3"
    for ((n=1; n<=count; n++)); do
        printf "\n=== [%s/%s] task=%s model=%s ===\n" "$n" "$count" "$task" "$model"
        run_cmd "$ROOT_DIR/run.sh" "$task" "$model" --max-iter "$MAX_ITER"
    done
}

echo "Ralph second-wave batch"
echo "ROOT_DIR=$ROOT_DIR"
echo "MAX_ITER=$MAX_ITER"
echo "DRY_RUN=$DRY_RUN"
echo

echo "Phase 1/5: H7 instruction-following-medium (4 models x 3 = 12 runs)"
for model in \
    qwen3:8b \
    qwen2.5-coder:latest \
    ministral-3:8b \
    qwen3:1.7b
    do
    run_triplicate instruction-following-medium "$model"
done

printf "\nPhase 2/5: H8 bug split (3 models x 2 tasks x 3 = 18 runs)\n"
for model in \
    qwen3:8b \
    qwen2.5-coder:latest \
    ministral-3:8b
    do
    run_triplicate bug-finding-detect-only "$model"
    run_triplicate bug-finding-fix-only "$model"
done

printf "\nPhase 3/5: H9 schema-repair (4 models x 3 = 12 runs)\n"
for model in \
    granite4:tiny-h \
    qwen3:8b \
    qwen2.5-coder:latest \
    ministral-3:8b
    do
    run_triplicate schema-repair "$model"
done

printf "\nPhase 4/5: H10 sql-generation-hard (5 models x 3 = 15 runs)\n"
for model in \
    qwen2.5-coder:latest \
    qwen3:8b \
    deepseek-r1:8b \
    qwen2.5:latest \
    ministral-3:8b
    do
    run_triplicate sql-generation-hard "$model"
done

printf "\nPhase 5/5: H4/H11 json-transform-explicit (qwen2.5-coder x 5 = 5 runs)\n"
run_repeat 5 json-transform-explicit qwen2.5-coder:latest

printf "\nPlanned total: 62 runs\n"
echo "Done."
