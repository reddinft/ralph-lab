# Ralph Lab — Hypothesis-Driven Experiment Framework
_Created: 2026-03-27_
_Updated: 2026-03-27 evening after first full hypothesis batch_

## Purpose
Convert sprint findings into falsifiable hypotheses, design targeted tasks to test them, run batches, update the routing table and FINDINGS.md based on results. Repeat.

---

## How It Works

```text
Sprint findings → Hypotheses → Task design → Batch run → Confirm/Refute → Route update
```

Each hypothesis gets:
- **H-ID:** unique slug
- **Statement:** falsifiable claim
- **Motivation:** what sprint finding prompted it
- **Test design:** what new task or variant to build
- **Prediction:** expected outcome if hypothesis is TRUE
- **Status:** PENDING / CONFIRMED / REFUTED / PARTIAL / REDESIGN NEEDED

---

## Round 1 Hypotheses (Sprint 2026-03-27)

### H1: qwen3:8b outperforms qwen2.5-coder on reasoning-heavy tasks
**Motivation:** qwen3:8b won bug-finding and instruction-following in the initial batch.
**Test:** `bug-finding-hard`
**Result:** `qwen3:8b` = **9.08**, `qwen2.5-coder:latest` = **8.80**
**Status:** **CONFIRMED**
**Interpretation:** qwen3:8b has a real edge on harder debugging/reasoning tasks. However, qwen2.5-coder improved sharply on the harder bug task versus the easier original bug-finding task, so the gap is narrower than first-pass results implied.

### H2: granite4:tiny-h's json-schema failure is format-specific, not capability-specific
**Motivation:** granite4 got 0.0 on `json-schema` despite being solid on some code tasks.
**Test:** `json-schema-py`
**Result:** `granite4:tiny-h` improved from **0.0** to **2.83** average
**Status:** **REFUTED**
**Interpretation:** format matters a little, but not enough. The model has a broader schema/data-structure weakness, not just JSON syntax trouble.

### H3: instruction-following failures are constraint-count sensitive
**Motivation:** weaker models collapsed on full instruction-following; hypothesis was that too many constraints were the cause.
**Test:** `instruction-following-simple`
**Result:**
- `ministral-3:8b` = **4.24**
- `qwen3:1.7b` = **2.50**
- `qwen3:8b` = **2.31**
**Status:** **REFUTED / REDESIGN NEEDED**
**Interpretation:** the simplified task is itself flawed as a discriminator. If the best full-task performer collapses on the “simple” version, we are not isolating the intended variable cleanly.

### H4: json-transform's high variance is caused by ambiguous output format
**Motivation:** qwen2.5-coder showed extreme variance on `json-transform`.
**Test:** `json-transform-explicit`
**Status:** **PENDING**
**Interpretation:** still worth running. Round 1 focused on higher-signal anomalies first.

### H5: deepseek-r1:8b is underrepresented and may be the strongest reasoning model
**Motivation:** strong overall average from a small sample size.
**Test:** expanded coverage across debugging, algorithmic-hard, SQL, instruction-following
**Result:**
- `sql-generation` = **9.48**
- `bug-finding` = **0.83** avg over 3
- `algorithmic-hard` = **3.71** avg over 3
- `instruction-following` = **1.57** avg over 3
**Status:** **PARTIAL / MOSTLY REFUTED**
**Interpretation:** deepseek-r1 is not a general winner. It is selective: strong on some structured reasoning / benchmark-like tasks, poor on debugging and instruction adherence.

### H6: ministral-3:8b fizzbuzz determinism is a temperature/sampling artefact
**Motivation:** three identical-ish mediocre runs suggested deterministic behaviour.
**Test:** 3 more `fizzbuzz` runs
**Result:** 6 total runs, avg **5.67**, latest **5.5**, still tightly clustered
**Status:** **CONFIRMED**
**Interpretation:** ministral-3 is effectively stable-but-mediocre on this task, not high variance.

---

## Round 1 Task Variants Built

Created during the first hypothesis wave:
- `tasks/bug-finding-hard/`
- `tasks/json-schema-py/`
- `tasks/instruction-following-simple/`

---

## Round 1 Durable Conclusions

