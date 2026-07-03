# Retrospective Task Mix Analysis — Vibe-Coded Projects
_ReddiRalph Lab — Internal analysis, 2026-04-01_
_Not included in paper — for internal knowledge and future routing decisions_

---

## Purpose

We have several completed hackathon builds and launched products that were built using
AI-assisted ("vibe coded") workflows. This analysis retrospectively maps each project's
LLM workload onto the ReddiRalph task taxonomy, then applies our confirmed routing
model to estimate what cost savings would have looked like had we been routing
task-aware from the start.

**Caveat:** Actual token counts and model selections were not instrumented at the time.
All numbers are estimates based on project scope, known stack, and assumptions about
call frequency. Assumptions are stated explicitly throughout.

---

## Projects Analysed

| Project | Type | Status | Primary LLM use |
|---|---|---|---|
| SandSync / SandmanTales | Hackathon → product | Archived | Story generation (Papa Bois) |
| OgmaScore (MagicBlock Blitz) | Hackathon submission | Submitted ✅ | Agent scoring, code generation |
| Reddi Agent Protocol (Solana) | Hackathon submission | Submitted ✅ | Agent protocol, code gen |
| Pitch Clinic Pro | Live product | Deployed | Pitch analysis, voice |
| Barry Starr (Coffee Name) | Live product | Deployed | Creative name generation |
| JournalQuest Campfire | In-progress | Needs config | Reflection guidance, TTS |
| OCaaS (OpenClaw-as-a-Service) | In-progress | Build phase | Build planning only (no runtime LLM) |

---

## Task Type Mapping

### Task taxonomy (from ReddiRalph paper)

| Task type | Description | Local viable? |
|---|---|---|
| structured_output | Strict JSON schema compliance | ✅ Yes (deepseek-r1:8b, 9.38) |
| mmlu / knowledge | Factual recall, classification | ✅ Yes (any local, 9.7+) |
| data_generation | JSON transform, data wrangling | ✅ Yes (ministral-3:8b, 8.18) |
| sql | SQL generation and repair | ✅ Yes (qwen3:8b, 7.51) |
| algorithm | Algorithmic problem solving | ⚡ Optional (gap 0.64 pts) |
| debugging | Bug detection + repair | ☁️ Recommended cloud (gap 1.11) |
| code_generation (simple) | Simple functions, ≤2 files | ⚡ Optional (gap 3.32) |
| code_generation (complex) | Multi-file, multi-function | ☁️ Cloud required (gap 4.16) |
| instruction_following | Multi-constraint text generation | ☁️ Cloud required (gap 2.98) |

---

## Per-Project Analysis

---

### 1. SandSync / SandmanTales (Papa Bois Story Generation)

**What the LLM did:**
- Generated Caribbean folklore stories (Papa Bois character) on user request
- Genre-aware, audio-ready, chapter-structured output
- ~49 stories generated in production run

**Task type breakdown:**
| Task type | % of calls | Rationale |
|---|---|---|
| instruction_following | 60% | Multi-constraint: genre + character voice + Caribbean culture + chapter format + word count |
| data_generation | 25% | JSON-structured story objects with metadata (title, audio_url, image_url, genre tags) |
| structured_output | 15% | Schema enforcement for Supabase inserts |

**Model used:** Claude Haiku (implied from architecture — cost-sensitive, high volume)
**Actual cost:** Unknown — not instrumented

**ReddiRalph routing recommendation:**
- instruction_following (60%) → Cloud required. No change. Haiku was actually a reasonable choice here since these are creative tasks with lower precision requirements than multi-constraint text; quality trade-off was accepted. Sonnet would score 8.93, Haiku likely ~7.5.
- data_generation (25%) → Local viable. ministral-3:8b could have handled JSON structuring at 8.18 avg.
- structured_output (15%) → Local viable. deepseek-r1:8b at 9.38.

**Estimated savings opportunity:** ~40% of calls could have run locally.
At Haiku pricing (~$0.25/M input, $1.25/M output) vs local ($0) — savings modest in absolute terms but directionally confirms routing value.

**Assumption:** Average story ~800 tokens output, ~200 tokens input. 49 stories × 1,000 tokens avg.
Estimated Haiku cost: ~$0.07 total for the production batch. Low absolute cost, but if scaled to 10,000 stories: ~$14 savings opportunity from local routing.

