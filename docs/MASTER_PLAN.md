# Ralph Lab — Master Plan
_Author: Loki | Created: 2026-04-03 | Status: ACTIVE_
_Goal: Academic-quality arXiv paper + best-possible OpenClaw routing config_

---

## Context

**What we have:**
- 1,102 runs across 9 task types, 12 models, 54 unique task prompts
- Complete paper draft (Waves 1–6) with peer review feedback received
- Verdict: "Major revision / weak reject for an archival ML venue, but encouraging"
- Harness is solid. Thesis is valid. Issues are methodological presentation + 3 genuine data gaps.
- `cross_judge.py` is written and ready to run
- `test_score` programmatic scoring partially exists in DB (473 runs with it — underutilised in paper)

**Two goals, one plan:**
1. **OpenClaw routing:** Every routing decision backed by ≥10 diverse prompts, cross-judge validated
2. **arXiv paper:** Address all 6 reviewer concerns with evidence, not just writing fixes

---

## Current Weaknesses (from DB analysis)

### Prompt diversity (the core gap)

| Task type | Unique prompts | Status | Fix needed |
|---|---|---|---|
| mmlu | **1** | 🔴 Critical | 9 new category batches |
| data_generation | **2** | 🔴 Critical | 8 new task types |
| math | **2** | 🔴 Critical | 9 new GSM8K batches |
| sql | **2** | 🟠 High | 8 new SQL variants |
| structured-output | **2** | 🟠 High | 8 new format variants |
| instruction-following | **3** | 🟠 High | 7 new variant prompts |
| debugging | 4 | 🟡 Medium | 6 new variants |
| code | 10 | 🟢 OK | Minor additions |
| algorithm | 32 (HumanEval) | ✅ Strong | None needed |

### Programmatic scoring (underreported — already partially there!)

| Task type | Runs with test_score | Coverage | Paper status |
|---|---|---|---|
| sql | 173/218 | 79% | ❌ Not in paper |
| code | 81/189 | 43% | ❌ Not in paper |
| algorithm | 69/157 | 44% | ❌ Not in paper |
| structured-output | 50/121 | 41% | ❌ Not in paper |
| math | 34/61 | 56% | ❌ Not in paper |
| data_generation | 0/80 | 0% | n/a |

**This is a hidden asset.** We have 400+ runs with programmatic test scores. The paper doesn't mention them. Surfacing this immediately addresses Reviewer Issue 5 (judge bias) for objective task types.

---

## The Plan — 5 Phases

---

## Phase 0: Editorial Fixes (no new experiments)
**Target: 1 session (~4h) | Who: Sara (paper edits) + Kit (README fix)**
**Goal: Paper internally consistent before adding new data**

These are pure writing fixes. No new runs needed. Do these first so Wave 7 additions slot into a clean doc.

| Fix | Section | Time |
|---|---|---|
| F1: Reconcile task count to 9 everywhere (Table 1→9 rows, Abstract "six" → "six-task strategy comparison") | Table 1, Abstract, all prose | 30 min |
| F2: Pin Wave 4 scorecard to explicit batch (before 2026-03-31 06:00 UTC, git commit 3a80953) | Section 5.3 | 20 min |
| F3: Update repo README — Wave 4 scorecard vs cumulative averages (separate table) | README.md | 15 min |
| F4: Rewrite Section 3.3 with honest per-task prompt counts + diversity table | Section 3.3, new Appendix A | 45 min |
| F5: Rewrite CI/equivalence language using ΔSOE=0.5 + TOST framing throughout | Section 3.3, W5-B, all CIs | 45 min |
| F6: Fix math contradiction — Section 6.3 says "cloud-escalated", Section 7 says "local Tier 2" — resolve once Wave 6 math data is in | Section 6.3, 7, Table 5 | 20 min |
| F7: Expand Limitations: be explicit about judge bias, prompt diversity gaps, W5-E n=5, IF pending human eval | Section 8.7 | 20 min |
| F8: Add programmatic test score acknowledgment — we have 400+ runs with test_score; paper should cite these as bias mitigation for objective tasks | Section 3, 8.6 | 30 min |

**Acceptance criteria:** Paper reads consistently. One number for task types everywhere. Wave 4 batch is pinned. Prompt diversity table exists in appendix.

---

## Phase 1: Cross-Judge Validation
**Target: 1 session (~3h) | Who: Kit (run cross_judge.py)**
**Goal: Address reviewer's strongest concern — Sonnet judging its own outputs**

`cross_judge.py` already exists. This is an execution task, not a build task.

**Run plan:**
```bash
# Step 1: Stratified 50-run sample (all task types + both local and cloud)
python3 cross_judge.py --judge openai/gpt-4o --runs 50 --sample stratified

# Step 2: Correlation analysis
python3 cross_judge.py --analyze
```

