# Ralph Lab — Cumulative Findings
_Append-only. Ordered by wave. Do not edit prior entries._

---

## Wave 1 (2026-03-26) — First Runs, Model Survey

**Key findings:**
- `qwen3:8b` beats `qwen2.5-coder` on bug repair (+1.1 pts at fix-only tasks)
- `qwen2.5-coder` leads bug detection (9.05 vs qwen3:8b 7.60)
- `granite4:tiny-h`: 100% completion, acceptable floor quality; excluded from schema tasks
- `qwen3:4b`: 0.20 avg — retired immediately
- `deepseek-r1:8b`: selective. Strong structured output (9.38), collapses on debugging (0.83)

---

## Wave 2 (2026-03-27) — Hypothesis Engine, Falsifiable Experiments

**System change:** Moved from open benchmarking to falsifiable hypothesis-driven experiments.

**Confirmed:**
- H1: `qwen3:8b` > `qwen2.5-coder` on `bug-finding-hard` (9.08 vs 8.80)
- H6: `ministral-3:8b` stable-mediocre on fizzbuzz (not exceptional, not bad)

**Refuted:**
- H2: `granite4` failed `json-schema-py` catastrophically (2.83 avg) — not a structured output model
- H5: `deepseek-r1:8b` is NOT a general winner — selective only

**Key insight:** Task difficulty matters. Easy tasks compress model gaps. Harder variants needed before routing decisions.

---

## Wave 3 (2026-03-28) — Scale Up, Routing Confirmation

**685 total runs. SQL, structured output, debugging, instruction-following, data generation confirmed.**

**Key findings:**
- `qwen3:8b` confirmed for SQL at n=29 (7.51 avg, 1.94 pts clear) — high confidence
- `deepseek-r1:8b` wins structured output at 9.38 avg — `qwen2.5-coder` assumption overturned
- `ministral-3:8b` confirmed for debugging at 7.76 avg (n=16)
- `ministral-3:8b` leads data generation at 8.18 avg
- `instruction-following`: qwen3:1.7b lead reversed at n=14; `qwen2.5-coder` now leads (5.95)
- deepseek-r1 catastrophically fails debugging (0.83) — added to exclusion list

**Routing changes applied:**
- structured_json: qwen2.5-coder → **deepseek-r1:8b**
- debugging primary: implicit → **ministral-3:8b**
- instruction_following: qwen3:1.7b → **qwen2.5-coder**
- data_generation: new confirmed route → **ministral-3:8b**

---

## Wave 4 (2026-03-29 runs, 2026-03-31 analysis) — Strategy Experiment

**426 runs. 4 strategies × 6 task types × 10 runs each. (Bug fix applied 2026-03-31 — see below.)**

### Bug found and fixed (2026-03-31)
The Wave 4 batch importer imported `json-transform` and `math-solver` runs under the wrong
task/strategy labels, contaminating the `code` task type scores. Local-routed fizzbuzz runs
were misidentified as json-transform content. After cleanup:
- 182 contaminating rows deleted
- 10 excess local-single debugging runs trimmed
- local-routed code_generation re-run (10 clean runs added 2026-03-31)
- All score calculations in this section use **post-cleanup data only**

### Post-cleanup scoreboard (clean, n≥9 per cell)

| Strategy | Runs | Quality | Speed (ms) | Cost/run |
|---|---|---|---|---|
| cloud-only | 60 | **8.99** | 14,783 | $0.0217 |
| hybrid-routed | 60 | 7.96 | 33,970 | $0.0233 |
| local-routed | 59+ | 7.46 | 141,321 | $0.0190 |
| local-single | 60 | 7.10 | 91,350 | $0.0101 |

_Note: local-routed code task still completing as of 2026-03-31. Scoreboard will update._

### Key findings

**F-W4-1: Sonnet dominates quality and speed**
cloud-only scores 8.99 avg — highest quality AND fastest (14,783ms avg).
Mac Mini throughput limits local models: Sonnet is 4.5× faster than local-single.
Local strategies are not a latency play. They are a cost play — and only when they deliver quality.

**F-W4-2: Hybrid-routed is 89% of Sonnet quality — but cost savings are small**
hybrid-routed: 7.96 quality (89% of 8.99), $0.0233/run vs cloud $0.0217/run (8% MORE expensive).
Reason: hybrid routes instruction-following and algorithm to Sonnet — expensive tasks.
The savings on local tasks are offset by Sonnet escalations. Net: negligible cost difference.

**F-W4-3: Structured output — local IS competitive with Sonnet**
local-routed structured-output: 9.11 vs cloud 9.41 — only 0.30 pts gap.
deepseek-r1:8b on Fireworks/Together is a genuine Sonnet-level choice for strict JSON tasks.