---

### 2. OgmaScore — MagicBlock Blitz (Verified Agent Oracles)

**What the LLM did:**
- Venice AI (zero-retention): scored agent outputs for TEE attestation
- Code generation: Anchor Rust program, TypeScript client, Python scorer
- Story generation: Anansi storyteller (same Papa Bois pipeline via celo-anansi.fly.dev)
- Submission writeup, README generation

**Task type breakdown:**
| Task type | % of calls (dev) | Rationale |
|---|---|---|
| code_generation (complex) | 45% | Anchor Rust, multi-file TS client, Python service — definitely complex |
| structured_output | 20% | TEE attestation JSON, scoring schema |
| debugging | 20% | Anchor build errors, TypeScript integration issues |
| instruction_following | 10% | README, submission writeup (multi-constraint: technical + concise + demo-focused) |
| algorithm | 5% | Score aggregation logic |

**Model used:** Claude Sonnet (primary dev), Venice AI (inference for scoring)
**Actual cost:** Unknown

**ReddiRalph routing recommendation:**
- code_generation (complex) (45%) → Cloud required. Confirmed correct — using Sonnet.
- structured_output (20%) → Local viable. Could have routed to deepseek-r1:8b.
- debugging (20%) → Cloud recommended. Confirmed correct — Sonnet at 8.87.
- instruction_following (10%) → Cloud required. Confirmed correct.
- algorithm (5%) → Optional. qwen2.5-coder at 8.63 viable.

**Estimated savings opportunity:** ~25% of dev calls (structured_output + some algorithm) could have run locally. On a 48-hour hackathon sprint, this is meaningful — estimated 200-400 Sonnet calls total.

At $0.003/call avg Sonnet cost: 25% × 300 calls = 75 calls × $0.003 = **~$0.23 saved**. Modest.
But at scale (production inference, 10k scoring calls/day): structured_output routing local = ~$1.50/day savings.

---

### 3. Reddi Agent Protocol (Solana Agent Economy)

**What the LLM did:**
- Code generation: Next.js frontend (14 pages), Anchor Solana program, TypeScript SDK
- Agent protocol specification writing (PROTOCOL-SPEC.md)
- README, submission writeup
- Tour page: structured 14-step slideshow logic

**Task type breakdown:**
| Task type | % of calls (dev) | Rationale |
|---|---|---|
| code_generation (complex) | 55% | Multi-page Next.js app, Anchor program, SDK — high complexity |
| instruction_following | 20% | Protocol spec, README, submission writeup — multi-constraint docs |
| debugging | 15% | Playwright test fixes, Anchor integration errors |
| structured_output | 10% | API response schemas, JSON config |

**Model used:** Claude Sonnet (primary)
**ReddiRalph routing recommendation:**
- code_generation (complex) (55%) → Cloud required. Correct.
- instruction_following (20%) → Cloud required. Correct.
- debugging (15%) → Cloud recommended. Correct.
- structured_output (10%) → Local viable. Missed opportunity.

**Estimated savings opportunity:** ~10% of calls. Low — this was predominantly cloud-required work.
Roughly 400-600 dev calls over the sprint: 10% × 500 × $0.003 = **~$1.50 saved**.
This project was correctly cloud-heavy given the task mix.

---

### 4. Pitch Clinic Pro (Live product — deployed)

**What the LLM did (runtime inference):**
- Analyse pitch decks: structured critique with scores, feedback, recommendations
- Voice tier: ElevenLabs TTS (separate)
- Deep research tier (stub — not live): would have been research + synthesis

**Task type breakdown (runtime):**
| Task type | % of calls | Rationale |
|---|---|---|
| structured_output | 45% | Pitch scores as JSON (design_score, market_score, etc.) |
| instruction_following | 35% | Critique narrative — multi-constraint: constructive + specific + structured format |
| data_generation | 20% | Recommendations list generation, summary paragraphs |

**Model used:** Claude (exact tier unknown — likely Haiku for cost, Sonnet for quality tier)

