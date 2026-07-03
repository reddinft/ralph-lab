# Wave 7a — Math Batch Experiment Results

## Status: 🟡 RUNNING IN BACKGROUND

**Script:** `scripts/wave7a.sh`  
**PID:** 80853  
**Started:** 2026-04-03 ~10:13 AEST  
**Expected completion:** ~3-4 hours from start  

## Experiment Design

| Parameter | Value |
|-----------|-------|
| Tasks | hf-gsm8k-b2 through hf-gsm8k-b10 (9 tasks) |
| Models | ministral-3:8b (local-routed), claude-sonnet-4-6 (cloud-only) |
| Runs per cell | 5 |
| Total planned | 90 runs (18 cells × 5) |
| Judge | math-exact-match (no LLM judge needed — test score = final score) |

## Key Engineering Notes

- **math_judge.py** created: synthetic judge bypass for math tasks (test score = 100% weight, no Anthropic API call)
- **run_math.sh** created: math-specific runner using `math_judge.py` instead of LLM `judge.py`
- **API key fix**: `ANTHROPIC_API_KEY` env var had depleted credits; wave7a.sh overrides with 1Password key
- **Idempotency**: script checks existing DB run counts and skips completed cells
- **Backfill**: 5 ministral-3:8b runs and 1 claude-sonnet-4-6 run from initial test pre-populated in DB

## Monitor Commands

```bash
# Watch live log
tail -f /tmp/wave7a.log

# Check DB progress
sqlite3 /Users/loki/projects/ralph-lab/scores.db \
  "SELECT task, model, COUNT(*) as n, ROUND(AVG(total_score),2) as avg \
   FROM runs WHERE task LIKE 'hf-gsm8k-b%' \
   GROUP BY task, model ORDER BY task, model;"

# Check if still running
ps aux | grep wave7a
```

## Results (in progress)

| Task | ministral-3:8b (n) | ministral avg | sonnet-4-6 (n) | sonnet avg | gap (Δ) |
|------|-------------------|---------------|----------------|------------|---------|
| hf-gsm8k-b2 | 6 | 10.0 | 5 | 10.0 | 0.0 |
| hf-gsm8k-b3 | — | — | — | — | — |
| hf-gsm8k-b4 | — | — | — | — | — |
| hf-gsm8k-b5 | — | — | — | — | — |
| hf-gsm8k-b6 | — | — | — | — | — |
| hf-gsm8k-b7 | — | — | — | — | — |
| hf-gsm8k-b8 | — | — | — | — | — |
| hf-gsm8k-b9 | — | — | — | — | — |
| hf-gsm8k-b10 | — | — | — | — | — |

*Target ΔSOE threshold: 0.5 (gap above this = cloud advantage)*

---
*Last updated: 2026-04-03 10:15 AEST — wave running, b2 complete*
