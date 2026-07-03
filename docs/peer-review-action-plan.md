# Peer Review Response — Action Plan
_ReddiRalph Lab — 2026-04-01 (updated with full review)_
_Review received: Reviewer 1 (complete)_

---

## Reviewer Verdict
> "Major revision / weak reject for an archival ML venue, but encouraging."

---

## Issue Triage — All 4 Concerns

---

### Issue 1 — Task type count inconsistency: CONFIRMED ❌ (presentation)

Abstract says 6, Table 1 has 10, prose says 9, Section 8.5 says 9.

**Root cause (confirmed):**
- Table 1 = 10 rows (code_generation and code_complex both listed)
- Prose = 9 (code_complex treated as variant, not separate type)
- Abstract "six" = Wave 4 strategy scope only (unexplained)

**Fix:** No new experiments needed. Pure editorial.
- Merge code_generation + code_complex in Table 1 → 9 rows, add note "complexity modifier applies within this type"
- Abstract: "six task types in the strategy comparison; nine in the per-task analysis"
- Align all prose to "nine" consistently

**Effort:** 30 min

---

### Issue 2 — Wave 4 numbers contradict repo README: CONFIRMED ❌ (fixable)

Paper: cloud 8.99, hybrid 7.96, local-routed 7.55, local-single 6.95
README: cloud 8.99, local-routed 8.18, hybrid 7.80, local-single 6.95

**Root cause (confirmed from DB):** README query includes W5-B algorithm additions (20 extra local-routed runs scoring 8.63 avg), which inflated local-routed from 7.55 → 8.17 post-hoc. Paper numbers are correct for Wave 4. README was auto-updated with the cumulative query.

**Fix:**
- Pin Wave 4 scorecard explicitly to the original batch (before 2026-03-31 06:00 UTC)
- Update repo README to show "Wave 4 scorecard" separately from "cumulative strategy averages"
- Add sentence in Section 5.3 clarifying the exact Wave 4 batch definition

**Effort:** 20 min

---

### Issue 3 — Math routing direct contradiction: CONFIRMED ❌ (internal)

Section 6.3 says: "Math remains cloud-escalated pending further evaluation"
Section 7 + Table 5: math → ministral-3:8b local, Tier 2 optional escalation

**Two separate problems revealed by DB:**

**Problem A — The contradiction.** Section 6.3 and Section 7 say opposite things. One of them must change.

**Problem B — The math data itself is deeply problematic.** The DB reveals:
- W5-C math results (n=1 per model, strategy=None): all models score exactly 9.8 — this looks like a single run on a single easy prompt, not n=10
- local-routed math (n=5-6 per model): ministral leads at 7.78, but high variance
- The "ministral-3:8b at 7.94, high variance" claim in Section 6.3 doesn't match the DB (7.78 at n=5)
- **No Sonnet math baseline exists in the DB at all**

This means the routing decision for math has no valid comparison point. We can't claim either Tier 2 or "cloud-escalated" with confidence.

**Fix options:**
- Option A (conservative): Remove math from Table 5 entirely, note it as "insufficient data — pending Wave 6" in Section 6.3 and Section 7. Clean and honest.
- Option B (run the experiment): Wave 6, 10 Sonnet math runs + 10 local math runs (diverse prompts). ~1 hour. Gives a real answer.

**Recommendation: Option B.** Math is in Table 5 — leaving a gap there looks worse than running the experiment.

**Effort:** 1 hour (new experiment)

---

### Issue 4 — Evaluation protocol underdescribed: CONFIRMED ❌ (validity concern)

**Reviewer flags:** Are 10 runs 10 distinct prompts or 10 reruns of the same prompt? Matters enormously for generalisability.

**DB reveals the honest answer:**

| Task type | Unique task names | Total strategy runs |
|---|---|---|
| algorithm | 32 (HumanEval variants) | 157 |
| debugging | 4 variants | 119 |
| instruction-following | 3 variants | 102 |
| sql | 2 variants | 218 |
| structured-output | 2 variants | 121 |
| code (incl. fizzbuzz) | 10 names | 189 |
| math | 2 names | 31 |
| mmlu | 1 name | 50 |
| data_generation | 2 names | 80 |

**The honest characterisation:**
- Algorithm: strong — 32 distinct HumanEval problems, genuine diversity
- Debugging: weak — 4 variants, but includes difficulty levels (detect-only, fix-only, hard)
- Instruction-following: weak — 3 variants (simple, medium, standard)
- SQL: moderate — 2 variants (standard + hard)
- Structured output: moderate — 2 variants (schema generation + repair)
- Math: very weak — 2 prompts total
- MMLU: 1 prompt (!) — essentially single-prompt evaluation

**This is a genuine validity concern.** For MMLU and math especially, we're measuring prompt-specific performance, not task-type generalisation.

**Fix required:**
- Rewrite Section 3.3 to be explicit: state unique prompt counts per task type
- Add per-task prompt diversity table to the paper (or appendix)
- Acknowledge MMLU and math limitations honestly — single or dual prompt is not sufficient
- Either: expand prompt sets for weak cells, OR caveat those task types explicitly

**Effort:** Write-up only (30 min) OR new prompt sets + runs (~2 hours per weak task type)

---

### Issue 5 — Sonnet-as-judge + Sonnet-as-baseline self-preference bias: CONFIRMED ❌ (validity)

**Reviewer is right.** This is the strongest methodological concern. Self-preference bias in LLM judges is documented. Using Sonnet to judge outputs including Sonnet's own outputs is a real threat.

**What we can do:**