**ReddiRalph routing recommendation:**
- structured_output (45%) → **Local viable.** deepseek-r1:8b at 9.38. This is the biggest savings opportunity of any project analysed.
- instruction_following (35%) → Cloud required. No change.
- data_generation (20%) → **Local viable.** ministral-3:8b at 8.18.

**Estimated savings opportunity: ~65% of runtime calls could run locally.**
If Pitch Clinic Pro processed 1,000 pitches/month at Sonnet pricing:
- 1,000 calls × $0.005 avg = $5.00/month cloud
- With routing: 650 calls local ($0) + 350 calls Sonnet ($1.75) = **$3.25/month savings (65%)**

At 10,000 pitches/month: **$32.50/month savings**. Material for a solo product.

---

### 5. Barry Starr — Coffee Name App (Live product)

**What the LLM did (runtime inference):**
- Generate creative coffee-shop-appropriate misspellings of user names
- Evaluate name quality (LLM judge)
- Image generation (fal.ai FLUX — separate)
- Voice (ElevenLabs — separate)

**Task type breakdown (runtime):**
| Task type | % of calls | Rationale |
|---|---|---|
| instruction_following | 70% | Multi-constraint: funny + plausible misspelling + fits coffee shop culture + not offensive |
| structured_output | 30% | JSON response: {misspelling, confidence, reasoning} |

**Model used:** Claude Haiku (confirmed — `claude-haiku-4-5`)
**Actual cost:** ~$0 at current volume (small)

**ReddiRalph routing recommendation:**
- instruction_following (70%) → Cloud required. Correct (though Haiku here is a deliberate quality compromise for cost — accepted trade-off).
- structured_output (30%) → **Local viable.** deepseek-r1:8b could handle the JSON wrapping.

**Note:** At Haiku pricing the absolute costs are already very low. Local routing for the structured output wrapper would save pennies at current scale. The more important insight: if volume grew (e.g., viral moment), local structured_output routing would prevent cost spikes.

---

### 6. JournalQuest Campfire (In progress)

**What the LLM will do (from spec):**
- Guide structured reflection sessions via voice
- Analyse journal entries for themes, progress, sentiment
- Generate follow-up questions
- Multi-turn dialogue

**Task type breakdown (projected runtime):**
| Task type | % of calls | Rationale |
|---|---|---|
| instruction_following | 50% | Multi-turn guidance — must track context, maintain format, follow reflection framework |
| data_generation | 30% | Structured summaries, theme extraction, sentiment JSON |
| mmlu / knowledge | 20% | General knowledge questions in reflection context |

**Model used (planned):** OpenRouter (Claude 3.5 Sonnet/Haiku)

**ReddiRalph routing recommendation:**
- instruction_following (50%) → Cloud required. Haiku acceptable for lower-stakes guidance.
- data_generation (30%) → **Local viable.** ministral-3:8b. Run theme extraction locally.
- mmlu (20%) → **Local viable.** Any local model. Near-perfect scores.

**Estimated savings opportunity:** ~50% of calls could run locally.
At moderate scale (500 sessions/month, 10 calls/session = 5,000 calls):
5,000 × 50% × $0.002 = **$5.00/month savings** at Haiku rates, ~$20/month at Sonnet rates.

---

## Aggregate Analysis

### Task mix across all projects (weighted average)

| Task type | Avg % of calls | Local viable? | Currently being routed correctly? |
|---|---|---|---|
| instruction_following | 38% | ❌ Cloud required | ✅ Yes (cloud used) |
| code_generation (complex) | 25% | ❌ Cloud required | ✅ Yes |
| structured_output | 22% | ✅ Local viable | ❌ Usually cloud |
| data_generation | 15% | ✅ Local viable | ❌ Usually cloud |
| debugging | 12% | ⚡ Cloud recommended | ✅ Yes (cloud used) |
| algorithm | 5% | ⚡ Optional | ✅ Acceptable |
| mmlu/knowledge | 8% | ✅ Local viable | ❌ Often cloud |
| sql | 2% | ✅ Local viable | N/A (not present in these projects) |

**Key finding: ~35–40% of LLM calls across all analysed projects were for task types
that ReddiRalph confirms as local-viable (structured_output, data_generation, mmlu),
yet were being served by cloud APIs.**

---

