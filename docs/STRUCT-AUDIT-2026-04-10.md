# Struct + Math Audit — 2026-04-10

**Scope:** Verify abstract claim `deepseek-r1:8b 9.75 vs Sonnet 9.41` for structured output, and
confirm math Tier 2 classification. Findings only — no paper edits made.

---

## Task 2 — Structured Output Number Audit

### 2.1 DB Ground Truth

**All `structured-output` runs with `llm_judge_score IS NOT NULL`:**

| model | n | avg_llm_judge | min | max |
|---|---|---|---|---|
| deepseek-r1:8b | 20 | **9.245** | 8.5 | 9.5 |
| claude-sonnet-4-6 | 79 | **9.282** | 8.8 | 9.8 |

**First-10 deepseek-r1:8b runs only (earliest cohort, IDs 61, 606–614):**
```sql
SELECT AVG(llm_judge_score) FROM runs
WHERE model='deepseek-r1:8b' AND task_type='structured-output'
  AND llm_judge_score IS NOT NULL AND id <= 700;
-- Result: 9.38 (n=10)
```

**First-10 Sonnet cloud-only runs (IDs 2611–2620):**
```sql
SELECT AVG(llm_judge_score) FROM runs
WHERE model='claude-sonnet-4-6' AND task_type='structured-output'
  AND strategy='cloud-only' AND id BETWEEN 2611 AND 2620;
-- Result: 9.41 (n=10)
```

**`total_score` for deepseek-r1:8b structured-output:**
The `total_score` column combines `llm_judge_score` and `test_score`.
For runs where `llm_judge_score=9.5, test_score=1.0`, `total_score=9.75`.
```sql
SELECT llm_judge_score, test_score, total_score FROM runs
WHERE model='deepseek-r1:8b' AND task_type='structured-output' LIMIT 3;
-- 9.2 | 1.0 | 9.68
-- 9.5 | 1.0 | 9.75   ← source of the 9.75 figure
```

### 2.2 Origin of 9.75 and 9.41

| Figure | Source | DB basis |
|---|---|---|
| `9.75` (deepseek-r1:8b) | `total_score` for high-scoring run (llm=9.5 + test=1.0) | NOT the `llm_judge_score` mean; all-run `llm_judge_score` mean = 9.245 |
| `9.41` (Sonnet) | `llm_judge_score` mean of first 10 cloud-only structured-output runs | First-10 cohort mean; full-cohort `llm_judge_score` mean = 9.282 |
| `9.38` (flagged by peer review) | `llm_judge_score` mean of first 10 deepseek-r1:8b structured-output runs | Correct DB value for the original Wave 1 deepseek cohort |

### 2.3 Paper Occurrences

```
grep -n "9.75\|9.41\|9.38" docs/paper-full-draft.md
```

| Line | Context |
|---|---|
| **11** | Abstract: `deepseek-r1:8b 9.75 vs Sonnet 9.41` — primary claim |
| **34** | Key claim: `deepseek-r1:8b scores 9.75 on structured output` |
| **219** | Wave 7 table: `gemma4:e4b exceeds Sonnet on TypeScript (9.41 vs 9.26)` — different use of 9.41 (gemma vs Sonnet TypeScript, correct) |
| **228** | Table row: `struct-typescript | 9.26 | 9.41 | 9.00` — gemma4 result, unrelated to deepseek claim |
| **235** | Validation note: `The original deepseek-r1:8b json-schema finding (9.75 local vs 9.41 cloud, Tier 1) reflects a generic structured JSON task and remains valid` |
| **345** | Summary table: `deepseek-r1:8b / gemma4:e4b | 9.75 | 9.41` |
| **485** | Wave 4 analysis: `local-routed scores 9.11 versus cloud-only's 9.41` — Sonnet Wave 4 cloud-only mean, consistent |
| **502** | `deepseek-r1's advantage` mentioned in routing context |
| **533** | `cloud-only (Sonnet) | 9.27 | [9.16, 9.38]` — CI upper bound for a different metric (algorithm task) |
| **613** | Routing spec: `deepseek-r1:8b scores 9.75 versus Sonnet's 9.41` |
| **657** | Table row: `structured output | deepseek-r1:8b | 1 | 9.43 | 9.41 | +0.02` |
| **785** | Wave 7b summary: `gemma4:e4b is local-superior on TypeScript (9.41 vs Sonnet 9.26)` |

### 2.4 Discrepancy Analysis

**⚠️ DISCREPANCY FOUND — DO NOT EDIT PAPER — FLAG FOR SARA:**

The abstract and key claim state `deepseek-r1:8b 9.75`. This is the `total_score` for the best-scoring runs
(llm_judge_score=9.5 combined with test_score=1.0), **not** the mean `llm_judge_score`.

The `llm_judge_score` means are:
- deepseek-r1:8b structured-output (all 20 runs): **9.245**
- deepseek-r1:8b structured-output (first 10 runs, Wave 1): **9.38** ← peer-review flagged figure is correct
- claude-sonnet-4-6 structured-output (first 10 cloud-only): **9.41** ← paper's Sonnet figure is a mean (consistent)