**F-W4-4: Instruction-following — local cannot compete**
local-routed: 5.71 | local-single: 6.01 | cloud-only: 8.93 — 3.22 pt gap.
hybrid correctly escalates IF → Sonnet (scores 8.94, matching cloud exactly).
This is the biggest argument FOR hybrid: on IF tasks, local is genuinely bad.

**F-W4-5: Debugging — Fireworks Ministral underperforms**
hybrid-routed debugging: 6.36 vs cloud 8.87 — 2.51 pt gap.
Fireworks Mistral-Small-24B is NOT a drop-in replacement for the local ministral-3:8b rubric.
The local model scores similarly (local-routed: 6.42) — suggesting the task itself or the
Together.ai model variant is the issue, not the routing decision.
**Implication:** Escalate debugging to Sonnet in production hybrid. The cost savings from
Fireworks here don't justify a 2.5 pt quality drop.

**F-W4-6: Code generation — fizzbuzz scores look reasonable post-cleanup**
cloud-only: 9.32 | hybrid-routed: 6.41 | local-single: 6.0
Sonnet is significantly better at fizzbuzz (tests, CLI, edge cases). Local models produce
working but incomplete solutions (~missing test files on first iteration).

**F-W4-7: Algorithm — hybrid ties Sonnet**
hybrid-routed: 9.29, cloud-only: 9.27. Effectively tied.
Hybrid routes algorithm → Sonnet in HYBRID_ROUTING, which explains the result.
The interesting comparison is local-routed (8.60) vs cloud (9.27) — 0.67 pt gap.
Local qwen2.5-coder is competitive but not equivalent on algorithm tasks.

### Hypothesis verdicts (clean data)

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H-W4-1: local-routed matches Sonnet on SQL + structured | PARTIAL | structured: 9.11 vs 9.41 ✅ | SQL: 7.26 vs 8.16 ❌ |
| H-W4-2: Sonnet dominates instruction-following + math | CONFIRMED | IF gap 3.22 pts |
| H-W4-3: hybrid 80%+ quality at 20-25% cost savings | QUALITY ✅ cost ❌ | 89% quality, +8% cost (more expensive!) |
| H-W4-4: local-single significantly worse than local-routed | REFUTED | 7.10 vs 7.46, 0.36 pts only |
| H-W4-5: local strategies faster than Sonnet | REFUTED | Sonnet 4.5× faster |

### Routing changes from Wave 4

- **No model routing changes** — Wave 4 was strategy evaluation, not model selection
- **Strategy recommendation added:** hybrid-routed (with debugging → Sonnet amendment)
- **Instruction-following:** keep routing to Sonnet in hybrid (confirmed correct)
- **Debugging in hybrid:** change Fireworks → Sonnet (2.51 pt gap not acceptable)
- **Structured output:** Fireworks/Together deepseek-r1 is viable (0.30 pt gap acceptable)

---

## Open Questions (entering Wave 5)

1. **Math/MMLU routing** — still at n=1 each. Need dedicated wave before confirming math routes.
2. **Code task deeper analysis** — fizzbuzz as proxy for code_generation may understate local model capability on complex code. Consider multi-file, dependency-rich task.
3. **Real cost tracking** — simulated Sonnet rates used throughout. Wave 5 should capture actual API costs for hybrid strategy.
4. **Hybrid cost model** — hybrid-routed costs MORE than cloud-only at current task mix because Sonnet escalations dominate. Need to shift more task types to proven local routes to make hybrid economically compelling.
5. **granite4 algorithm** — n=1 at 8.2 from Wave 3 sidecar. Still unvalidated.

---

## Wave 5 — W5-A (2026-03-31) — Debugging Escalation Test

**10 runs. hybrid-w5a strategy: debugging → Sonnet instead of Fireworks Mistral-Small-24B.**

| Strategy | Quality | Speed (ms) | Cost/run |
|---|---|---|---|
| hybrid-w5a (debug→Sonnet) | **8.79** | 15,017 | $0.0208 |
| hybrid-routed (debug→Fireworks) | 6.36 | 16,141 | $0.0142 |
| cloud-only baseline | 8.87 | 15,365 | $0.0214 |

**H-W5-A: CONFIRMED ✅**

Routing debugging → Sonnet closes the quality gap from 2.51pts to **0.08pts** vs cloud-only.
Fireworks saves $0.007/run but costs 2.43pts quality. Not a viable tradeoff.

**Routing change applied:** `HYBRID_ROUTING["debugging"] = SONNET` (permanent in run_strategy.py)

Next: W5-B — algorithm confidence interval (does 0.67pt gap justify Sonnet escalation?)

---

## Wave 5 — W5-B (2026-03-31) — Algorithm Local Confidence Interval

**20 additional local-routed algorithm runs (qwen2.5-coder). Total n=30 local vs n=10 cloud.**