## Cost Projection — "What if we'd been routing from day one?"

### Assumptions (stated)
- Average Sonnet pricing: $0.003–$0.005 per call (blended input+output)
- Average Haiku pricing: $0.0005–$0.001 per call
- Local inference: $0 marginal cost (hardware already running)
- "Local-viable" calls: structured_output + data_generation + mmlu = ~35% of total
- Projects used Sonnet for most dev work; Haiku for some runtime products

### Savings estimate across analysed projects (combined dev + runtime calls)

| Scenario | Total calls (estimated) | Local-routable | Savings at Sonnet rates |
|---|---|---|---|
| Hackathon builds (dev only) | ~2,000 | ~400 (20%) | ~$1.20 |
| Live products (runtime, 1 month) | ~5,000 | ~1,750 (35%) | ~$5.25 |
| Live products (runtime, 12 months) | ~60,000 | ~21,000 (35%) | ~$63 |

**At current scale: absolute savings are small ($5–65/year).** These are early-stage products.

### Where savings compound

The real argument is **unit economics at scale**:

| Product | Monthly calls at scale | Local-routable | Monthly savings (Sonnet) |
|---|---|---|---|
| Pitch Clinic Pro (10k pitches) | 10,000 | 6,500 | $32.50 |
| Barry Starr (100k name requests) | 100,000 | 30,000 | $150 |
| JournalQuest (10k sessions) | 100,000 | 50,000 | $100–$200 |
| SandmanTales (10k stories/month) | 10,000 | 4,000 | $12–$20 |

**Combined at scale: $300–$400/month in savings from task-aware routing.**
This is meaningful margin improvement for bootstrapped products — the equivalent of a
junior developer's monthly API budget.

---

## Were ReddiRalph's Task Types Present in Our Builds?

**Short answer: Yes — all major task types appeared. The mix was heavily weighted toward cloud-required tasks (instruction_following + complex code generation), which explains why our intuition to default to cloud was broadly correct — but left 35% of calls over-provisioned.**

| ReddiRalph task type | Present in our builds? | Notes |
|---|---|---|
| structured_output | ✅ Yes | Pitch scores, story JSON, API responses |
| mmlu / knowledge | ✅ Yes | JournalQuest knowledge questions |
| data_generation | ✅ Yes | Story metadata, theme extraction, summaries |
| sql | ⚠️ Marginal | Not a prominent feature in any shipped product |
| algorithm | ✅ Yes | Score aggregation, game logic (Retro Rocket Rumble) |
| debugging | ✅ Yes | Major part of every hackathon sprint |
| code_generation (simple) | ✅ Yes | Utility functions, API routes |
| code_generation (complex) | ✅ Yes | Dominant in hackathon builds |
| instruction_following | ✅ Yes | Story generation, pitch critique, reflection guidance |

**Missing from current portfolio:** SQL-heavy applications. None of our shipped products
use SQL generation as a user-facing feature — so qwen3:8b's 1.94pt specialist advantage
has not been exercised in production. Worth noting for future product decisions.

---

## Conclusions

1. **Our cloud-default intuition was 65% correct.** The majority of LLM work in our products
   (instruction_following + complex code) genuinely requires cloud quality. The intuition saved us
   from shipping bad products.

2. **The 35% we over-provisioned was primarily structured_output and data_generation** —
   tasks where local deepseek-r1:8b and ministral-3:8b match or approach Sonnet quality.

3. **Absolute savings at current scale are small ($5–65/year).** The case for local routing
   today is not cost — it's building the habit and infrastructure for when scale arrives.

4. **At 10x scale, savings become meaningful ($300–$400/month).** For bootstrapped
   SaaS products, this is the difference between profitable and break-even at low ARR.

5. **Debugging was always cloud-served — correctly.** Every hackathon sprint leaned on
   Sonnet for debugging. W5-A confirms this was the right call.

6. **SQL is absent from our portfolio.** We've built the strongest specialist (qwen3:8b at +1.94pts)
   for a task type none of our products currently use. Opportunity for future product direction.

---

_Analysis by Loki — 2026-04-01_
_Assumptions marked throughout. Not paper-worthy on its own — internal use._
_Useful for: pricing models, future product routing decisions, investor conversations on unit economics._
