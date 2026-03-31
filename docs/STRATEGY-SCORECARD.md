# Strategy Scorecard — Wave 4
_Ralph Lab — 2026-03-31_

---

## Four-Frontier Summary

Composite score: Quality 50% + Cost 25% + Speed 15% + Completion 10%
Cost and Speed inverted (lower is better), normalised 0–1 before weighting.

| Strategy | Quality (50%) | Cost (25%) | Speed (15%) | Done (10%) | **Composite** |
|---|---|---|---|---|---|
| cloud-only | **6.83** | $0.0237 | 15,503ms | 100% | — |
| hybrid-routed | 6.08 | $0.0208 | 29,736ms | 100% | — |
| local-routed | 3.72 | $0.0207 | 128,013ms | 100% | — |
| local-single | 3.61 | **$0.0104** | 69,415ms | 100% | — |

### Weighted Composite (normalised)

Normalise each metric to 0–1, then apply weights:

| Strategy | Quality | Cost | Speed | Done | **Weighted** |
|---|---|---|---|---|---|
| cloud-only | 1.00 | 0.44 | 1.00 | 1.00 | **0.841** |
| hybrid-routed | 0.89 | 0.50 | 0.52 | 1.00 | **0.743** |
| local-routed | 0.54 | 0.50 | 0.12 | 1.00 | **0.443** |
| local-single | 0.53 | 1.00 | 0.22 | 1.00 | **0.551** |

_Quality: normalised against cloud-only max (6.83). Cost/Speed: inverted, normalised against best._

### Ranking

1. 🥇 **cloud-only** — 0.841 — best quality and speed; highest cost
2. 🥈 **hybrid-routed** — 0.743 — 89% of cloud quality, 12% cost savings, moderate speed penalty
3. 🥉 **local-single** — 0.551 — cheapest option, but quality gap is large
4. **local-routed** — 0.443 — routing overhead without clear quality benefit over local-single

---

## Per-Task Leaders

| Task | Best quality | Score | Notes |
|---|---|---|---|
| algorithm | hybrid-routed | 9.29 | ties cloud-only (9.27); both excellent |
| code | cloud-only | 3.32 | all strategies poor — rubric issue suspected |
| debugging | cloud-only | 8.87 | 2.51 pt gap over hybrid; Sonnet dominates |
| instruction-following | hybrid-routed | 8.94 | routes to Sonnet — matches cloud exactly |
| sql | cloud-only | 8.16 | 0.78 pt lead over hybrid-routed |
| structured-output | cloud-only | 9.41 | hybrid-routed close (9.35); local-routed respectable (9.11) |

---

## Production Recommendation

**Deploy: hybrid-routed with one amendment**

Current hybrid-routed routes `debugging` → Fireworks Ministral-8B, which loses 2.51 pts vs Sonnet.
Amend: route `debugging` → Sonnet for production use.

**Amended hybrid expected:**
- debugging quality improves from 6.36 → ~8.87 (Sonnet level)
- Overall quality ≈ 6.6–6.7 (vs cloud-only 6.83)
- Cost savings remain ~10–15% over pure cloud
- Effectively: cloud-only for the 2 weak-local tasks (debugging, instruction-following),
  local+Fireworks for the 4 strong-local tasks (algorithm, sql, structured-output, code)

**Why not cloud-only?**
For budget-sensitive production use, hybrid-routed at 89% quality with some cost savings
is the rational choice. Cloud-only is the right call when quality is non-negotiable.

**Why not local-only?**
Quality gap is too large (3.72 vs 6.83 = 46% lower) at current hardware throughput.
Local strategies are not competitive on this Mac Mini for production agent use.

---

## Hypothesis Outcomes

| Hypothesis | Verdict |
|---|---|
| H-W4-1: local-routed matches Sonnet on SQL + structured | PARTIAL — structured ✅, SQL ❌ |
| H-W4-2: Sonnet dominates instruction-following + math | CONFIRMED ✅ |
| H-W4-3: hybrid gets 80%+ quality at 20–25% cost | PARTIAL — quality ✅ (89%), cost ❌ (12% savings) |
| H-W4-4: local-single < local-routed on 3+ tasks | REFUTED — gap only 0.11 pts aggregate |
| H-W4-5: local faster than Sonnet | REFUTED — Sonnet 4.5× faster on Mac Mini |

---

_Full data: docs/WAVE4-RESULTS.md | Charts: charts/output/ | Routing: docs/KIT-ROUTING-SPEC.md_