**Option A (minimum viable):** Add cross-judge validation on a stratified subset.
- Take 50 runs (covering all task types + both local and cloud strategies)
- Re-score with GPT-4o or a different judge
- Report Pearson correlation and mean score delta
- If correlation > 0.85 and mean delta < 0.5, bias concern is substantially mitigated

**Option B (stronger):** For objectively scoreable tasks, add programmatic scoring alongside LLM judge:
- code_generation / algorithm: run generated code against test suite (pass rate)
- sql: execution accuracy against known schema
- structured_output: exact schema validation (jsonschema library)
- instruction_following: programmatic constraint checking (word count, format, keyword presence)

This is what the reviewer is asking for. It's more work but it would substantially strengthen the paper — potentially upgrades from "weak reject" to "accept with minor revisions."

**Recommendation:** Do both. Option B for code/sql/structured (mechanical, high value). Option A for remaining tasks (quick, covers the bias concern).

**Effort:** Option A: 2-3 hours. Option B: 1 day. Combined: 1-2 days.

---

### Issue 6 — Statistical methodology (equivalence testing): CONFIRMED ❌ (methods)

**Reviewer says:** "Non-overlapping CIs is not the right framework for equivalence testing. Use TOST or pre-specified equivalence bounds."

The reviewer is technically correct. Our W5-B claim ("CIs do not overlap therefore gap is real") is directionally right but uses the wrong statistical test. Non-overlapping CIs for difference ≠ TOST equivalence testing.

**Fix:**
- Replace CI non-overlap language in Section 3.3 and W5-B with a pre-specified ΔSOE (smallest effect of interest)
- Define ΔSOE = 0.5 points on the 0-10 scale (a principled threshold: half a rubric point)
- Re-express W5-B result: "the lower bound of the local-routed CI (8.52) lies below the upper bound of the cloud-only CI (9.38), and the gap (0.64) exceeds our ΔSOE of 0.5 — we therefore conclude the gap is practically significant"
- Similarly for equivalence claims (structured output 0.03pt gap): "gap falls within ΔSOE bounds"

This is a method rewrite, not new experiments.

**Effort:** 45 min

---

## Full Action Plan — Prioritised

### Track 1: No new experiments — fix now (1-2 days writing)

| # | Fix | Section | Effort |
|---|---|---|---|
| F1 | Reconcile task type count to 9 everywhere | Table 1, Abstract, all prose | 30 min |
| F2 | Fix Abstract "six" → explain Wave 4 scope | Abstract | 15 min |
| F3 | Pin Wave 4 scorecard to explicit batch in Section 5 | Section 5.3 | 20 min |
| F4 | Update repo README — Wave 4 vs cumulative | README | 15 min |
| F5 | Rewrite Section 3.3 with explicit per-task prompt counts | Section 3.3 | 30 min |
| F6 | Add prompt diversity table (Appendix or inline) | Appendix | 45 min |
| F7 | Rewrite CI/equivalence language using ΔSOE + TOST framing | Section 3.3, W5-B | 45 min |
| F8 | Expand Limitations: judge bias, prompt diversity gaps, math n=1 issue | Section 8.4 | 20 min |
| F9 | Fix math contradiction: resolve Section 6.3 vs Section 7/Table 5 | Section 6.3, 7, Table 5 | 20 min |

**Total Track 1: ~4 hours**

### Track 2: New experiments needed

| # | Experiment | What it fixes | Runs needed | Est. time |
|---|---|---|---|---|
| E1 | Wave 6 — Math: 10 Sonnet + 10 local (diverse prompts) | Math routing evidence | 20 runs | 1 hour |
| E2 | Cross-judge validation: 50 runs re-scored by GPT-4o | Judge bias concern (Issue 5, Option A) | 50 rescores | 2 hours |
| E3 | Programmatic scoring: code pass rate, SQL execution, schema validation | Objective scoring alongside LLM judge | Existing runs | 1 day |
| E4 | MMLU expansion: 10 diverse questions vs current 1 prompt | Prompt diversity (MMLU is 1 prompt!) | 50 runs | 1 hour |

**Recommendation on prioritisation:**
- E1 (math): Do it. Cheap, fixes a confirmed policy contradiction.
- E4 (MMLU diversity): Do it. 1 prompt is indefensible.
- E2 (cross-judge): Do it. Single highest-impact fix for the validity concern.
- E3 (programmatic scoring): Stretch goal — strongest fix but most work. Prioritise if targeting a top-tier venue.

---

## Revised Timeline

| Day | Work |
|---|---|
| Today | E1 (math Wave 6) + E4 (MMLU diversity) — run while doing Track 1 edits |
| Today | F1–F4 editorial fixes (task count, README, Wave 4 pin) |
| Tomorrow AM | F5–F9 (protocol description, stats rewrite, math contradiction) |
| Tomorrow PM | E2 (GPT-4o cross-judge on 50 runs) |
| Day 3 | Revise paper with all findings, republish, send back to reviewer |

---

## What Does NOT Need Changing

- Core Wave 4 findings: all numbers are correct for the defined scope
- Per-task specialist recommendations: all verified against DB
- W5-A through W5-D results: solid
- The routing framework itself: valid, well-supported by the data we have
- The hypothesis-driven structure: reviewer called this a strength explicitly

The paper's thesis is sound. The issues are methodological presentation and a few genuine gaps (math, MMLU single-prompt, judge bias). All are fixable.

---

_Full review received and triaged: 2026-04-01_
_Next action: Confirm experiment plan with Nissan, then begin Track 1 + E1/E4 in parallel_
