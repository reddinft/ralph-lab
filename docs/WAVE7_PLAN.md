# Wave 7 Experiment Plan — Prompt Diversity Expansion

**Goal:** Address the #1 reviewer concern: routing recommendations based on 1–3 prompts per task type are narrow benchmark slices, not task-distribution characterisations.

**Target:** ≥10 diverse prompts per task type for all under-represented families.

**Timeline:** ~1 week (parallelisable across task types)

---

## Task Priority by Current Prompt Coverage

| Task type | Current unique prompts | Target | New prompts needed | Priority |
|---|---|---|---|---|
| math | 1 (GSM8K batch) | 10 | 9 new | 🔴 Critical |
| mmlu | 1 (20-question batch) | 10 | 9 new | 🔴 Critical |
| structured output | 2 | 10 | 8 new | 🔴 Critical |
| sql | 2 | 10 | 8 new | 🔴 Critical |
| instruction-following | 3 | 10 | 7 new | 🟠 High |
| data_generation | 2 | 10 | 8 new | 🟠 High |
| code_generation | 2 | 10 | 8 new | 🟡 Medium |
| debugging | 4 | 10 | 6 new | 🟡 Medium |
| algorithm | 33 (HumanEval) | ✅ | 0 | ✅ Already diverse |

---

## Wave 7a: Math (1 week, ~110 new runs)

**Current:** 1 prompt (10-problem GSM8K batch), n=30 across models
**Problem:** CI is within-batch variance, not task distribution variance

**New prompts (9 new batches):**
1. GSM8K problems 11–20 (word problems, arithmetic)
2. GSM8K problems 21–30 (multi-step reasoning)
3. GSM8K problems 31–40 (rates, ratios)
4. MATH level-1 problems (geometry)
5. MATH level-1 problems (algebra)
6. Mental arithmetic (speed/distance/time, single-step)
7. Unit conversion problems
8. Percentage/discount problems
9. Simple statistics (mean/median/mode)

**Models to run:** ministral-3:8b + claude-sonnet-4-6 (the two math-relevant models)
**Runs per prompt per model:** 5
**Total new runs:** 9 prompts × 2 models × 5 = 90 runs
**Expected time:** ~3 hours (local) + ~30 min (cloud)

---

## Wave 7b: Structured Output (1 week, ~160 new runs)

**Current:** 2 prompts (json-schema, json-schema-py), n=10 each
**Problem:** Both prompts are JSON schema enforcement — too narrow

**New prompts (8 new variants):**
1. OpenAPI spec generation (nested objects, required fields)
2. TypeScript interface generation from description
3. Database schema (SQL CREATE TABLE) from natural language
4. Config file (YAML/TOML) from spec
5. Form validation schema (Zod/Pydantic) generation
6. API response envelope with error cases
7. Deeply nested JSON (3+ levels) from plain text description
8. JSON with array constraints and enum fields

**Models:** deepseek-r1:8b, ministral-3:8b, claude-sonnet-4-6
**Runs per prompt per model:** 5
**Total new runs:** 8 × 3 × 5 = 120 runs
**Expected time:** ~4 hours

---

## Wave 7c: SQL (1 week, ~200 new runs)

**Current:** 2 prompts (sql-generation, sql-generation-hard), n=10 each
**Problem:** Only hard multi-join queries — doesn't represent full SQL distribution

**New prompts (8 new variants):**
1. Simple SELECT with WHERE clause (baseline)
2. Aggregation with GROUP BY and HAVING
3. JOIN between 2 tables
4. 3-table JOIN with aliasing
5. Subquery in WHERE clause
6. Window function (ROW_NUMBER, RANK)
7. CTE (WITH clause) query
8. INSERT/UPDATE statement generation

**Models:** qwen3:8b, qwen2.5-coder:latest, claude-sonnet-4-6
**Runs per prompt per model:** 5
**Total new runs:** 8 × 3 × 5 = 120 runs
**Expected time:** ~4 hours

---

## Wave 7d: Instruction-Following (2 weeks, ~210 new runs)