**What we need from the analysis:**
- Pearson correlation between Sonnet scores and GPT-4o scores
- Mean score delta per task type
- Identify any task types with high disagreement (>1pt delta)

**Acceptance criteria:**
- Correlation ≥ 0.85 across all task types → bias concern substantially mitigated
- For any task type with >1pt delta → flag as "higher uncertainty" in paper
- Instruction-following specifically: if GPT-4o agrees on the local/cloud gap direction, Tier 3 routing is validated

**Paper output:** New Section 8.6 paragraph (or update existing) with correlation table. If correlation is strong, this is a major reviewer win.

**Cost estimate:** 50 GPT-4o judge calls × ~$0.01/call = ~$0.50

---

## Phase 2: Programmatic Scoring — Surface What We Have
**Target: 1 session (~2h) | Who: Kit (analysis script) + Sara (paper section)**
**Goal: Report test_score data that's already in the DB but not in the paper**

We have 400+ runs with `test_score` already in `scores.db`. This is objective, bias-free scoring. The paper doesn't acknowledge it. This is the lowest-effort, highest-impact fix for the judge-bias concern.

**Tasks:**
1. **Analysis script:** Pull test_score vs total_score correlation per task type
   - SQL (173 runs): already strong coverage
   - Code/algorithm (69-81 runs): HumanEval pass rates
   - Structured-output (50 runs): schema validation
   - Math (34 runs): correctness check

2. **Report:** For each task type with ≥30 programmatic scores:
   - Pearson r between programmatic score and LLM judge score
   - If r ≥ 0.85: "LLM judge is a reliable proxy for objective scoring on this task type"
   - If r < 0.70: flag as "programmatic and judge scores diverge — investigate"

3. **Paper integration:** New "Programmatic Scoring Validation" subsection (Section 3.4 or 8.6)
   - Table: task type | programmatic method | n | r(judge, programmatic) | mean delta

**Acceptance criteria:**
- Script runs clean, produces correlation table
- For SQL + code + algorithm + structured-output: correlation ≥ 0.80 → cite as objective validation
- Integrated into paper draft cleanly

---

## Phase 3: Wave 7 — Prompt Diversity Expansion
**Target: 1 week | Who: Kit (task scaffolding + runs) + Loki (orchestration)**
**Goal: ≥10 diverse prompts per task type — routing claims generalise beyond narrow benchmarks**

This is the largest experimental block. Broken into 6 parallel-ish sub-waves.

### Wave 7a — Math (🔴 Critical)
**New prompts:** 9 additional GSM8K-style batches (10 problems each)
**Models:** ministral-3:8b + claude-sonnet-4-6
**Runs:** 9 prompts × 2 models × 5 = **90 new runs**
**Hypothesis to test:** H-W7a: ministral-3:8b within ΔSOE=0.5 of Sonnet on diverse math prompts

Prompt batches:
1. GSM8K problems 11–20 (word problems, arithmetic)
2. GSM8K problems 21–30 (multi-step)
3. GSM8K 31–40 (rates, ratios)
4. MATH level-1 geometry
5. MATH level-1 algebra
6. Mental arithmetic (speed/distance/time)
7. Unit conversion
8. Percentage/discount
9. Simple statistics (mean/median/mode)

### Wave 7b — Structured Output (🔴 Critical)
**New prompts:** 8 format variants beyond JSON schema
**Models:** deepseek-r1:8b + ministral-3:8b + claude-sonnet-4-6
**Runs:** 8 × 3 × 5 = **120 new runs**

Prompt variants:
1. OpenAPI spec generation
2. TypeScript interface generation
3. SQL CREATE TABLE from natural language
4. YAML/TOML config from spec
5. Zod/Pydantic validation schema
6. API response envelope with error cases
7. Deeply nested JSON (3+ levels)
8. JSON with array constraints + enums

### Wave 7c — SQL (🔴 Critical)
**New prompts:** 8 difficulty + style variants
**Models:** qwen3:8b + qwen2.5-coder + claude-sonnet-4-6
**Runs:** 8 × 3 × 5 = **120 new runs**

Prompt variants:
1. Simple SELECT + WHERE (baseline)
2. Aggregation with GROUP BY + HAVING
3. 2-table JOIN
4. 3-table JOIN with subquery
5. Window functions (RANK, LAG)
6. CTE with recursive query
7. Data modification (INSERT/UPDATE with conditions)
8. Index-aware query optimisation

### Wave 7d — Instruction-Following (🟠 High)
**New prompts:** 7 constraint types beyond current 3 variants
**Models:** qwen2.5-coder + claude-sonnet-4-6 + ministral-3:8b
**Runs:** 7 × 3 × 5 = **105 new runs** + 50 human eval samples
**Special:** Includes human eval protocol (see Phase 4)

