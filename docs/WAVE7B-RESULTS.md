# Wave 7b — Structured Output Experiment Results

## Status: 🔄 RUNNING IN BACKGROUND

**Started:** 2026-04-03 ~12:20 AEST  
**Background PID:** 14769  
**Log file:** `/tmp/wave7b.log`

---

## Experiment Configuration

| Parameter | Value |
|---|---|
| Tasks | 8 structured output tasks |
| Models | ministral-3:8b (local-routed), claude-sonnet-4-6 (cloud-only) |
| Runs per cell | 5 |
| Total planned runs | 80 (16 cells × 5 runs) |
| Script | `scripts/wave7b.sh` |

### Tasks
1. `struct-openapi` — OpenAPI 3.0 spec generation (YAML)
2. `struct-typescript` — TypeScript interface/type generation
3. `struct-sql-ddl` — SQL DDL schema generation
4. `struct-yaml-config` — YAML configuration file generation
5. `struct-zod-schema` — Zod schema generation
6. `struct-api-envelope` — API response envelope/wrapper
7. `struct-nested-json` — Nested JSON structure generation
8. `struct-array-constraints` — JSON array with constraints

All tasks have `TASK_TYPE=structured-output`.

---

## Monitor Commands

```bash
# Tail live log
tail -f /tmp/wave7b.log

# Check overall progress
sqlite3 ~/projects/ralph-lab/scores.db \
  "SELECT task, model, COUNT(*) as n, ROUND(AVG(total_score),2) as avg \
   FROM runs WHERE task LIKE 'struct-%' \
   GROUP BY task, model ORDER BY task, model;"

# Check if background process is still running
ps aux | grep wave7b

# Full leaderboard including struct tasks
cd ~/projects/ralph-lab && /Users/loki/.pyenv/versions/3.14.3/bin/python3 scoreboard.py show
```

---

## Early Results (as of ~12:25 AEST)

Runs in progress. 2 of 80 recorded so far (both struct-openapi / ministral-3:8b).

⚠️ **Note:** Early runs show `total_score=0.0` due to judge returning verbose text instead of valid JSON. This is a known framework issue with structured-output tasks (no Python test files, judge gets confused by test_result saying "No Python files"). The actual model outputs are valid YAML/JSON. Score data should be interpreted with this caveat — or re-judged after wave completes.

Run logs confirm ministral-3:8b is producing well-formed OpenAPI YAML on first iteration.

---

## Results After Completion

_Update this section once wave7b.sh finishes._

```bash
sqlite3 ~/projects/ralph-lab/scores.db \
  "SELECT task, model, COUNT(*) as n, \
          ROUND(AVG(total_score),2) as avg, \
          ROUND(AVG(llm_judge_score),2) as avg_judge \
   FROM runs WHERE task LIKE 'struct-%' \
   GROUP BY task, model ORDER BY task, model;"
```

---

## Notes

- ministral-3:8b runs take ~105s each (Ollama local inference)
- claude-sonnet-4-6 runs significantly faster (cloud)
- Wave resumes automatically if interrupted (checks `EXISTING` count before running)
- Judge invalid-JSON issue: `judge.py` needs a structured-output-aware rubric or retry for YAML/non-Python tasks