**Current:** 3 prompts (simple, medium, complex multi-constraint)
**Problem:** Most important finding (IF gap) has least prompt diversity AND judge bias concern

**New prompts (7 new variants — designed to probe constraint-following specifically):**
1. Tone constraint only (formal, no contractions, ≤100 words)
2. Format constraint only (bullet points, exactly 5 items)
3. Topic + length constraint (write about X in exactly 80 words)
4. Combined: topic + tone + forbidden word list
5. Persona constraint (write as a pirate, maintain consistently)
6. Structural constraint (AABB rhyme scheme, 4 stanzas)
7. Multi-modal constraint (combine 3 independent requirements)

**Models:** qwen2.5-coder:latest (local best), ministral-3:8b, claude-sonnet-4-6
**Human eval:** 2 raters on a stratified 30-run sample (this is the human eval the reviewer wants)
**Runs per prompt per model:** 5
**Total new runs:** 7 × 3 × 5 = 105 runs + human eval
**Expected time:** ~3 hours automated + ~2 hours human eval

---

## Wave 7e: MMLU (1 week, ~90 new runs)

**Current:** 1 prompt (20-question batch), n=10
**Problem:** One batch doesn't generalise

**New prompts (9 new batches from different MMLU categories):**
1. High school biology
2. High school chemistry  
3. College physics
4. World history
5. Economics
6. Computer science
7. Philosophy
8. Psychology
9. Medical terminology

**Models:** ministral-3:8b, granite4:tiny-h, claude-sonnet-4-6
**Runs per prompt per model:** 3
**Total new runs:** 9 × 3 × 3 = 81 runs
**Note:** Expected to confirm ceiling performance; faster to run

---

## Wave 7f: Data Generation (1 week, ~120 new runs)

**Current:** 2 prompts (json-transform pipeline)
**Target:** Diverse data wrangling tasks

**New prompts (8 new variants):**
1. CSV → JSON conversion with field mapping
2. Nested JSON flattening
3. Data deduplication logic
4. Schema migration (v1 → v2 transformation)
5. ETL pipeline (extract + transform + load spec)
6. Markdown table → JSON array
7. Log file parsing to structured output
8. API response normalisation

**Models:** ministral-3:8b, qwen3:8b, claude-sonnet-4-6
**Runs per prompt per model:** 5
**Total new runs:** 8 × 3 × 5 = 120 runs

---

## Wave 8: Human Evaluation (IF only, 2 weeks)

**Scope:** Stratified 50-run sample of instruction-following outputs
**Raters:** 2 independent (minimum)
**Protocol:**
- Blind rating (no model identity shown)
- Same rubric dimensions as LLM judge
- Cohen's Kappa for inter-rater reliability
- Compare to Sonnet scores + cross-judge scores

**This directly addresses the reviewer's biggest open concern.**

---

## Summary: Total New Runs

| Wave | Task | New runs | Est. time | Priority |
|---|---|---|---|---|
| 7a | Math | 90 | 3.5h | 🔴 |
| 7b | Structured output | 120 | 4h | 🔴 |
| 7c | SQL | 120 | 4h | 🔴 |
| 7d | Instruction-following | 105 | 3h | 🟠 |
| 7e | MMLU | 81 | 2h | 🟠 |
| 7f | Data generation | 120 | 4h | 🟡 |
| **Total** | | **636** | **~21h** | |
| 8 | Human eval (IF) | 50 rated | ~2h human | 🟠 |

**Running order:** 7a → 7b → 7c in parallel with 7e → 7d → 7f → 8

---

## What This Unlocks

After Wave 7:
- Every routing recommendation backed by ≥10 diverse prompts
- TOST CIs are sampling uncertainty over task distribution, not just within-prompt variance
- Reviewer concern #1 fully addressed
- "Preliminary/directional" caveats can be removed from Tier 1 claims

After Wave 8:
- Instruction-following moves from "cloud-default pending human validation" to validated
- Reviewer concern #2 (judge validity) addressed for the most critical task type
- IF tier status confirmed or revised with human-grounded evidence