Prompt variants:
1. Length constraint only (exact word count)
2. Format constraint only (bullet points, no prose)
3. Tone constraint (formal/casual)
4. Combined: topic + tone + forbidden word list
5. Persona constraint (maintain consistently)
6. Structural constraint (AABB rhyme, 4 stanzas)
7. Multi-modal constraint (combine 3 independent requirements)

### Wave 7e — MMLU (🟠 High)
**New prompts:** 9 subject-area batches (20 questions each)
**Models:** ministral-3:8b + granite4:tiny-h + claude-sonnet-4-6
**Runs:** 9 × 3 × 3 = **81 new runs**
**Expected result:** Ceiling performance confirms — this is mainly about proving generalisation

Subject batches:
1. High school biology
2. High school chemistry
3. College physics
4. World history
5. Economics
6. Computer science
7. Philosophy
8. Psychology
9. Medical terminology

### Wave 7f — Data Generation (🟡 Medium)
**New prompts:** 8 data wrangling task types
**Models:** ministral-3:8b + qwen3:8b + claude-sonnet-4-6
**Runs:** 8 × 3 × 5 = **120 new runs**

Prompt variants:
1. CSV → JSON conversion
2. Nested JSON flattening
3. Data deduplication logic
4. Schema migration (v1 → v2)
5. ETL pipeline spec
6. Markdown table → JSON array
7. Log file parsing to structured output
8. API response normalisation

### Wave 7 Summary

| Sub-wave | Task | New runs | Models | Est. time | Priority |
|---|---|---|---|---|---|
| 7a | Math | 90 | 2 | ~3.5h | 🔴 |
| 7b | Structured output | 120 | 3 | ~4h | 🔴 |
| 7c | SQL | 120 | 3 | ~4h | 🔴 |
| 7d | Instruction-following | 105 | 3 | ~3h | 🟠 |
| 7e | MMLU | 81 | 3 | ~2h | 🟠 |
| 7f | Data generation | 120 | 3 | ~4h | 🟡 |
| **Total** | | **636** | | **~21h runtime** | |

**Running order:** 7a + 7b + 7c first (🔴 critical) → then 7d + 7e + 7f

**Acceptance criteria per sub-wave:**
- ≥10 unique prompts per task type in DB
- n≥5 per model-prompt cell
- Routing recommendation unchanged OR updated with documented justification
- Paper routing table updated to reflect final wave findings

---

## Phase 4: Wave 8 — Human Evaluation (Instruction-Following)
**Target: 2 weeks (scheduling dependent) | Who: Nissan + external rater**
**Goal: Validate IF routing decision with human judgement — removes "directional pending human eval" caveat**

This is the only phase that requires human time beyond Nissan's review.

**Protocol:**
- **Sample:** Stratified 50 runs from the IF dataset (covering local-routed, cloud-only, hybrid; simple/medium/hard variants)
- **Blind rating:** No model identity shown to raters
- **Raters:** 2 independent (minimum) — Nissan + 1 external
- **Rubric:** Same 4 dimensions as LLM judge (correctness, completeness, quality, constraint adherence)
- **Analysis:** Cohen's Kappa for inter-rater reliability; Pearson r vs Sonnet judge scores
- **Threshold:** κ ≥ 0.60 = acceptable; κ ≥ 0.75 = strong

**Why this matters for routing:**
- IF is currently the only task where we can't use programmatic scoring
- Sonnet-judges-Sonnet self-preference is highest on open-ended tasks
- If human raters confirm the local/cloud gap direction → Tier 3 routing is validated
- If gap is smaller by human eval → routing recommendation may need updating

**Paper output:** Section 8.6 human eval subsection. Removes the biggest "pending" caveat in the paper.

---

## Phase 5: Paper Revision + Submission
**Target: After Phases 0-3 complete (Phase 4 parallel) | Who: Sara (writing) + Nissan (review)**

### New sections / updates required:
1. **Section 3.3** — Evaluation protocol rewrite with honest prompt counts + diversity table
2. **Section 3.4** — New: Programmatic scoring validation (Phase 2 output)
3. **Section 5.3** — Wave 4 batch pinning + cumulative vs cohort distinction
4. **Section 7** — Routing table updated with Wave 7 findings (all 9 task types, ≥10 prompts)
5. **Section 8.5** — Wave 7 summary: what changed, what was confirmed
6. **Section 8.6** — Cross-judge validation (Phase 1 output) + human eval (Phase 4, if complete)
7. **Section 8.7** — Limitations: honest about remaining gaps (W5-E n=5, any task types still weak)
8. **Appendix A** — Prompt diversity table (full breakdown by task type)
9. **Appendix B** — Cross-judge correlation table
10. **README** — Wave 4 vs cumulative distinction fixed