| Strategy | Mean | 95% CI | n |
|---|---|---|---|
| local-routed (qwen2.5-coder) | 8.63 | [8.52, 8.74] | 30 |
| cloud-only (Sonnet) | 9.27 | [9.16, 9.38] | 10 |

**H-W5-B: REFUTED ❌ — gap holds at 0.64pts, CIs do not overlap.**

Local variance is tight (8.2–9.2) — this is a stable, real gap, not noise.
Keep `algorithm → Sonnet` in hybrid routing.

---

## Wave 5 — W5-C (2026-03-31) — Math/MMLU Fill (n=10 per model)

**71 runs: 5 models × math-solver (n=10) + hf-mmlu (n=10).**

### Math-solver results

| Model | Avg | n | Notes |
|---|---|---|---|
| ministral-3:8b | **7.94** | 10 | Best but high variance |
| qwen2.5-coder | 7.40 | 10 | High variance (3.5–9.0) |
| deepseek-r1:8b | 7.10 | 10 | High variance (2.0–9.0) |
| qwen3:8b | 6.49 | 10 | One 0.0 outlier |
| granite4:tiny-h | 5.63 | 10 | Weakest |

Local math variance is too high to trust for routing. **Keep math_algorithmic → Sonnet** pending direct comparison.

### MMLU (hf-mmlu) results

| Model | Avg | n |
|---|---|---|
| ministral-3:8b | **10.00** | 10 |
| granite4:tiny-h | 9.95 | 10 |
| deepseek-r1:8b | 9.87 | 10 |
| qwen3:8b | 9.80 | 10 |
| qwen2.5-coder | 9.00 | 10 |

All local models are near-perfect on MMLU. **Sonnet escalation dropped.**

**Routing change applied:** `HYBRID_ROUTING["mmlu"] = QC` (qwen2.5-coder, default local)

Next: W5-D (data_generation Fireworks re-test) or Sonnet math comparison.

---

## Wave 5 — W5-D (2026-03-31) — Data Generation: Fireworks/Together vs Sonnet

**10 runs each: hybrid-routed (Together Mistral-Small-24B) vs cloud-only (Sonnet) on json-transform.**

| Strategy | Quality | Speed (ms) | Cost/run |
|---|---|---|---|
| hybrid (Together Mistral-Small-24B) | 6.84 | 13,441 | $0.0165 |
| cloud-only (Sonnet) | **8.75** | 29,901 | $0.0484 |
| local ministral-3:8b (Wave 3 reference) | ~8.18 | ~40,000 | ~$0.012 |

**Gap vs Sonnet: 1.91pts. Gap vs local ministral-3: ~1.3pts.**

Together Mistral-Small-24B is worse than BOTH Sonnet AND the local specialist on this task.
The cloud offload buys nothing — it's cheaper but meaningfully worse.

**Routing change applied:** `HYBRID_ROUTING["data_generation"] = M3` (ministral-3:8b local)

Wave 5 complete. All 4 planned experiments + W5-B done.

---

## Wave 5 — W5-E (2026-03-31) — Code-Complex Task: Does Complexity Amplify the Gap?

**Task:** `code-complex` — CSV pipeline with validation, aggregation, CLI, type annotations, 12+ tests.
5 runs each: cloud-only (Sonnet) vs local-single (qwen2.5-coder).

### Results

| Model | Quality | Speed | Cost/run | n |
|---|---|---|---|---|
| claude-sonnet-4-6 | **9.00** | 87s | $0.1555 | 5 |
| qwen2.5-coder:latest | 4.84 | 100s | $0.0337 | 5 |

### vs fizzbuzz (simple code_generation baseline)

| Model | fizzbuzz | code-complex | Gap increase |
|---|---|---|---|
| claude-sonnet-4-6 | 9.32 | 9.00 | −0.32 (minimal drop) |
| qwen2.5-coder | 6.00 | 4.84 | −1.16 (significant drop) |
| **Gap** | **3.32pts** | **4.16pts** | **+0.84pt wider** |

**H-W5-E: CONFIRMED ✅ — complexity amplifies the gap.**

Sonnet barely drops (−0.32pts) on the harder task. qwen2.5-coder drops significantly (−1.16pts).
Gap grows from 3.32pts (fizzbuzz) to 4.16pts (code-complex) — a 25% widening.

**Implication for routing:** The fizzbuzz baseline *understates* the cloud/local gap for real code tasks.
For production code_generation routing, the gap is likely 4+ pts, not 3. This strengthens the case
for Sonnet on complex code tasks and validates the hybrid strategy's Sonnet escalation for code
when task complexity is high.

**Note:** W5-E is n=5 only — treat as directional, not statistically definitive. Consider n=10 in Wave 6.

### Paper note
This finding adds a new dimension to the paper: **task complexity as a routing modifier**.
Not just task type, but task difficulty within a type changes the routing decision.
Candidate for Section 7 (routing decision framework) or a dedicated subsection in Section 5.