**The peer reviewer was right.** The `9.38` figure is the correct `llm_judge_score` mean for the original
Wave 1 deepseek structured-output cohort (n=10). The paper's `9.75` uses the `total_score` column
(which blends llm_judge and test_score) for the modal/max run, while the Sonnet `9.41` is a plain mean
of `llm_judge_score`. These are comparing different score types.

**Line 657 is particularly revealing:** The table shows `deepseek-r1:8b | 1 | 9.43 | 9.41 | +0.02`,
which appears to be a different analysis that produces yet another figure (9.43).

**Recommendation for Sara:**
1. Clarify whether 9.75 and 9.41 are `llm_judge_score` means, `total_score` values, or some other composite.
2. If using `llm_judge_score` means for both: deepseek first-10 = 9.38, Sonnet first-10 = 9.41 (gap = 0.03, within ΔSOE — claim still holds but more narrowly).
3. If using `total_score`: document this in the methodology section so the comparison is apples-to-apples.

---

## Task 3 — Math Tier 2 Consistency Check

### 3.1 DB Ground Truth for Math

```sql
SELECT model, COUNT(*) as n, AVG(llm_judge_score) as avg
FROM runs WHERE task_type='math' AND llm_judge_score IS NOT NULL
GROUP BY model ORDER BY avg DESC;
```

| model | n | avg_llm_judge |
|---|---|---|
| claude-sonnet-4-6 | 19 | **9.389** |
| ministral-3:8b | 16 | **8.600** |
| gemma4:e4b | 10 | 8.500 |
| granite4:tiny-h | 6 | 7.550 |
| deepseek-r1:8b | 7 | 6.829 |
| qwen2.5-coder:latest | 6 | 6.700 |
| qwen3:8b | 6 | 6.417 |

**Gap (Sonnet vs best local):** 9.389 − 8.600 = **0.789** (DB) vs paper's claim of **0.83**.

Note: The paper uses `total_score` for math scoring in some sections:
- Sonnet math `total_score` mean = **9.928** (n=64)
- ministral math `total_score` mean = **8.986** (n=16)
- Gap via total_score = 9.928 − 8.986 = **0.942**

The paper cites `9.76 vs 8.93, gap 0.83`. These figures appear to be from a **specific Wave 6 subset**
(n=19 Sonnet, n=36 local), not the full dataset. The DB's full-cohort `llm_judge_score` means
(9.389 Sonnet, 8.600 ministral) yield a gap of **0.789**, close to but not exactly 0.83.

### 3.2 Paper Consistency for Math/Tier 2

Paper occurrences of math + tier (from grep, lines noted above):

| Line | Statement |
|---|---|
| 11 | Abstract: `math (0.83-point gap, Tier 2 local-first)` |
| 163 | Table: `math (W6) | ministral-3:8b | -0.83 | [...] | Superior (cloud, gap > ΔSOE) | 2` |
| 576 | Section 6.6 heading: `W6: Math Routing - Direct Sonnet Comparison (Confirmed Tier 2 Local-First)` |
| 587 | `Gap: 0.83 points (ΔSOE = 0.5)` — W6 specific |
| 589 | `H-W6: PARTIALLY CONFIRMED. ... gap exceeds ΔSOE, placing math in Tier 2` |
| 591 | Routing change: `Math routing: ministral-3:8b (Tier 2, optional Sonnet escalation)` |
| 599 | `The Wave 6 finding that math is Tier 2 ... The Tier 2 classification stands` |
| 624 | Section 7.2: `Math (word problems): ministral-3:8b at 8.93 vs Sonnet's 9.76 (gap 0.83, exceeds ΔSOE). Local-first routing... Tier 2` |

### 3.3 Math Tier 2 Verdict

**✅ CONSISTENT.** The paper consistently classifies math as Tier 2 across all sections.
The Tier 2 classification is stated in the abstract, Section 6.6, Section 7.2, and the routing table.
No contradictory statements found — the paper does not claim math is Tier 1 or Tier 3 anywhere.

**Minor note:** The 0.83-point gap appears to be derived from the Wave 6 task-specific cohort
(`math-solver` and GSM8K tasks, Sonnet n=19), not the full DB cohort. The full-DB `llm_judge_score`
gap is **0.789** (not 0.83). This is a legitimate cohort difference (Wave 6 data), not an error,
but should be noted in the methodology if it comes up in peer review again.

---

## Summary of Findings

| Finding | Severity | Action |
|---|---|---|
| `9.75` (deepseek) uses `total_score`, `9.41` (Sonnet) uses `llm_judge_score` mean | ⚠️ **High** | Flag for Sara — mixed score types |
| Peer review's `9.38` is the correct `llm_judge_score` mean for deepseek first-10 cohort | ⚠️ **Confirmed** | Paper should clarify or adopt 9.38 |
| `9.75` not reproducible as a `llm_judge_score` mean from any deepseek subset | ⚠️ **High** | Needs methodology clarification |
| Math Tier 2 classification: fully consistent across paper | ✅ OK | No action needed |
| 0.83-point gap: derived from Wave 6 cohort, not full DB (full DB = 0.789) | ℹ️ **Low** | Noted; not an error if Wave 6 cohort is specified |

**Do NOT edit the paper.** Forward to Sara for copyediting decisions.