### Routing spec update (OpenClaw impact):
After Wave 7 + Phase 2 analysis, update `docs/KIT-ROUTING-SPEC.md` with:
- Confidence level per task type (now backed by ≥10 prompts = "high confidence" vs 1-2 prompts = "low confidence")
- Cross-judge validated vs LLM-judge-only distinction
- Remove any remaining "pending validation" caveats once evidence is in

### Submission target:
- arXiv preprint (after Phase 0-3 complete, Phase 4 in progress)
- Venue: ML Systems workshop track (lower bar than archival venue, appropriate for practitioner-focused work)
- ICML 2026 / NeurIPS 2026 workshops — check CFP dates

---

## Execution Order

```
Week 1 (this week):
  TODAY:
    → Phase 0: Sara writes paper fixes (F1–F8) directly to paper-full-draft.md
    → Phase 0: Kit updates README.md (F3)
    → Phase 1: Kit runs cross_judge.py (stratified 50, GPT-4o judge)
    → Phase 2: Kit writes analysis script + pulls programmatic correlation table
  
  Day 2-3:
    → Wave 7a task files scaffolded + first runs (Kit)
    → Wave 7b task files scaffolded + first runs (Kit)
    → Wave 7c task files scaffolded + first runs (Kit)
    (7a/7b/7c can run in parallel — independent task directories)
    
Week 1-2:
  Day 3-5: Wave 7d + 7e + 7f (Kit, after 7a/7b/7c complete)
  Day 5-7: Paper integration of Phase 1-2 results (Sara)

Week 2:
  Routing spec update (Loki + Kit)
  Phase 4 human eval prep + scheduling (Nissan)
  Paper revision draft (Sara)
  
Week 3:
  Phase 4 human eval execution
  Final paper revision incorporating all findings
  arXiv submission
```

---

## Decision Gates

Before proceeding to each phase, verify:

| Gate | Check | If fails |
|---|---|---|
| Phase 0 → 1 | Paper internally consistent (one task-type count, Wave 4 batch pinned) | Fix before continuing |
| Phase 1 → 2 | cross_judge.py runs clean on ≥50 stratified samples | Debug kit-side before paper integration |
| Phase 2 → 3 | Programmatic correlation table shows r≥0.75 for SQL/code/algo | Flag lower-correlation tasks as "LLM judge only" in paper |
| Wave 7a-c done → 7d-f | Routing for math/structured/SQL unchanged OR update justified | Update KIT-ROUTING-SPEC before next sub-wave |
| Phase 3 → 5 | All task types have ≥10 unique prompts in DB | No sub-wave is skipped without documented justification |
| Phase 4 timing | Wave 8 can run in parallel with Phase 5 draft | Don't block paper on human eval — note as "concurrent" |

---

## Success Criteria

### For OpenClaw routing:
- [ ] All 9 task types have ≥10 diverse prompts backing their routing decision
- [ ] Cross-judge validation shows r≥0.85 overall
- [ ] Routing spec updated with confidence levels per task type
- [ ] KIT-ROUTING-SPEC.md reflects Wave 7 findings

### For arXiv paper:
- [ ] All 6 reviewer concerns addressed with evidence
- [ ] Consistent task type count (9) throughout
- [ ] Wave 4 batch explicitly pinned
- [ ] Prompt diversity table in Appendix A
- [ ] Cross-judge correlation table in Appendix B or Section 8.6
- [ ] Programmatic scoring validation section exists
- [ ] Statistical methodology uses ΔSOE + TOST framing
- [ ] Limitations are honest and specific
- [ ] Human eval for IF either complete or scheduled with clear plan

### Reviewer response target:
- Issue 1 (task count): ✅ resolved editorially
- Issue 2 (README contradiction): ✅ resolved editorially
- Issue 3 (math contradiction): ✅ resolved by Wave 7a
- Issue 4 (prompt diversity): ✅ resolved by Wave 7
- Issue 5 (judge bias): ✅ resolved by Phase 1 + Phase 2
- Issue 6 (stats methodology): ✅ resolved editorially (TOST rewrite)

**Target verdict after revision: "Accept with minor revisions"**

---

## Notes

- **Wave 7 task files not yet scaffolded** — this is the first Kit task
- **cross_judge.py is ready** — no build needed, just execution
- **test_score data is an underutilised asset** — the programmatic scoring already exists for 400+ runs; paper just needs to acknowledge it
- **The thesis is sound** — the reviewer said so. This is polish + gap-filling, not a rethink.

_Last updated: 2026-04-03 — Loki_
