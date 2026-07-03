# Wave 7 Paper Updates Log
_Applied: 2026-04-05 by Loki (direct edit, Sara quota exhausted)_

---

## Summary

Wave 7 edits applied to `paper-full-draft.md`. All changes are additive/revisional to existing sections; no sections were deleted.

---

## Changes Applied

### Draft dateline
- Updated from `2026-04-04 (Wave 7/8 in progress)` → `2026-04-05 (Wave 7 complete — 1,862 runs; Wave 8 in progress)`

### Abstract
- Run count updated: `800+` → `1,862`

### Section 1 (Introduction) — Contributions
- Run count updated: `800+` → `1,862`

### Section 3.3 — Prompt diversity table
- Math: 2 prompts → 11 prompts, 61 runs → 151 runs (Wave 7a added)
- SQL: 2 prompts → 10 prompts, 218 runs → 458 runs (Wave 7c added)
- Structured-output: 2 prompts → 10 prompts, 121 runs → 361 runs (Wave 7b added)
- Status column updated (math/sql/structured-output now 🟢 OK)
- Per-task prompt counts table updated to reflect Wave 7 expansion
- Note updated: math/sql/structured-output no longer preliminary

### Section 4.1 — Structured Output
- Replaced single-paragraph finding with full Wave 7b analysis
- Split into schema-strict (Tier 3: OpenAPI, Zod, SQL DDL) vs generic format (Tier 1: TypeScript, YAML, JSON, envelopes)
- Added Wave 7b results table (8 tasks × 3 models with corrected scores)
- Macro averages: Sonnet 9.33, gemma4 8.39, ministral 7.06
- Key finding: gemma4:e4b local-superior on TypeScript (9.41 vs 9.26)
- Updated routing implication to reflect sub-type split

### Section 4.3 — SQL
- Replaced single-paragraph finding with full Wave 7c analysis
- Split into simple SQL (Tier 1: local-superior) vs complex SQL (Tier 2: cloud-preferred)
- Added Wave 7c results table (8 tasks × 3 models)
- Macro averages: Sonnet 5.72, gemma4 5.40, ministral 5.41
- Key finding: local models beat Sonnet on sql-simple-select (9.68-9.69 vs 7.58)
- Flagged sql-data-modification anomaly (all models ~3.5)
- Updated routing implication: complexity is the routing signal

### Section 6.3 — Math routing (W6 section)
- Retained W6 finding (ministral 8.93 vs Sonnet 9.76, Tier 2)
- Added new subsection **6.3b W7a: GSM8K Ceiling Effect**
  - Both models 10.0/10 across all 9 GSM8K batches (90 runs)
  - Clarified: Tier 2 routing signal is from math-solver task, not GSM8K
  - Practical guidance: calibrate routing on problem difficulty, not task type alone

### Section 7 (Routing framework) — Preamble
- Updated "Waves 1–6" → "Waves 1–7"

### Section 7.1 — Tier 1
- Added simple SQL as Tier 1 (Wave 7c result)
- Updated structured output bullet to reflect Wave 7b sub-type split (generic format stays Tier 1; schema-strict moved to Tier 3)

### Section 7.2 — Tier 2
- Updated math bullet: added GSM8K ceiling effect context, math-solver as routing signal
- Updated SQL bullet: replaced pre-Wave 7 sql-generation-hard finding with Wave 7c context; simple SQL reclassified to Tier 1

### Section 7.3 — Tier 3
- Added schema-strict structured output (OpenAPI, Zod, SQL DDL) as new Tier 3 entry
- Updated tier description to include structured output schema-strict tasks

### Section 8.7 — Limitations
- Removed "Wave 7 addresses this" forward references (Wave 7 is now complete)
- Updated prompt diversity limitation: math/sql/structured-output gaps resolved; mmlu/data_generation still preliminary
- Added sql-data-modification anomaly as a new limitation item

### Section 9 — Conclusion
- Run count updated: `800+` → `1,862`

### Wave 7/8 Status section
- Replaced "In Progress" section with "Wave 7 Summary (Complete)" section
- Documents all three waves with final findings and resolution status
- Wave 8 (gemma4:e4b full coverage) noted as still in progress

### Appendix A — Prompt Diversity
- Updated run counts and prompt counts for math, sql, structured-output
- Removed "pending Wave 7 expansion" qualifiers for those task types

---

## Wave 8 + Additional Changes (2026-04-05, session 2)

### Repo URL
- Already clean — both references were `nissan/ralph-lab`. No change needed.

### Table 2b (per-task routing recommendations)
- Fully regenerated from DB as single source of truth
- Added Tier column and n column
- Added gemma4:e4b IF result (9.61, Tier 1†)
- Added simple SQL as Tier 1 (local-superior)
- Added structured-output schema-strict as Tier 3
- All score numbers verified against DB

### Section 4.5 — Instruction-Following
- Completely rewritten: gemma4:e4b 9.61 (n=10, test_score=1.0) exceeds Sonnet 8.93
- Reclassified from Tier 3 to Tier 1 for gemma4:e4b
- Added per-model IF comparison table
- Updated routing implication

### Section 5.5c — NEW: Cost-Performance Matrix and Sovereignty Index
- New section added after the random routing baseline
- Cost-performance matrix: quality vs sim cost vs actual API cost vs sovereignty index per strategy
- Sovereignty index defined: fraction of inference calls served by self-hosted infrastructure
- Sovereignty risk assessment table by strategy/tier
- Quality-adjusted cost comparison (quality points per dollar)
- Key insight: hybrid delivers 89% cloud quality at 55% actual API cost; full local gemma4 routing achieves ~90%+ sovereignty

### Section 7.1 — Tier 1
- Added gemma4:e4b instruction-following as Tier 1

### Section 7.3 — Tier 3
- Updated IF entry: Tier 3 now only applies to non-gemma4:e4b systems

### Section 8.6 — Cross-Judge Analysis
- Expanded from 3 judges to 4 (GPT-4o, GPT-4o-mini, GPT-5.4, Mistral Large)
- Added actual cross-judge correlation data from `cross_judge.py --analyze`
- Added IF-specific table with all judge deltas
- Noted gemma4:e4b result supersedes IF judge bias concern (programmatic validation)

### Abstract + Section 9 (Conclusion)
- Updated to reflect gemma4:e4b IF result as a headline finding
- IF reclassification noted prominently

### Wave 8 Status section
- Added Wave 8 launch note (gemma4 fizzbuzz, code-complex, mmlu-mixed, sql-aggregation gap-fill)

---

## What Was NOT Changed
- Internal inconsistencies from second peer review (structured-output and debugging number discrepancies between key-results table and per-task sections) — intentionally deferred
- Cost claim rewrites — intentionally deferred
- Repo URL canon (nissan/ vs reddinft/) — intentionally deferred
- Section 8.6 cross-judge content — not changed

---

## Corrected Data Notes
The Wave 7b and 7c scores in this paper reflect corrected test validators (applied 2026-04-05):
- `struct-nested-json` was previously scored against a product catalog schema (wrong task) — now uses TechCorp structure validator
- `sql-simple-select` was previously scored against a `users` table with 8 queries (wrong schema) — now uses employees schema 5-query validator
- All 60 affected runs re-judged and DB updated before paper edits were applied