### Routing implications
- **Default code task:** `qwen2.5-coder:latest`
- **Harder debugging / bug-finding:** prefer `qwen3:8b`
- **Structured schema generation/validation:** exclude `granite4:tiny-h`
- **Do not over-generalise deepseek-r1:8b** from benchmark-style wins
- **Do not trust `instruction-following-simple`** until redesigned

### Meta-lessons
1. **Task design quality is first-class.** A bad probe can create false theory.
2. **Difficulty scaling matters.** Easy bug-finding overstated ministral-3 and understated qwen2.5-coder.
3. **Format and capability interact.** Sometimes changing format helps, but only enough to reveal the deeper limitation.
4. **Ralph should be a hypothesis engine, not just a scoreboard.**

---

## Round 2 Hypotheses (next wave)

### H7: instruction-following failure is driven by file-format anchoring, not constraint count
**Why:** `instruction-following-simple` likely failed because models fell back to the default `hello.py` pattern or mishandled the required file structure, not because the semantic instructions were hard.
**Test design:**
- `instruction-following-medium`
- 3 tasks instead of 2 or 6
- keep `responses.py` format
- include one explicit worked example using the exact dict shape
**Prediction:** qwen3:8b rebounds to >7, while weaker models improve only modestly.

### H8: bug-finding actually decomposes into two skills — detection vs repair
**Why:** some models may spot the bug but fail at producing a correct fix; others may brute-force the fix with weak explanation.
**Test design:**
- `bug-finding-detect-only`
- `bug-finding-fix-only`
- `bug-finding-explain-only`
**Prediction:** qwen3:8b leads on detect/explain; qwen2.5-coder leads or catches up on fix-only.

### H9: granite4's schema weakness is generation-specific, not validation-specific
**Why:** it may be bad at generating compliant structured objects but still capable of spotting violations.
**Test design:**
- `schema-repair` — given invalid objects, repair them to conform
- `schema-judge` — classify valid/invalid and explain why
**Prediction:** granite4 improves significantly on repair/judge relative to raw generation.

### H10: sql-generation is too easy because it under-tests joins, grouping, and ambiguity
**Why:** every decent model clusters ~9.2–9.7.
**Test design:**
- `sql-generation-hard`
- multi-table joins
- aggregate + filter interactions
- one ambiguous natural-language query requiring schema reading
**Prediction:** the top cluster will spread meaningfully; this becomes a real discriminator.

### H11: qwen2.5-coder's json-transform variance is prompt-edge instability, not core weakness
**Why:** same model swings from near-0 to near-9 on the same task family.
**Test design:**
- `json-transform-explicit`
- exact output schema
- one worked example
- one hidden edge case
**Prediction:** variance shrinks below 2.0 range while mean rises.

### H12: deepseek-r1 is a benchmark-style reasoning specialist, not an agent-task specialist
**Why:** it does well on some structured reasoning tasks but fails hard on debugging and instruction-following.
**Test design:**
- compare `hf-gsm8k` / `hf-mmlu` style tasks against agent-style tasks with identical answer-space complexity
- hold format constant where possible
**Prediction:** deepseek-r1 stays strong on benchmark-style tasks and weak on tool/file-format agent tasks.

---

## Recommended Next Batch Queue

| Priority | Task | Purpose | Estimated runs |
|---|---|---|---|
| 1 | `instruction-following-medium` | rescue H3 with a valid probe | 4 models × 3 = 12 |
| 2 | `bug-finding-detect-only` + `fix-only` | split H8 | 3 models × 2 tasks × 3 = 18 |
| 3 | `schema-repair` | test H9 | 4 models × 3 = 12 |
| 4 | `sql-generation-hard` | test H10 | 5 models × 3 = 15 |
| 5 | `json-transform-explicit` | finish H4/H11 | qwen2.5-coder × 5 = 5 |

**Total suggested next wave:** ~62 runs

---

## Operational Rule Going Forward

After every Ralph sprint:
1. Update `FINDINGS.md`
2. Update `projects/ralph-lab/STATUS.md`
3. Add/retire hypotheses in this file
4. Promote only after repeated evidence across at least two task variants where applicable
