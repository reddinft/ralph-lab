# Wave 5 Plan — Hybrid Refinement + Gap Closure
_Ralph Lab — drafted 2026-03-31_

---

## Objective

Wave 4 told us which strategy wins (hybrid-routed) but exposed gaps in the hybrid routing table.
Wave 5 refines the hybrid config and closes the remaining open questions from Wave 4.

---

## What Wave 4 Revealed About Hybrid

### Where hybrid currently routes to Sonnet (confirmed correct):
| Task type | Current hybrid route | Wave 4 evidence | Keep? |
|---|---|---|---|
| `instruction_following` | Sonnet | local 5.71–6.01 vs Sonnet 8.93 — 3.22 pt gap | ✅ YES |
| `math_algorithmic` | Sonnet | n=1 locally — unconfirmed | ✅ YES (until math wave) |
| `algorithm` | Sonnet | local 8.60 vs Sonnet 9.27 — 0.67 pt gap | 🤔 QUESTION |

### Where hybrid routes to Fireworks (performance issue):
| Task type | Current hybrid route | Wave 4 evidence | Action |
|---|---|---|---|
| `debugging` | Fireworks Mistral-Small-24B | 6.36 vs Sonnet 8.87 — 2.51 pt gap | ❌ Change → Sonnet |
| `structured_json` | Fireworks DeepSeek-R1 | 9.35 vs Sonnet 9.41 — 0.06 pt gap | ✅ Keep |
| `data_generation` | Fireworks Mistral-Small-24B | Not cleanly tested in Wave 4 | 🔄 Re-test |

### Where hybrid routes to local (performing well):
| Task type | Wave 4 evidence | Keep? |
|---|---|---|
| `sql_complex` | local-routed 7.26 vs cloud 8.16 — 0.90 pt gap | ✅ acceptable |
| `code_generation` | local-routed 6.XX vs cloud 9.32 (see note) | 🤔 re-evaluate |

---

## Wave 5 Experiments

### Experiment W5-A: Debugging escalation test
**Hypothesis:** Routing debugging → Sonnet in hybrid closes the 2.51 pt gap vs cloud-only.
**Design:** Run hybrid-routed with debugging → Sonnet override. n=10. Compare to:
- Wave 4 cloud-only debugging (8.87, n=10) — target
- Wave 4 hybrid-routed debugging (6.36, n=10) — baseline to beat
**Expected outcome:** 8.5–9.0 (matches cloud-only level)
**Success:** gap < 0.5 pts → confirm Sonnet escalation for debugging

### Experiment W5-B: Algorithm — local vs Sonnet threshold
**Hypothesis:** 0.67 pt gap on algorithm may not justify Sonnet escalation. Test local-routed
at n=30 to tighten confidence interval before deciding whether to keep algorithm → Sonnet in hybrid.
**Current:** local-routed 8.60 (n=10), cloud 9.27 (n=10) — gap 0.67
**Design:** Add 20 more local-routed algorithm runs. If CI overlaps with cloud, route local.
**Success:** CI(local_algorithm, n=30) overlaps CI(cloud, n=10) → switch to local

### Experiment W5-C: Math/MMLU fill
**Goal:** Get math_algorithmic and mmlu to n=10 per model before deciding routing.
**Design:** Run all local models × 10 on math-solver and hf-mmlu.
**Expected:** Sonnet wins math. Confirm or refute.
**Output:** Routing decision for math_algorithmic — currently defaulting to Sonnet.

### Experiment W5-D: Data generation re-test (Fireworks)
**Goal:** Clean test of data_generation with Fireworks Mistral-Small-24B vs Sonnet.
Wave 4 didn't produce clean data for this cell.
**Design:** 10 runs each: hybrid-routed data_generation, cloud-only data_generation.
**Expected:** Fireworks Mistral is comparable to local ministral-3:8b (both were ~8.18 locally).
**Success:** gap < 0.5 pts → keep Fireworks for data_generation

### Experiment W5-E: Code task depth
**Hypothesis:** Fizzbuzz undersells local model capability on complex code tasks.
**Design:** Create a new task `code-complex` — multi-file, with external dependencies,
requires generating both implementation and tests, ~200 line solution.
Run all 4 strategies × n=10.
**Expected:** Cloud-only still wins but gap narrows on complex real-world tasks.
**Success:** Document the quality-complexity relationship; update code_generation routing decision.

---

## Revised Hybrid Routing Table (proposed for Wave 5 testing)

| Task type | Current hybrid | Proposed Wave 5 | Rationale |
|---|---|---|---|
| `code_generation` | local (qwen2.5-coder) | local (qwen2.5-coder) | Keep, re-evaluate after W5-E |
| `bug_repair` | local (qwen3:8b) | local (qwen3:8b) | Not tested in Wave 4, keep prior |
| `sql_complex` | local (qwen3:8b) | local (qwen3:8b) | 0.90 pt gap acceptable |
| `structured_json` | Fireworks (deepseek-R1) | Fireworks (deepseek-R1) | 0.06 pt gap — viable |
| `debugging` | Fireworks (Mistral-24B) | **Sonnet** | 2.51 pt gap unacceptable |
| `data_generation` | Fireworks (Mistral-24B) | Fireworks (pending W5-D) | Re-test first |
| `algorithm` | Sonnet | **local (qwen2.5-coder)** pending W5-B | Gap 0.67 — may not justify cloud |
| `instruction_following` | Sonnet | Sonnet | Confirmed — 3.22 pt gap |
| `math_algorithmic` | Sonnet | Sonnet (pending W5-C) | Unconfirmed locally |
| `schema_generation` | local (qwen2.5-coder) | local (qwen2.5-coder) | Not Wave 4 scope |

---

## Success Criteria for Wave 5

- [ ] W5-A: hybrid debugging with Sonnet tested — gap to cloud < 0.5 pts
- [ ] W5-B: algorithm local decision made — n=30 confidence interval
- [ ] W5-C: math/mmlu routing confirmed — n=10 per model
- [ ] W5-D: data_generation Fireworks quality confirmed
- [ ] W5-E: code-complex task created and tested
- [ ] Revised hybrid routing table finalised and committed to KIT-ROUTING-SPEC.md
- [ ] Cost model updated: does amended hybrid actually save money vs cloud-only?

---

## Expected Wave 5 Run Count

| Experiment | Runs |
|---|---|
| W5-A: debugging escalation | 10 |
| W5-B: algorithm n=30 fill | 20 (top-up) |
| W5-C: math + mmlu | 5 models × 10 × 2 tasks = 100 |
| W5-D: data_generation | 20 (hybrid + cloud, n=10 each) |
| W5-E: code-complex | 4 strategies × 10 = 40 |
| **Total** | **~190 runs** |

---

_Preconditions: local-routed code re-run complete (2026-03-31), scoreboard refreshed._
