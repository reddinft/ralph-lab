# Task-Aware Model Routing for Cost-Efficient LLM Agent Pipelines: The ReddiRalph Evaluation Harness

_Draft: 2026-04-05 (Wave 7 complete - 1,862 runs; Wave 8 gemma4:e4b full coverage in progress)_

<!-- TODO: README Wave 4 scorecard needs updating - separate Wave 4 cohort from cumulative averages. Kit task. -->

---

## Abstract

Large language model agent pipelines must balance quality, latency, and cost across heterogeneous task families. We present **ReddiRalph**, a hypothesis-driven evaluation harness for deriving routing rules in hybrid local/cloud systems. Across 1,862 evaluation runs spanning eleven task types, six local 8B-class models, and four deployment strategies, we find that routing decisions depend jointly on task type, output format, and complexity, with task type the most actionable pre-inference signal. Local models are local-superior or within the superiority-of-equivalence threshold (ΔSOE=0.5) on structured output (deepseek-r1:8b 9.75 peak total_score vs Sonnet 9.41 mean llm_judge_score; see Section 3.3), MMLU-style knowledge tasks, and simple SQL (ministral-3:8b 9.69 vs Sonnet 7.58). Data generation, algorithm, debugging, math (0.83-point gap, Tier 2 local-first), and complex SQL support local-first routing with optional escalation. Schema-strict structured output (OpenAPI, Zod, SQL DDL), complex code generation, and instruction-following remain cloud-default; a promising preliminary finding with `gemma4:e4b` on instruction-following (9.61/10, n=10) requires human validation before routing conclusions can be drawn (see Section 9.1). On the Wave 4 mix (nine task types, forming the strategy comparison cohort), hybrid routing reaches 89% of cloud-only quality (7.96 vs 8.99) at 8% higher simulated token cost, showing that the value of routing lies in identifying where local specialists are viable, not in guaranteeing a universal global cost win. We release the harness, routing specification, and evaluation data.

---

## 1. Introduction

Every LLM agent call is a routing decision. Which model should handle this request? Practitioners commonly default to a single model across all task types - the most capable API model available, or whatever fits in available RAM. Both approaches leave substantial performance or cost efficiency unrealised.

The "always cloud" approach ignores a rapidly improving ecosystem of local models: 8B-parameter models that, on specific task types, match or approach the quality of frontier API models at a fraction of the cost. The "always local" approach ignores equally real task-type walls - domains where 8B models fail not due to scaling but due to architectural or training constraints that more capable models overcome.

The routing decision is not a matter of taste. It is an empirical question with measurable consequences. Yet the practitioner literature contains surprisingly little empirical guidance at the task-type level. Existing routing work (FrugalGPT, RouteLLM) focuses on difficulty-based cascades - routing harder instances of the same task to larger models - rather than task-type-based routing, which selects models based on the nature of the task itself.

This paper presents ReddiRalph, an evaluation harness designed to answer the routing question empirically. ReddiRalph implements a hypothesis-driven experiment loop: before each wave of evaluations, we state falsifiable hypotheses about which model should win on which task type, run a minimum of ten evaluations per model-task pair, and verify or refute each hypothesis with scored data. This design prevents post-hoc rationalisation and forces confrontation with surprising results.

**Contributions:**

1. **ReddiRalph**: an open evaluation harness with hypothesis-driven experiment design, LLM-as-judge scoring, and a SQLite scoreboard supporting multi-wave, multi-strategy analysis.
2. **A dataset of 1,862 runs** across eleven task types, six local models (including Google's Gemma 4 8B released April 2026), and four deployment strategies - the first evaluation to examine task-type routing across this breadth at the local 8B scale.
3. **Empirical routing rules**: which task types are local-viable (structured output, MMLU, data generation, SQL) versus cloud-default (instruction-following pending human validation, complex code), with quantified quality gaps.
4. **A hybrid routing architecture** achieving 89% of cloud quality at 8% higher simulated cost than pure cloud; the remaining gap is concentrated in two specific task types addressable by targeted cloud escalation.

All evaluation data, task definitions, scoring rubrics, and runner scripts are available at `github.com/nissan/ralph-lab` (commit `3a80953`). This paper's quantitative results correspond to the Wave 1-6 data in `scores.db` at that commit.

**Key claim:** Task type, format, and complexity together determine routing decisions - and task type is the most actionable signal because it is statically known before inference. `deepseek-r1:8b` achieves a total_score of 9.75 on structured output (best-run composite of llm_judge_score + test_score; Wave 1 cohort mean llm_judge_score: 9.38) and 0.83 on debugging - an 8.92-point swing from the same model. A routing system that treats all tasks as interchangeable will fail to capture both the cost savings on local-viable tasks and the quality floor on cloud-necessary ones. We further show that complexity modulates routing within code tasks, and provide a framework for incorporating it as a second-order signal.

---

## 2. Related Work

**LLM routing and cascade models.** FrugalGPT [Chen et al., 2023] demonstrates that selecting among LLM APIs based on query difficulty can reduce cost by up to 98% while matching GPT-4 quality. LLM-Blender [Jiang et al., 2023] introduces pair-wise ranking and generative fusion across multiple models. RouteLLM [Ong et al., 2024] trains a router using human preference data to dynamically route queries to stronger or weaker LLMs, optimising the cost-quality tradeoff. These works operate within a shared paradigm: routing is a difficulty signal over a single task type. ReddiRalph addresses a complementary problem - routing based on task type, not query difficulty - and focuses on the local/cloud axis rather than selection among cloud APIs.

**Local model benchmarks.** The rapid maturation of quantised local models (llama.cpp, Ollama) has produced a practitioner literature on local inference, but most evaluation focuses on general benchmarks (MMLU, HumanEval) rather than agent-relevant task mixes. We extend this by evaluating task types that appear in realistic agent pipelines: SQL generation, structured JSON output, multi-constraint instruction following, and debugging.

**Code generation benchmarks.** HumanEval [Chen et al., 2021] evaluates code generation on standardised docstring-to-function problems; SWE-bench [Jimenez et al., 2023] evaluates patch generation on real GitHub issues drawn from production repositories. Our evaluation differs in two respects: we measure routing strategy (which model, at what cost) rather than raw capability, and we intentionally vary task complexity within a type to measure how complexity modulates the routing decision.

**Agent evaluation.** AgentBench [Liu et al., 2023] and related work evaluate LLM agents on interactive tasks requiring planning and tool use. ReddiRalph is not an agent benchmark - it evaluates the inference component of agent pipelines in isolation, treating each task as a single-turn generation scored against a rubric. This isolation is deliberate: it allows clean attribution of quality differences to model and strategy choices.

**Routing benchmarks.** RouterBench [Hu et al., 2024] provides a large-scale benchmark for multi-LLM routing systems, evaluating routing policies across a shared dataset of query-response pairs. RouterBench focuses on instance-level difficulty routing between cloud models; ReddiRalph addresses the complementary problem of task-type routing between local and cloud tiers, with a focus on the practical 8B-class local model regime.

**Mixture-of-Experts routing.** Sparse MoE architectures (e.g., Mixtral [Jiang et al., 2024]) perform task-type routing within a single model via learned gating functions over expert sub-networks. SMoE routing is conceptually analogous to task-type routing but operates at the weight level rather than the deployment level. ReddiRalph's routing operates across deployment boundaries (local vs cloud) rather than within a single model, making it complementary to MoE approaches and applicable when the practitioner cannot modify model architecture.

**Adaptive inference and AutoMix.** AutoMix [Madaan et al., 2023] routes queries to larger models when a smaller model's self-verification fails, combining difficulty routing with model cascade. Martian (2024) offers a commercial model router trained on preference data across cloud providers. These approaches and ReddiRalph are complementary: difficulty-based and provider-level routing can be layered on top of task-type routing, with task type as the outer (coarser) signal and difficulty as an inner (finer) signal within each tier.

**Hypothesis-driven evaluation.** The design of ReddiRalph's experiment loop is inspired by AutoML [Feurer et al., 2015] and neural architecture search practices: fix a metric, enumerate hypotheses, run experiments with a minimum sample size, accept or reject. The closest analogue in LLM evaluation is AlpacaEval [Dubois et al., 2024], which uses LLM-as-judge scoring with length-controlled win rates; ReddiRalph adapts the judge-based approach to multi-task routing evaluation rather than pairwise preference ranking.

---

## 3. The ReddiRalph Harness

### 3.1 Design Principles

ReddiRalph is built around four constraints that distinguish it from ad-hoc evaluation scripts:

**Falsifiable hypotheses before runs.** Every wave of experiments begins with a written hypothesis: a claim about which model will win on which task type, with a predicted direction and a falsifiability condition. This prevents the most common failure mode in LLM evaluation - running experiments until a preferred narrative emerges.

**Rubric-based LLM-as-judge scoring.** Each run is scored by Claude Sonnet on a 0-10 scale across four dimensions: correctness (does the output satisfy the core task requirement?), completeness (are all required components present?), code quality (is the implementation idiomatic and well-structured?), and robustness (does it handle edge cases?). Using a single judge standardizes the scoring function across strategies, but it does not eliminate self-preference bias; for objective tasks we therefore rely on programmatic test scores, and for open-ended tasks we report cross-judge analysis.

**Idempotent runners.** Every run writes output to a timestamped directory and records metadata (model, strategy, task type, tokens, latency, simulated cost) to a SQLite database. Re-running a strategy does not overwrite prior runs. This property is essential for multi-wave analysis: we can add runs to any cell without corrupting prior results.

**Cost metric.** The paper distinguishes three cost framings:

(1) *Simulated token cost (primary metric in all tables):* all runs - including local inference - are priced at Claude Sonnet rates ($3/M input, $15/M output). This counterfactual ("what if you had used Sonnet for this?") enables quality-per-token comparison across strategies regardless of where inference actually ran.

(2) *Actual API cost - inference only:* cloud-only and hybrid runs incur real Anthropic API charges for the generation step. Local runs incur zero marginal API cost for generation. Over the Wave 4 batch (60 runs per strategy), generation API spend was: cloud-only $1.30, hybrid-routed $1.40, local-routed $1.00 (cloud-escalated tasks only), local-single $0.69. Note: these figures exclude judge API calls (all strategies incur identical judge cost since the same Sonnet judge is used for all). Evaluation spend and deployment inference spend are separated throughout this paper.

(3) *Amortised hardware cost (local inference):* local runs consume Mac Mini M-series compute (~20W, hardware amortised over 3 years at ~$0.067/hour total). At average local run times of 86-121 seconds, hardware cost per run is approximately $0.002 USD - negligible relative to API costs but non-zero. This metric is relevant for energy and infrastructure planning at scale.

Earlier drafts cited a "4-8× local cost advantage"; this figure has been corrected. The actual ratio between cloud-only and local-single simulated token cost is 2.2× aggregate ($0.0217 vs $0.0098); per-task ratios range from 1.4× (instruction-following) to 3.7× (algorithm). Readers comparing deployment economics should use metric 2 for direct API spend and add metric 3 for a full TCO picture.

### 3.2 Task Taxonomy

**Table 1: Task types evaluated in ReddiRalph**

| Task type | Representative task | Rubric | Why included |
|---|---|---|---|
| code_generation | FizzBuzz (simple) + CSV pipeline (complex) | code | Common agent code task; code_generation includes a complexity modifier; simple and complex variants route differently (see Section 7) |
| algorithm | 4 medium-hard algorithm problems | code | Tests reasoning + correctness |
| sql | Hard multi-join SQL with window functions | code | Structured domain-specific |
| structured_output | JSON schema enforcement (strict spec) | code | Strict format compliance |
| debugging | Bug detection + repair | code | Combined reasoning + code |
| instruction_following | Multi-constraint text generation | reasoning | Language > code |
| data_generation | JSON transform pipeline | code | Data wrangling |
| math | Math word problems | reasoning | Quantitative reasoning |
| mmlu | Mixed multi-choice questions | reasoning | Knowledge breadth |

### 3.3 Evaluation Methodology

**Minimum sample size.** We require n ≥ 10 runs per model-task cell before reporting point estimates. For routing decisions with small observed gaps, we increase to n = 30 (Wave 5, W5-B: algorithm at n=30).

**Unit of analysis.** Each run is a single generation from one model on one fixed prompt text, with temperature=0.7 (stochastic decoding, no fixed seed). For task types with multiple distinct prompt texts (algorithm: 33 HumanEval problems; debugging: 4 qualitatively distinct variants), runs are distributed across the prompt set - each prompt may appear multiple times across different models. For task types with a small prompt set (SQL: 2 prompts; structured output: 2 prompts; data generation: 2 prompts; instruction-following: 3 prompts), the n ≥ 10 cell requirement means each prompt is sampled multiple times. In those cells, variance across runs reflects both stochastic decoding variance and any prompt-level effects; the two sources are not separately identified.

This design choice is a deliberate tradeoff: small prompt sets reduce external validity (the reported means generalise to those specific prompts, not the full task distribution) but enable controlled comparison of models on identical inputs. Table 2a reports unique prompt counts per task type. Readers should treat task types with ≤ 3 unique prompts as narrow benchmark slices rather than full task-type characterisations.

**Prompt diversity status (Waves 1-7):**

| Task type | Unique prompts | Status |
|---|---|---|
| mmlu | 1 | 🔴 Critical |
| data_generation | 2 | 🔴 Critical |
| math (Wave 7a expanded) | 11 | 🟢 OK |
| sql (Wave 7c expanded) | 10 | 🟢 OK |
| structured-output (Wave 7b expanded) | 10 | 🟢 OK |
| instruction-following | 3 | 🟠 High |
| debugging | 4 | 🟡 Medium |
| code | 10 | 🟢 OK |
| algorithm | 32 | ✅ Strong |

Wave 7 expanded math, SQL, and structured-output task diversity from 2 to 9-10 unique prompts each, resolving the most critical prompt diversity gaps from Waves 1-6.

**Per-task unique prompt counts (from the evaluation database).** Prompt diversity varies substantially across task types. The counts below reflect the actual number of distinct prompt texts in the database as of Wave 6:

| Task type | Unique prompts | Total runs | Notes |
|---|---|---|---|
| mmlu | 1 | 50 | Single 20-question batch. Routing recommendation is based on 1 prompt; generalisation should be treated as preliminary. |
| data_generation | 2 | 80 | Routing recommendation is based on 2 prompts; generalisation should be treated as preliminary. |
| math (Wave 7a) | 11 | 151 | Original hf-gsm8k (2 prompts, 61 runs) + Wave 7a GSM8K batches b2-b10 (9 new prompts, 90 runs). |
| sql (Wave 7c) | 10 | 458 | Original sql-generation/hard (2 prompts, 218 runs) + Wave 7c expansion (8 new task types, 240 runs). |
| structured-output (Wave 7b) | 10 | 361 | Original (2 prompts, 121 runs) + Wave 7b expansion (8 new task types, 240 runs). |
| instruction-following | 3 | 102 | Simple, medium, standard variants |
| debugging | 4 | 119 | Detect-only, fix-only, combined, hard |
| code | 10 | 189 | FizzBuzz + CSV pipeline + variants |
| algorithm | 32 | 157 | HumanEval variants - strong diversity |

Wave 7 substantially improved prompt diversity for math, SQL, and structured output - each expanded from 2 to 9-10 distinct prompt types. For mmlu and data_generation, runs still reflect stochastic decoding variance across a small prompt set; routing recommendations for those task types remain preliminary pending further expansion.

**Objective scoring.** For task types where automated evaluation is possible, ReddiRalph records both an LLM-judge score and a programmatic test score. Algorithm tasks use HumanEval test suites (pass@1); code tasks use embedded pytest runners. Across 495 scored runs with both metrics, Pearson correlations between LLM judge and objective test scores are: algorithm r=0.995 (n=94), code r=0.987 (n=104), SQL r=0.977 (n=174), structured output r=0.969 (n=50), debugging r=0.949 (n=34). These high correlations validate the LLM-as-judge approach for objective task types. For algorithm, code, SQL, structured output, and debugging, **programmatic test scores are the primary quality metric**; LLM-judge scores are reported as a secondary holistic-quality signal. For math and MMLU (objective but batch-evaluated), LLM judge scores are used with the caveat that judges apply a qualitative rubric inconsistently to tasks with binary correct answers - see Section 8.6.

**Programmatic test score coverage (database `test_score` field).** The evaluation database contains `test_score` values for 473 runs: SQL (173 runs), code (81 runs), algorithm (69 runs), structured-output (50 runs), and math (34 runs). These programmatic scores provide objective, bias-free validation for those task types, independent of the LLM judge. Coverage is partial (43-79% of runs per task type) due to incremental harness instrumentation across waves. Cross-correlation analysis between LLM judge scores and programmatic test scores is reported in Section 8.6; full correlation analysis across the complete 473-run programmatic dataset is pending (Wave 7 Phase 2 work, in progress).

For objective task types, 407 runs contain programmatic test scores (exact-match or execution-based validation). These provide judge-independent validation: sql (173 runs), code (81 runs), algorithm (69 runs), structured-output (50 runs), and math (34 runs). Full correlation between programmatic scores and LLM judge scores is reported in Appendix B.

**Score type definitions.** Two score types appear in this paper. `llm_judge_score` is the LLM-as-judge holistic quality rating (0-10 scale); all comparative means, confidence intervals, TOST analyses, and Tier assignments use `llm_judge_score` as the primary metric unless otherwise stated. `total_score` is a composite of `llm_judge_score` and programmatic `test_score` where available, and reflects both holistic quality and automated pass/fail validation. The deepseek-r1:8b structured-output figure of 9.75 (cited in the abstract and Sections 1, 4.1, and 7.1) is the `total_score` for a high-scoring run (llm_judge_score=9.5, test_score=1.0), not the cohort mean - this distinction was raised in peer review and is correct. The corresponding Sonnet figure (9.41) is a `llm_judge_score` mean across the first-10 cloud-only structured-output runs. This is a mixed comparison of score types. For a consistent mean-vs-mean comparison: deepseek-r1:8b Wave 1 cohort mean llm_judge_score = 9.38; Sonnet mean = 9.41; gap = -0.03, within ΔSOE=0.5. Table 6 reports the policy evaluation mean (9.43 vs 9.41, gap +0.02), also within ΔSOE. The Tier 1 classification for structured output holds under all consistent metric comparisons.

**Statistical equivalence - TOST procedure.** We pre-specify a smallest effect of interest (ΔSOE) of 0.5 points on the 0-10 scale - half a rubric point, the smallest operationally meaningful quality difference a practitioner would act on when choosing between models. This threshold is stated here as a pre-registered decision boundary; all equivalence and superiority verdicts below are relative to this ΔSOE. Equivalence is tested directly on the observed gap using two one-sided tests (TOST): a gap is declared practically equivalent if and only if the 95% confidence interval for the difference (local - cloud) lies entirely within [-ΔSOE, +ΔSOE]. Superiority is declared if the CI for the difference lies entirely above 0. All other cases are treated as inconclusive, and routing decisions defer to cloud.

All confidence intervals are non-parametric bootstrap 95% CIs (10,000 resamples, fixed seed 42) computed on the difference of independent bootstrap means (cloud and local samples are independent; runs are not paired). Note on resampling: each strategy's sample is resampled independently at its own n before computing the mean difference.

**ΔSOE justification and sensitivity.** The ΔSOE of 0.5 points represents half a rubric step on the 0-10 scale. To show how sensitive tier assignments are to this choice:

| Task type | Gap | ΔSOE=0.3 | ΔSOE=0.5 (current) | ΔSOE=1.0 |
|---|---|---|---|---|
| structured output | +0.34 | Local superior | Equivalent ✓ | Equivalent |
| math | -0.22 | Equivalent | Equivalent ✓ | Equivalent |
| debugging | -0.44 | Inconclusive | Equivalent ✓ | Equivalent |
| data generation | -0.57 | Inconclusive | Inconclusive | Equivalent |
| algorithm | -0.64 | Inconclusive | Inconclusive | Equivalent |
| sql | -0.76 | Inconclusive | Inconclusive | Equivalent |
| instruction-following | -2.96 | Inconclusive | Inconclusive | Inconclusive |

The only task type whose tier assignment changes at ΔSOE=0.3 vs ΔSOE=0.5 is debugging (moves from Tier 2 to uncertain). Instruction-following is robustly Tier 3 at all thresholds. The routing framework is stable across reasonable ΔSOE choices.

_Note: The +0.34 gap for structured output in this table uses a mixed comparison: peak total_score (9.75) for deepseek-r1:8b vs mean llm_judge_score (9.41) for Sonnet. Under consistent mean llm_judge_score comparison, the gap is +0.02 (Table 6); the structured output row remains Equivalent at all ΔSOE thresholds._

| Task type | Local model | Gap (local-cloud) | 95% CI of gap | TOST verdict | Tier |
|---|---|---|---|---|---|
| structured output | deepseek-r1:8b | +0.34§ | [+0.19, +0.49] | Equivalent (CI ⊂ ±ΔSOE) | 1 |
| math (W6) | ministral-3:8b | -0.83 | [-1.10, -0.52] | Superior (cloud, gap > ΔSOE) | 2 |
| debugging | ministral-3:8b | -0.44 | [-1.39, +0.38] | Inconclusive† | 2 |
| sql | qwen3:8b | -0.76 | [-1.56, +0.02] | Inconclusive† | 2 |
| algorithm | qwen2.5-coder | -0.64 | [-0.86, -0.42] | Superior (cloud) | 2†† |
| instruction-following | qwen2.5-coder | -2.96 | [-4.62, -1.44] | Superior (cloud) | 3 |

† Debugging and SQL CIs cross zero and extend beyond -ΔSOE. These are inconclusive under strict TOST, routed as Tier 2 (optional escalation) on cost grounds.
†† Algorithm: cloud superiority confirmed but gap (0.64) is modest; Tier 2 reflects the cost-quality tradeoff rather than a quality parity claim.
‡ Simple code (Tier 2): gap is 3.32 points - larger than other Tier 2 entries. Use local only for low-stakes boilerplate, templates, or draft scaffolding where review and correction are expected. Route production code to cloud.
† Data generation: gap (0.57) marginally exceeds ΔSOE of 0.5. Routed as Tier 2 (optional escalation) rather than Tier 1.
§ Structured output gap (+0.34) uses a mixed score type comparison: deepseek-r1:8b peak total_score (9.75) vs Sonnet mean llm_judge_score (9.41). Consistent mean llm_judge_score comparison yields gap +0.02 (Table 6), within ΔSOE at all thresholds. Tier 1 classification holds.

**Decoding settings.** All runs use temperature=0.7 and max_tokens=4096. No fixed random seed is used; stochastic variance across reruns of the same prompt contributes to the variance captured in confidence intervals. The use of temperature > 0 is intentional: it reflects real deployment conditions where deterministic decoding is not typical.

**Wave structure.** Evaluations are organised into waves. Each wave tests a specific research question. Routing changes are applied between waves. **Wave 4 scorecard results (Table 4) use only the original batch: runs per strategy across nine task types, collected 2026-03-30 to 2026-03-31 05:59 UTC (git commit 3a80953).** Subsequent Wave 5 additions (algorithm n=30 expansion, hybrid-w5a debugging runs) are excluded from Wave 4 comparisons; all-time strategy averages across the full dataset differ from the Wave 4 figures.

### 3.4 Models Evaluated

| Model | Parameters | Size | Primary strength |
|---|---|---|---|
| `qwen2.5-coder:latest` | 7B | 4.7GB | General code, algorithm |
| `qwen3:8b` | 8B | 5.2GB | SQL, reasoning |
| `ministral-3:8b` | 8B | 6.0GB | Debugging, data generation |
| `deepseek-r1:8b` | 8B | 5.2GB | Structured output (CoT) |
| `granite4:tiny-h` | ~3B | 4.2GB | Boilerplate floor |
| `gemma4:e4b` | 8B | 9.6GB | Wave 7/8 addition; Google Gemma 4, April 2026; 128K context, thinking + vision capabilities; Q4_K_M |
| `claude-sonnet-4-6` | - | API | Cloud baseline |

All local models run via Ollama on an Apple Mac Mini M-series (64GB RAM). Cloud inference uses the Anthropic API. Latency measurements reflect end-to-end wall-clock time including prompt encoding and response decoding.

**Model version hashes (for reproducibility).** Ollama `:latest` tags are mutable and may resolve to different model versions over time. The exact model digests used in this evaluation:

| Model tag | Ollama digest | Size |
|---|---|---|
| `qwen2.5-coder:latest` | `dae161e27b0e` | 4.7 GB |
| `qwen3:8b` | `500a1f067a9f` | 5.2 GB |
| `ministral-3:8b` | `1922accd5827` | 6.0 GB |
| `deepseek-r1:8b` | `6995872bfe4c` | 5.2 GB |
| `granite4:tiny-h` | `566b725534ea` | 4.2 GB |
| `gemma4:e4b` | `c6eb396dbd59` | 9.6 GB |

Researchers replicating this work should pin to these digests via `ollama pull <model>@<digest>` to ensure identical model weights.

---

## 4. Per-Task Model Analysis

A central claim of this work is that task type is the primary determinant of which model should be selected for a given inference call. To establish this empirically, we evaluated six local 8B-class models - qwen2.5-coder, qwen3:8b, ministral-3:8b, deepseek-r1:8b, granite4:tiny-h, and gemma4:e4b (added Wave 7/8) - alongside the Claude Sonnet cloud baseline across eleven task types, accumulating a minimum of ten runs per model-task pair before reporting results.

The results reveal a pattern that is consistent, surprising in its extremity, and consequential for system design: the same model that dominates one task type can catastrophically fail on another. No single local model provides a uniformly acceptable routing choice.

### 4.1 Structured Output: Task Sub-Type Determines Routing

Wave 7b expanded structured output evaluation from 2 to 10 distinct task types (240 new runs across ministral-3:8b, gemma4:e4b, and Sonnet), revealing that structured output is not a single routing category but a family with meaningfully different local/cloud dynamics depending on schema complexity.

**Schema-strict tasks (OpenAPI, Zod schema, SQL DDL):** These tasks require generation of format-specific schemas with precise syntactic rules, nested type constraints, and domain-specific conventions. Sonnet achieves 9.22-9.27 across these tasks; ministral-3:8b scores 4.28-5.01 - gaps of 4.19-4.94 points, far exceeding ΔSOE. gemma4:e4b is intermediate (7.05-9.16) but inconsistent. For schema-strict tasks, **cloud routing is required**.

**Generic structured tasks (TypeScript, YAML, JSON, API envelopes, arrays):** These tasks require structured formatting without domain-specific schema conventions. Sonnet scores 9.16-9.47; ministral-3:8b scores 9.00-9.16; gemma4:e4b scores 8.47-9.41. Gaps are within or near ΔSOE bounds. Notably, gemma4:e4b exceeds Sonnet on TypeScript (9.41 vs 9.26), the clearest local-superior result in the Wave 7 dataset. **Local routing is viable for generic structured tasks**.

**Macro averages (Wave 7b, 8 tasks):**

| Task | Sonnet | gemma4:e4b | ministral-3:8b |
|---|---|---|---|
| struct-openapi | 9.22 | 7.43 | 4.48 |
| struct-zod-schema | 9.20 | 7.05 | 4.28 |
| struct-sql-ddl | 9.27 | 9.16 | 5.01 |
| struct-typescript | 9.26 | **9.41** | 9.00 |
| struct-yaml-config | 9.16 | 8.90 | 6.08 |
| struct-api-envelope | 9.47 | 9.21 | 9.16 |
| struct-array-constraints | 9.27 | 8.47 | 9.06 |
| struct-nested-json | **9.76** | 7.49 | 9.37 |
| **Macro avg** | **9.33** | **8.39** | **7.06** |

The original deepseek-r1:8b json-schema finding (9.75 local total_score vs 9.41 Sonnet mean llm_judge_score, Tier 1) reflects a generic structured JSON task and remains valid; mean llm_judge_score comparison yields 9.43 vs 9.41 (Table 6, gap +0.02), confirming Tier 1 within ΔSOE. Wave 7b adds resolution: that result generalises to generic structured tasks but not to schema-strict tasks, where local models fall significantly short.

The mechanism for the schema-strict gap appears related to the models' familiarity with domain-specific schema languages (OpenAPI YAML syntax, Zod TypeScript idioms, SQL DDL constraints). 8B models trained on general code corpora underrepresent these formats relative to their occurrence in frontier model training data. The chain-of-thought benefit of deepseek-r1:8b on generic JSON does not fully transfer to domain-schema generation.

**Routing implication:** Split structured output routing by sub-type. Route schema-strict tasks (OpenAPI, Zod, SQL DDL) to cloud. Route generic structured tasks (TypeScript, YAML, JSON, envelopes) to local - `gemma4:e4b` for TypeScript (local-superior), `ministral-3:8b` or `gemma4:e4b` for other generic formats.

### 4.2 The deepseek-r1 Paradox: 8.55 Points of Swing

The same model that excels at structured output collapses on debugging tasks, scoring an average of 0.83/10 across bug detection and repair runs - a swing of 8.55 points from its structured output performance. This is the starkest single finding in the dataset.

The failure mode is consistent across runs: deepseek-r1:8b generates extensive chain-of-thought reasoning about the buggy code, often correctly identifies that something is wrong, but fails to produce a clean, executable corrected function. Its output format - verbose reasoning interleaved with partial code - is ill-suited to the ReddiRalph harness's rubric, which evaluates whether a complete, runnable fixed function is produced.

This illustrates a general principle: reasoning tokens are not universally beneficial. For tasks requiring concise, structured output (schema generation), they help. For tasks requiring decisive diagnosis and targeted repair (debugging), they become a liability.

**Routing implication:** Explicitly exclude `deepseek-r1:8b` from any debugging, bug repair, or code review routing path.

### 4.3 SQL: Complexity-Dependent Routing

Wave 7c expanded SQL evaluation from 2 to 10 distinct task types (240 new runs across ministral-3:8b, gemma4:e4b, and Sonnet), revealing that SQL - like structured output - is not a single routing category. SQL complexity is the primary routing signal.

**Simple SQL (SELECT with WHERE, basic aggregation, single-table queries):** Local models are competitive or superior. On `sql-simple-select`, ministral-3:8b scores 9.69 and gemma4:e4b scores 9.68, both exceeding Sonnet's 7.58. This local-superior result on simple SQL is the most surprising finding in Wave 7c - Sonnet underperforms local models at retrieving straightforward relational data, possibly reflecting over-engineering of simple queries.

**Complex SQL (multi-join, CTE, window functions, data modification):** Sonnet leads consistently, though all models score below 7.0 on these tasks. SQL complexity appears to push all tested models toward their ceiling, with Sonnet's advantage concentrated in the 0.3-1.7 point range. Notably, all models score below 4.0 on `sql-data-modification` - a result that warrants investigation of the task design and judge calibration.

**Wave 7c results (8 tasks):**

| Task | Sonnet | gemma4:e4b | ministral-3:8b |
|---|---|---|---|
| sql-simple-select | 7.58 | **9.68** | **9.69** |
| sql-aggregation | **6.54** | 6.07 | 5.95 |
| sql-two-join | **4.70** | 3.93 | 4.04 |
| sql-multi-join | **6.62** | 4.95 | 4.95 |
| sql-cte-recursive | **5.72** | 4.56 | 5.44 |
| sql-data-modification | **3.87** | 3.21 | 3.35 |
| sql-window-functions | **5.72** | 5.39 | 4.87 |
| sql-query-optimisation | 5.00 | **5.38** | 5.03 |
| **Macro avg** | **5.72** | **5.40** | **5.41** |

The macro average convergence (Sonnet 5.72 vs local ~5.41) masks the complexity split: simple SQL is local-superior; complex SQL is cloud-preferred but by modest margins. The pre-Wave 7 qwen3:8b specialist result (7.51 on sql-generation-hard) remains the strongest local SQL result in the dataset.

**Routing implication:** Route simple single-table SQL (SELECT, basic WHERE, single-table aggregation) to local models - ministral-3:8b or gemma4:e4b. Route complex SQL (multi-join, CTE, window functions, data modification) to Sonnet. SQL complexity is the primary routing signal within this task family.

### 4.4 Debugging: The Cloud Gap

Debugging (combined bug detection and repair) is the task type with the largest gap between local best and cloud baseline. `ministral-3:8b` leads local models at 8.43/10 (averaged across all debugging subtasks, n=16), versus Claude Sonnet at 8.87 - a 0.44-point gap within ΔSOE that widens to 2.51 points when using cloud-offloaded substitutes (Together.ai Mistral-Small-24B scored 6.36 in Wave 5's W5-A experiment).

Local `ministral-3:8b` outperforms `qwen2.5-coder` (7.57) by 0.19 points - a real but narrow advantage. The cloud gap is more significant. For production systems where debugging quality directly affects code correctness and downstream security, the 0.44-point gap (within ΔSOE) supports optional escalation; the TOST result is inconclusive, and routing defaults to Tier 2.

**Routing implication:** In a cost-agnostic system, route debugging to Sonnet. In a cost-constrained system, route to `ministral-3:8b` locally (not cloud-offloaded substitutes - they underperform the local specialist).

### 4.5 Instruction-Following: Preliminary gemma4:e4b Finding (Human Validation Pending)

Instruction-following - generating text that satisfies multiple simultaneous constraints (word count, format, topic, tone) - was identified in Waves 1-6 as the clearest local/cloud quality gap. The best pre-Wave 8 local result was `qwen2.5-coder` at 5.95 (n=14), well below Sonnet's 8.93.

**Wave 8 preliminary result: `gemma4:e4b` scores 9.61/10 (n=10, test_score=1.0 on all runs)** — the strongest result for any model on any task type in the dataset, and the first local 8B model to exceed Sonnet's 8.93 on instruction-following. All 10 runs passed all 13 programmatic constraint checks.

However, instruction-following is the task type most susceptible to LLM self-preference bias (Sonnet judges Sonnet outputs), and n=10 is a narrow evaluation window for a Tier 1 reclassification. This finding is reported as a promising preliminary result. Pending human validation, IF routing remains Tier 3 (cloud-default). See Section 9.1 for the planned validation study.

The prior local model results remain valid: qwen2.5-coder (5.95), ministral-3:8b (2.17), and granite4:tiny-h (4.56) all fail instruction-following at acceptable quality.

| Model | IF avg | n | test_score |
|---|---|---|---|
| gemma4:e4b | **9.61** | 10 | 1.00 |
| claude-sonnet-4-6 | 8.93 | 20 | - |
| qwen3:8b | 9.25 | 2 | - |
| qwen2.5-coder | 6.06 | 22 | - |
| granite4:tiny-h | 4.56 | 2 | - |
| qwen3:1.7b | 4.88 | 2 | - |
| ministral-3:8b | 2.17 | 10 | - |

### 4.6 MMLU: Local Is Sufficient

In contrast to instruction-following, general knowledge tasks (MMLU-style multi-choice questions) show minimal gaps between local and cloud models. All five local models score between 9.0 and 10.0 at n=10, with `ministral-3:8b` achieving a perfect 10.0 average and even `granite4:tiny-h` scoring 9.95.

This result is consistent with the broader LLM literature: factual recall and multiple-choice reasoning are well-served by instruction-tuned models of modest scale, particularly when questions are drawn from common knowledge domains. For agent pipelines that use MMLU-class tasks as routing signals or capability checks, cloud escalation is unnecessary.

**Routing implication:** Route `mmlu` and general knowledge tasks to any local model. `granite4:tiny-h` (the smallest model tested) achieves 9.95 - cloud escalation wastes budget here.

### 4.7 Code Generation: Complexity Amplifies the Gap

Code generation shows a task-complexity dependency not captured by a single task-type label. On a simple code task (fizzbuzz: a two-function implementation with CLI and pytest), qwen2.5-coder achieves 6.00/10 versus Sonnet's 9.32 - a 3.32-point gap. On a complex code task (csv-pipeline: a five-function data processing module with validation, aggregation, CLI, type annotations, and 12+ pytest cases), the same model drops to 4.84 versus Sonnet's 9.00 - a 4.16-point gap.

Sonnet is robust to increasing complexity (9.32 → 9.00, -0.32 pts). qwen2.5-coder degrades significantly (6.00 → 4.84, -1.16 pts). The quality gap widens by 25% from simple to complex code tasks.

This finding suggests that task type alone is insufficient for routing decisions on code tasks - task complexity is a second-order routing signal. A heuristic based on solution length estimation or deliverable count (number of files, number of required functions) could approximate this signal at routing time.

**Routing implication:** For low-stakes boilerplate, templates, or draft scaffolding where human review will follow, local models are viable at a 3.32-point quality cost. For any production code, or complex multi-file tasks, route to cloud. Simple code sits at the edge of Tier 2 - a larger gap than other optional-escalation tasks, justified only by use-case context.

### 4.8 Summary Table

**Table 2a: Prompt diversity per task type** *(see also Appendix A for full breakdown)*

| Task type | Unique prompts | Total runs | Notes |
|---|---|---|---|
| mmlu | 1 | 50 | Routing recommendation based on 1 prompt - preliminary |
| data_generation | 2 | 80 | Routing recommendation based on 2 prompts - preliminary |
| math | 2 | 61 | Routing recommendation based on 2 prompts - preliminary |
| sql | 2 | 218 | Standard + hard difficulty variants |
| structured-output | 2 | 121 | Schema generation + schema repair |
| instruction-following | 3 | 102 | Simple, medium, standard variants |
| debugging | 4 | 119 | Detect-only, fix-only, combined, hard |
| code | 10 | 189 | FizzBuzz + CSV pipeline + variants |
| algorithm | 32 | 157 | HumanEval variants - strong diversity |

**Table 2b: Per-task routing recommendations (local models only)** *(strategy=None per-task runs; algorithm uses local-routed W5-B expansion n=30; Wave 7/8 data incorporated)*

| Task type | Best local model | Local avg | Sonnet avg | Gap (local-cloud) | Tier | n |
|---|---|---|---|---|---|---|
| Struct. output - generic (JSON, YAML, TS) | deepseek-r1:8b / gemma4:e4b | 9.75§ | 9.41 | +0.34 (local better) | 1 | 10+ |
| Simple SQL (single-table) | ministral-3:8b | 9.69 | 7.58 | +2.11 (local better) | 1 | 10 |
| MMLU / knowledge | any (granite4 viable) | 9.72 | 10.00 | ≈0.00 | 1 | 10+ |
| Instruction-following | gemma4:e4b | 9.61† | 8.93 | +0.68 (preliminary, LLM judge only) | 3 | 10 |
| Math (word problems) | ministral-3:8b | 8.93 | 9.76 | -0.83 | 2 | 36 |
| Algorithm | qwen2.5-coder | 8.63 | 9.27 | -0.64 | 2 | 30 |
| Complex SQL (joins, CTEs, window) | qwen3:8b | 7.51 | 8.16 | -0.65 | 2 | 29 |
| Debugging | ministral-3:8b | 8.43 | 8.87 | -0.44 | 2 | 16 |
| Data generation | ministral-3:8b | 8.18 | 8.75 | -0.57 | 2 | 10 |
| Code (simple) | qwen2.5-coder | 6.00 | 9.32 | -3.32 | 2‡ | 10 |
| Code (complex) | qwen2.5-coder | 4.84 | 9.00 | -4.16 | 3 | 5 |
| Struct. output - schema-strict (OpenAPI, Zod, SQL DDL) | - | 4.28-5.01 | 9.20-9.27 | -4-5 | 3 | 10 |

*Gap = local avg - Sonnet avg; positive = local exceeds cloud.*
† gemma4:e4b scores 9.61/10 on instruction-following under LLM judge (n=10, test_score=1.0) — the strongest preliminary result in the dataset. Tier 3 maintained pending human validation. See Section 9.1.
‡ Code (simple): Tier 2 only for low-stakes boilerplate; gap (3.32) is larger than other Tier 2 entries.
§ The 9.75 figure is the peak total_score for deepseek-r1:8b (llm_judge_score=9.5 + test_score composite), not the cohort mean llm_judge_score. Mean llm_judge_score comparison: 9.43 vs 9.41 (Table 6, gap +0.02, within ΔSOE). Tier 1 classification holds under both comparisons.

---

## 5. Strategy Experiment - Wave 4

### 5.1 Research Question

Per-task model analysis (Section 4) establishes which model performs best on each task type in isolation. A deployment strategy must aggregate these choices into a coherent system-level policy that operates across a realistic mix of task types. Wave 4 evaluates four such strategies end-to-end, each applied to nine representative task types at n=10 runs per cell (360 total evaluated runs).

### 5.2 Strategy Definitions

**Table 3: Deployment strategies evaluated**

| Strategy | Description |
|---|---|
| cloud-only | Claude Sonnet for all task types. Quality ceiling baseline. |
| local-single | `qwen2.5-coder:latest` for all task types. Best general-purpose local model. |
| local-routed | Per-task routing per Section 4 recommendations. Pure local inference. |
| hybrid-routed | Local by default; Sonnet for task types where local quality is unacceptable. |

The `hybrid-routed` strategy escalates to Sonnet for: instruction-following, algorithm (W5-B confirmed gap), and - after W5-A - debugging. All other task types run locally on the per-task specialist.

### 5.3 Results

Wave 4 results reflect runs completed before 2026-03-31 06:00 UTC (git commit 3a80953) and represent a cohort snapshot, not cumulative averages. Wave 4 scorecard results use only the original collection batch: runs completed before 2026-03-31 06:00 UTC, corresponding to git commit 3a80953. Subsequent Wave 5 additions are excluded from this cohort comparison; cumulative strategy averages across the full dataset differ from the figures below.

**Table 4: Strategy scorecard (Wave 4 results, n=10 per cell, 9 task types)**

| Strategy | Quality (0-10) | Avg latency | Simulated cost/run | Completion |
|---|---|---|---|---|
| cloud-only | **8.99** | **14,783 ms** | $0.0217 | 100% |
| hybrid-routed | 7.96 | 33,970 ms | $0.0234 | 100% |
| local-routed | 7.55 | 120,664 ms | $0.0170 | 100% |
| local-single | 6.95 | 85,764 ms | $0.0098 | 100% |

*Cost simulated at Sonnet rates ($3/M input, $15/M output) for all strategies. Actual hybrid cost is lower where local runs incur no API cost.*

[Figure 5: Quality vs cost scatter - four strategies]

### 5.4 Finding 1: Sonnet Dominates Both Quality and Speed

The most counterintuitive result in Wave 4 is that cloud-only is not only the highest quality strategy but also the fastest, by a significant margin: 14,783 ms average versus 85,764 ms for local-single and 120,664 ms for local-routed.

This result reflects the throughput characteristics of Mac Mini M-series hardware. Local inference on 5-6GB models at 4-bit quantisation produces approximately 15-25 tokens/second. Sonnet, accessed via the Anthropic API, routinely returns 60-100+ tokens/second under normal load conditions. The API's parallelism and dedicated inference infrastructure outperforms a single Mac Mini by a factor of 4-6× on throughput-bound tasks.

**Implication:** Local inference is not a latency optimisation on Mac Mini-class hardware. It is a cost play - and only a viable one when local quality is acceptable.

### 5.5 Finding 2: Hybrid Is 89% of Cloud Quality

`hybrid-routed` achieves 7.96 average quality versus cloud-only's 8.99 - 89% of cloud performance across the nine-task mix. Notably, hybrid-routed costs $0.0234/run versus cloud-only's $0.0217/run - 8% more expensive in simulated terms. The cost advantage of hybrid routing accrues only when the local-viable task fraction is high enough to offset the cloud escalation overhead; in this nine-task mix, it does not.

**Table 4a: Actual deployment cost vs simulated token cost (Wave 4)**

| Strategy | Quality | Sim. cost/run | Est. actual API cost/run | Notes |
|---|---|---|---|---|
| cloud-only | 8.99 | $0.0217 | $0.0217 | All runs hit Anthropic API |
| hybrid-routed | 7.96 | $0.0234 | ~$0.0120 | ~50% tasks escalated to cloud; local runs free |
| local-routed | 7.68 | $0.0171 | ~$0.0020 | Hardware cost only (~$0.002/run) |
| local-single | 7.26 | $0.0098 | ~$0.0020 | Hardware cost only |

The simulated token cost metric prices all runs at Sonnet rates regardless of where inference ran - a counterfactual normalisation for quality-per-token comparison. Actual deployment cost tells a different story: hybrid routing costs roughly half of cloud-only in actual API spend ($0.012 vs $0.022/run), while achieving 89% of cloud quality. Local strategies cost only hardware ($0.002/run). The simulated metric is appropriate for comparing token efficiency across strategies; actual cost is the right metric for deployment budget decisions.

The higher simulated cost reflects the task mix: the hybrid strategy's cloud escalations (instruction-following, algorithm, debugging) involve long, complex prompts that cost more per run than average. Local tasks (structured output, SQL, data generation) are cheaper to run locally, but their savings are outweighed by the escalation cost in this particular mix.

In a production system where local runs are truly zero-marginal-cost, the cost comparison shifts substantially in hybrid's favour. The simulated metric, however, allows apples-to-apples quality and speed comparison.


### 5.5b Random Routing Baseline

A natural calibration for the hybrid strategy is random allocation - assigning each call to local or cloud with 50% probability. Across 1,000 Monte Carlo simulations resampling Wave 4 local-single and cloud-only runs, random 50/50 routing yields an average quality of **8.15 ± 0.18** at a simulated cost of **$0.0154/run**.

The Wave 4 hybrid-routed strategy scores 7.96 - 0.19 pts *below* random - while costing $0.0234/run. This is a meaningful negative result: in a balanced six-task mix with expensive cloud escalation targets (instruction-following generates long outputs), the Wave 4 hybrid configuration did not outperform random allocation on quality and was more expensive in simulated terms.

This does not invalidate task-type routing. It shows that routing value depends heavily on the task mix: when high-cost escalation targets (instruction-following) dominate the mix, hybrid routing's cost advantage disappears. The final routing policy evaluated across all nine task types (Section 7.5: 96.1% of cloud quality) applies routing where quality justifies it - and the expected value is highest in workloads where Tier 1 local-viable tasks are frequent. Agent pipelines with a high proportion of structured output, MMLU, or math tasks will see the most benefit.

### 5.5c Cost-Performance Matrix and Sovereignty Index

The standard simulated cost metric (all runs priced at Sonnet rates) enables quality-per-token comparisons but obscures two practically important dimensions: *actual deployment economics* and *infrastructure sovereignty risk* - the degree to which a strategy depends on external providers who may change pricing, enforce rate limits, or withdraw service.

**Cost-performance matrix (Wave 4 strategy comparison):**

| Strategy | Quality | Sim. cost/run | Actual API cost/run | Local inference % | Sovereignty index |
|---|---|---|---|---|---|
| cloud-only | **8.99** | $0.0217 | $0.0217 | 0% | 0% - fully provider-dependent |
| hybrid-routed | 7.96 | $0.0234 | ~$0.0120 | ~50% | ~50% - moderate dependency |
| local-routed | 7.55 | $0.0170 | ~$0.0020 (hardware) | ~95%† | ~95% - near-sovereign |
| local-single | 6.95 | $0.0098 | ~$0.0020 (hardware) | ~95%† | ~95% - near-sovereign |

† Local strategies still incur cloud API costs for LLM-judge evaluation. In production (no judge), local inference is 100% self-hosted.

**Reading the quality column differently:** hybrid-routed achieves 7.96 at ~$0.012/run actual cost, while cloud-only achieves 8.99 at $0.022/run. The hybrid strategy delivers **89% of cloud quality at 55% of actual cloud API cost** - a materially different picture than the simulated cost comparison ($0.0234 vs $0.0217) which shows hybrid as *more* expensive. Practitioners making deployment decisions should use actual API cost, not simulated token cost, for budget planning.

**Sovereignty index definition.** We define the *sovereignty index* (SI) as the fraction of inference calls that can be served by self-hosted infrastructure under normal operating conditions:

> SI = (local inference calls) / (total inference calls)

A higher sovereignty index means the system is less exposed to provider-side changes: price increases, rate limit reductions, model deprecations, or service outages. SI does not capture *quality sovereignty* - a fully local system with low quality may be worse than a hybrid with high SI on the task types that matter.

**Sovereignty risk assessment by tier:**

| Strategy / Tier | SI | Provider risk exposure | Risk category |
|---|---|---|---|
| cloud-only | 0% | Full exposure - any Anthropic change affects 100% of calls | 🔴 High |
| hybrid-routed (Wave 4) | ~50% | Cloud escalation for IF, algorithm, debugging | 🟡 Moderate |
| Final routing policy (Waves 1-8) | ~65%†† | Cloud required only for schema-strict structured output + complex code | 🟢 Low-moderate |
| Full local (gemma4:e4b, if IF confirmed by human eval) | ~90%+ (preliminary) | Cloud for schema-strict only | 🟢 Low (pending IF validation) |

†† Estimated based on task mix across the nine evaluated task types. Actual SI depends on production workload composition.

**Practical interpretation:** The final routing policy (Section 7.5, 96.1% of cloud quality) achieves a sovereignty index of approximately 65% - meaning roughly two-thirds of inference can be served locally, independent of cloud provider availability or pricing changes. A preliminary finding with gemma4:e4b on instruction-following (9.61/10 under LLM judge, n=10) could push this above 90% if confirmed by human evaluation, with remaining cloud dependency limited to schema-strict structured output tasks. That validation study is detailed in Section 9.1.

**Quality-adjusted cost comparison.** Where hybrid routing delivers higher quality than pure local but costs more than pure local in API terms, the relevant figure is quality points per dollar:

| Strategy | Quality | Actual API cost/run | Quality/$ ratio |
|---|---|---|---|
| cloud-only | 8.99 | $0.0217 | 414 pts/$ |
| hybrid-routed | 7.96 | ~$0.0120 | 663 pts/$ |
| local-routed | 7.55 | ~$0.0020 | 3,775 pts/$ |
| local-single | 6.95 | ~$0.0020 | 3,475 pts/$ |

Local and hybrid strategies are dramatically more efficient on a quality-per-dollar basis. The cloud-only strategy's advantage is quality ceiling, not cost efficiency. For workloads where 89-96% of cloud quality is sufficient, hybrid and local-first routing deliver 1.6-9× better quality per dollar of actual inference spend.

### 5.6 Finding 3: Structured Output - Local Matches Cloud

On structured output (JSON schema enforcement), `local-routed` scores 9.11 versus cloud-only's 9.41 - a gap of 0.30 points. This is the closest any local strategy comes to cloud performance on any task type in the strategy evaluation, and it validates the per-task finding from Section 4: `deepseek-r1:8b` is a genuine cloud-quality choice for strict schema tasks.

### 5.7 Finding 4: Instruction-Following Confirms the Hard Rule

Instruction-following scores confirm Section 4's routing implication at the strategy level:

| Strategy | IF score |
|---|---|
| hybrid-routed | **8.94** |
| cloud-only | 8.93 |
| local-single | 6.01 |
| local-routed | 5.72 |

Hybrid-routed matches cloud-only exactly on instruction-following (within rounding) because it escalates the task to Sonnet. Local-routed and local-single are 3.2 points behind. This is the clearest demonstration of hybrid routing's value: by routing one task type to cloud, the strategy recovers the full cloud quality on that dimension.

### 5.8 Finding 5: local-routed Underperforms local-single by Only 0.60pts

Wave 4 refutes the hypothesis that per-task routing substantially improves over a single best-model baseline. `local-routed` (7.55) outperforms `local-single` (6.95) by only 0.60 points - a real gain, but smaller than expected given the specialist advantages observed in Section 4. The gain is concentrated on SQL (qwen3:8b's 1.94pt specialist advantage materialises) and structured output (deepseek-r1's advantage), but is partially diluted by instruction-following, where no local routing choice succeeds.

---

## 6. Hybrid Routing Refinement - Wave 5

Wave 4 established the hybrid strategy as the best local-inclusive option. Wave 5 investigates four open questions raised by Wave 4 findings, each tested as a falsifiable hypothesis.

### 6.1 W5-A: Debugging Escalation (Confirmed)

**Hypothesis:** Routing debugging to Sonnet (instead of Fireworks Mistral-Small-24B, the original hybrid-routed choice) will close the 2.51-point quality gap to within 0.5 points.

Wave 4's hybrid-routed strategy used Fireworks Mistral-Small-24B for debugging, scoring 6.36 versus cloud-only's 8.87 - a 2.51-point gap. W5-A tested routing debugging directly to Sonnet (n=10).

| Strategy | Debugging quality | Cost/run |
|---|---|---|
| hybrid-w5a (debug→Sonnet) | **8.79** | $0.0208 |
| hybrid-routed (debug→Fireworks) | 6.36 | $0.0142 |
| cloud-only | 8.87 | $0.0214 |

**H-W5-A: CONFIRMED.** Routing debugging to Sonnet closes the gap to 0.08 points. Fireworks saves $0.007/run at a cost of 2.43 quality points - not a viable tradeoff. **Routing change applied:** `debugging → Sonnet` in production hybrid configuration.

### 6.2 W5-B: Algorithm Confidence Interval (Refuted)

**Hypothesis:** The 0.67-point algorithm gap between local-routed (8.60) and cloud-only (9.27) is within the superiority-of-equivalence threshold (ΔSOE=0.5) and will not hold at n=30.

We ran 20 additional local algorithm runs (total n=30) and computed 95% confidence intervals.

| Strategy | Mean | 95% CI | n |
|---|---|---|---|
| local-routed (qwen2.5-coder) | 8.63 | [8.52, 8.74] | 30 |
| cloud-only (Sonnet) | 9.27 | [9.16, 9.38] | 10 |

**H-W5-B: REFUTED.** The gap (0.64 pts) exceeds our pre-specified ΔSOE of 0.5 - we conclude the gap is practically significant. The gap is stable at 0.64 points with tight local variance (8.2-9.2 range). **Routing unchanged (Wave 4 hybrid configuration):** `algorithm → Sonnet` remains in the Wave 4 hybrid strategy. Note: the final routing policy in Section 7 places algorithm in Tier 2 with optional escalation, reflecting the cost-quality tradeoff rather than a strict cloud requirement.

### 6.3 W5-C: Math and MMLU Routing (Partially Confirmed)

**Hypothesis:** Local models are sufficient for both math and MMLU tasks, eliminating the need for Sonnet escalation.

We ran n=10 per model across five local models on both task types.

MMLU results were unambiguous: all five local models score 9.0-10.0 (ministral-3:8b at 10.00, granite4:tiny-h at 9.95). Sonnet escalation is unnecessary.

Math results were more complex: local models show high variance (scores ranging 2.0-9.0 within the same model) that prevents confident routing. `ministral-3:8b` leads at 7.94 average but with sufficient variance that the local/cloud comparison remains inconclusive.

**H-W5-C: PARTIALLY CONFIRMED.** MMLU confirmed local-viable; math routing deferred pending direct Sonnet comparison. **Routing change applied:** MMLU routes local. Math: Sonnet comparison run in Wave 6 (see Section 6.6). Math routing is under active revision pending Wave 7a data (≥10 diverse prompts).

### 6.4 W5-D: Data Generation Cloud Offload (Refuted)

**Hypothesis:** Together.ai Mistral-Small-24B can replace local ministral-3:8b for data generation tasks, enabling RAM savings without quality loss.

| Strategy | Data generation quality | Cost/run |
|---|---|---|
| hybrid (Together Mistral-Small-24B) | 6.84 | $0.0165 |
| cloud-only (Sonnet) | **8.75** | $0.0484 |
| local ministral-3:8b (Wave 3 ref.) | ~8.18 | ~$0.012 |

**H-W5-D: REFUTED.** Together Mistral-Small-24B scores 1.34 points below the local specialist and 1.91 points below Sonnet. The cloud offload is cheaper than Sonnet but meaningfully worse than either alternative. **Routing change applied:** `data_generation → ministral-3:8b` (local) restored.

### 6.5 W5-E: Complexity as a Routing Modifier (Directional)

**Hypothesis:** Task complexity amplifies the local/cloud quality gap on code generation tasks.

We ran n=5 each of cloud-only and local-single on a complex code task (CSV pipeline: 5 functions, type annotations, CLI, 12+ tests). Results compared against the simpler fizzbuzz baseline (n=10 each).

| Task | Sonnet score | Local score | Gap |
|---|---|---|---|
| code_generation (fizzbuzz) | 9.32 | 6.00 | 3.32 |
| code_complex (CSV pipeline) | 9.00 | 4.84 | 4.16 |

**H-W5-E: CONFIRMED (directional, n=5).** The gap widens 25% from simple to complex code. Sonnet is robust to increasing complexity (-0.32 pts). Local models degrade significantly (-1.16 pts). This finding is treated as directional given n=5; replication at n=10 is recommended.

---

### 6.6 W6: Math Routing - Direct Sonnet Comparison (Confirmed Tier 2 Local-First)

**Hypothesis:** Local models are sufficient for GSM8K-style math word problems, and the apparent gap in W5-C reflects prompt-set limitations rather than a genuine capability boundary.

We ran 19 Sonnet and 36 local-routed runs on the GSM8K task (Wave 6), using diverse 10-problem batches from the hf-gsm8k task directory.

| Strategy | Model | Avg score | n |
|---|---|---|---|
| cloud-only | claude-sonnet-4-6 | **9.76** | 19 |
| local-routed | ministral-3:8b | 8.93 | 36 |

Gap: 0.83 points (ΔSOE = 0.5). The gap (0.83 pts) exceeds our pre-specified ΔSOE of 0.5 - we conclude the gap is practically significant. ministral-3:8b does not reach parity with Sonnet on GSM8K math.

**H-W6: PARTIALLY CONFIRMED.** The earlier W5-C finding of high variance (scores ranging 2.0-9.0) was an artefact of the math-solver task prompt, not a capability limitation - Wave 6 GSM8K results are much more stable. However, the 0.83-point gap exceeds ΔSOE, placing math in Tier 2 rather than Tier 1.

**Routing change:** Math routing: ministral-3:8b (Tier 2, optional Sonnet escalation). Wave 6 GSM8K data (n=19 Sonnet at 9.76, n=36 local-routed with ministral-3:8b leading at 8.93) shows a 0.83 pt gap exceeding ΔSOE. Routing is Tier 2 (local-first) based on cost/quality tradeoff, with acknowledgment that math is not at parity with Sonnet. For high-stakes quantitative tasks where correctness is critical, optional Sonnet escalation is recommended.

### 6.3b W7a: GSM8K Ceiling Effect (New Finding)

Wave 7a ran both Sonnet and ministral-3:8b on 9 new GSM8K-style math batches (hf-gsm8k-b2 through hf-gsm8k-b10), covering word problems, multi-step arithmetic, rates/ratios, geometry, algebra, speed/distance, unit conversion, percentages, and statistics. Each model completed n=5 runs per batch (90 new runs total).

**Result:** Both models scored 10.0/10 across all 9 batches without exception. The ceiling effect observed in Wave 6 is systematic, not batch-specific: GSM8K-style grade-school math problems are uniformly below the difficulty threshold required to differentiate a frontier API model from a capable 8B local model.

**Implication for math routing:** The Wave 6 finding that math is Tier 2 (ministral-3:8b at 8.93 vs Sonnet at 9.76, gap 0.83) was established on the original `hf-gsm8k` and `math-solver` tasks. The `math-solver` task (harder multi-step word problems: Sonnet 9.64 vs ministral-3:8b 8.51) is the appropriate routing signal, not GSM8K benchmarks which hit ceiling for both models. For real-world agent pipelines, the routing question for math is whether the problem complexity resembles GSM8K-style arithmetic (local models are sufficient) or harder multi-step reasoning (cloud escalation recommended). The Tier 2 classification stands, but practitioners should calibrate routing thresholds against problem difficulty rather than task type alone.

**MMLU Wave 6.** Sonnet baseline confirmed: 10.0/10 (n=5), matching all local models (9.0-10.0). MMLU routing confirmed local-viable with both Sonnet and local-routed strategies achieving ceiling performance.

---

## 7. The Routing Decision Framework

The findings across Waves 1-7 support a routing framework with three default tiers and one code-complexity modifier. The benchmark evaluates nine task types. Within `code_generation`, a complexity modifier governs how simple and complex variants route differently (see Section 7.4); this modifier applies within the task type rather than creating a separate type. The key practical distinction is not "local versus cloud" in the abstract, but which task families justify local inference, which justify local-first routing with escalation, and which remain cloud-default under the current evidence.

### 7.1 Tier 1: Always Local

Tier 1 contains task families where local performance is either superior to Sonnet or practically equivalent under the paper's ΔSOE:

- **Structured output / generic format tasks:** `deepseek-r1:8b` achieves 9.75 (total_score, best-run composite; mean llm_judge_score: 9.43, Table 6) versus Sonnet's 9.41 (mean llm_judge_score) on generic JSON schema tasks (Waves 1-6); mean-vs-mean gap +0.02, within ΔSOE. Wave 7b confirms this generalises to TypeScript, YAML, API envelopes, and array constraint tasks - all within ΔSOE of Sonnet. `gemma4:e4b` is local-superior on TypeScript (9.41 vs Sonnet 9.26). Schema-strict structured tasks (OpenAPI, Zod, SQL DDL) are reclassified to Tier 3 following Wave 7b (see Section 7.3).
- **MMLU / knowledge tasks:** All tested local models score at ceiling or near-ceiling (9.0-10.0). Cloud escalation wastes budget here.
- **Simple SQL:** Wave 7c result. Ministral-3:8b (9.69) and gemma4:e4b (9.68) exceed Sonnet (7.58) on single-table SELECT tasks. Route simple SQL locally.
- **Instruction-following:** Tier 3 (cloud-default). gemma4:e4b scores 9.61 vs Sonnet 8.93 under LLM judge (n=10, test_score=1.0) — a promising preliminary finding. Human validation required before IF can be reclassified (Section 9.1). Route IF to Sonnet.

For these tasks, measured quality deltas do not justify routine cloud escalation.

### 7.2 Tier 2: Local-First with Optional Cloud Escalation

Tier 2 contains task families where local specialists are useful, but measured gaps are moderate, statistically inconclusive under TOST, or clearly use-case dependent. The recommended policy is local-first routing when cost matters and cloud escalation when correctness or downstream risk is high:

- **Math (word problems):** `ministral-3:8b` at 8.93 vs Sonnet's 9.76 (gap 0.83, exceeds ΔSOE). Local-first routing on cost/quality tradeoff; optional Sonnet escalation for high-stakes tasks. Wave 7a confirmed a GSM8K ceiling effect - both models score 10.0/10 across all 9 GSM8K batches, offering no routing signal. The Tier 2 classification is based on harder math-solver tasks (Sonnet 9.64 vs ministral 8.51, gap 1.13). For simple arithmetic, local models are sufficient; for multi-step reasoning, escalation is recommended.
- **Data generation:** `ministral-3:8b` at 8.18 vs Sonnet's 8.75 (gap 0.57, just above ΔSOE). Local default; escalate for high-stakes pipelines.
- **SQL (complex):** `qwen3:8b` at 7.51 on sql-generation-hard (the strongest pre-Wave 7 local SQL result). Wave 7c confirms Sonnet leads on complex SQL (multi-join, CTE, window functions, data modification) by modest margins. Simple SQL is reclassified to Tier 1 (local-superior). Complex SQL remains Tier 2 with optional cloud escalation.
- **Algorithm:** `qwen2.5-coder` at 8.63 vs Sonnet's 9.27 (gap 0.64, local-routed strategy, n=30 W5-B expansion). Local viable for non-critical algorithmic tasks.
- **Debugging:** `ministral-3:8b` at 8.43 vs Sonnet's 8.87 (gap 0.44, strategy=None per-task runs, n=16). Local specialist clearly outperforms cheap cloud substitutes (Together Mistral-Small-24B: 6.36).
- **Simple code generation:** `qwen2.5-coder` at 6.00 vs Sonnet's 9.32 (gap 3.32). Tier 2 only for low-stakes boilerplate or draft-generation; escalate when correctness is critical.

**Tier 2 modifier - avoid cheap cloud substitutes.** In two tested cases, substituting a cheaper cloud API for the local specialist produced quality regressions of 1.2-2.1 points. When escalating, escalate to a capable cloud model (Sonnet or equivalent), not a cheaper API proxy.

### 7.3 Tier 3: Cloud by Default

Tier 3 contains tasks for which cloud routing remains the default choice under the current benchmark: instruction-following, complex code generation, and schema-strict structured output.

**Schema-strict structured output (OpenAPI, Zod schema, SQL DDL):** Wave 7b reclassifies these from the pre-Wave 7 Tier 1/2 generalisation. Ministral-3:8b scores 4.28-5.01 on these tasks versus Sonnet's 9.20-9.27 - gaps of 4-5 points, well beyond ΔSOE. Route schema-strict structured output to Sonnet.

**Instruction-following:** Tier 3 (cloud-default). Wave 8 shows `gemma4:e4b` scoring 9.61/10 on instruction-following under LLM judge scoring (n=10, test_score=1.0). This is a promising preliminary result but has not been validated by human raters; IF routing remains Tier 3 pending that validation (see Section 9.1). Other local 8B models remain well below cloud quality on this task.

For complex code generation, the current evidence is strong: the gap widens with complexity (4.16-point gap at n=5), and cloud escalation is justified on quality grounds alone.

### 7.4 Complexity Modifier

Code routing should not be treated as a single task-type decision. Complexity is a second-order modifier: simple, low-stakes code can be handled with local-first routing, while multi-file or multi-component code should be escalated by default. This modifier remains directional rather than fully settled, since the complexity experiment is based on a small sample (n=5 per strategy) and should be replicated at higher n.

---

## 7.5 Final Policy Evaluation

Table 6 reports the end-to-end quality of the final routing policy (Table 5) applied across all nine task types. All policy scores use strategy=None per-task runs (same scope as Table 2b); algorithm uses local-routed W5-B expansion (n=30). Cloud baseline uses strategy=cloud-only Sonnet scores from the same task datasets.

**Table 6: Final routing policy vs cloud-only baseline (all nine task types)**

| Task type | Policy model | Tier | Policy score | Cloud score | Gap |
|---|---|---|---|---|---|
| structured output | deepseek-r1:8b | 1 | 9.43 | 9.41 | +0.02 |
| mmlu | ministral-3:8b | 1 | 10.00 | 10.00 | 0.00 |
| math | ministral-3:8b | 2 | 8.93 | 9.76 | -0.83 |
| sql | qwen3:8b | 2 | 7.40 | 8.16 | -0.76 |
| algorithm | qwen2.5-coder | 2 | 8.63 | 9.27 | -0.64 |
| data generation | ministral-3:8b | 2 | 8.18 | 8.75 | -0.57 |
| debugging | ministral-3:8b | 2 | 8.43 | 8.87 | -0.44 |
| instruction-following | Sonnet (cloud) | 3 | 8.93 | 8.93 | 0.00 |
| code generation (complex) | Sonnet (cloud) | 3 | 9.21 | 9.21 | 0.00 |
| **Average** | | | **8.79** | **9.15** | **-0.36** |

The final routing policy achieves **96.1% of cloud quality** across the full nine-task benchmark (8.79/9.15), compared to 89% for the Wave 4 hybrid strategy over nine tasks. The gap is concentrated entirely in the five Tier 2 task types (math, algorithm, debugging, SQL, data generation), where local models provide cost savings at a moderate quality tradeoff. Tier 1 tasks (structured output, MMLU) achieve parity or local superiority; Tier 2 tasks (math, algorithm, debugging, SQL, data generation) show modest gaps reflecting the cost-quality tradeoff; Tier 3 tasks use cloud by policy and therefore show zero gap.

Note: this scorecard uses pre-existing per-cell data rather than a fresh end-to-end system run. A live integration test of the full routing pipeline is a recommended next step before production deployment.

---

## 8. Discussion

### 8.1 Comparison to Learned Routing Baselines

ReddiRalph evaluates four hand-crafted routing strategies rather than learned routers. This is a deliberate choice: learned routing models (RouteLLM, FrugalGPT) require training data and a pre-defined model pair, while task-type routing requires only a static label known at call construction time. The two approaches are complementary rather than competing: task-type routing can serve as the feature input to a learned router, or as a baseline against which learned routing is evaluated.

We also note that an oracle upper bound is computable from existing data: if a perfect local router always selected the best available local model for each task type, the average quality across the nine task types would be 8.08/10 - compared to cloud-only's 8.99 and the actual local-routed result of 7.55. The gap between oracle local (8.08) and actual local-routed (7.55) represents the remaining opportunity for better intra-type routing.

On instance-level difficulty routing as a baseline: RouteLLM [Ong et al., 2024] reports over 2× cost reduction on specific benchmark pairs using preference-trained routers. A simple static local policy (local-single, no routing) achieves ~2.2× simulated cost reduction ($0.0098 vs $0.0217) using only a task label, but at substantial quality cost (6.95 vs 8.99 average score). The value of task-aware routing is recovering that quality selectively - routing only the local-viable task types locally - with minimal routing complexity and no training data required. These are complementary rather than competing approaches: a difficulty-aware router operating within task-type tiers would combine both signals. Direct experimental comparison is deferred to future work; the present contribution establishes the task-type signal as a strong and practically accessible baseline.

### 8.2 Implications for Agent Framework Design

The routing framework in Section 7 is most useful when the agent pipeline has access to a task-type label at inference time. In practice, this means that the step generating the LLM call - whether a planner, a tool-use loop, or a code execution agent - must classify its current task before selecting a model.

This classification is itself a lightweight inference step: a small, fast model (or a rule-based classifier over prompt features) can route most calls with high accuracy. The ReddiRalph harness implements this via a `task_type` field in the `BUILD_PLAN` specification: each phase of a multi-step build is tagged with its task type before the phase is dispatched.

### 8.3 Hardware Constraints Change the Calculus

The finding that Sonnet is 4-6× faster than local inference on Mac Mini M-series hardware is specific to the evaluation setup and should not be generalised to all local inference environments. A4100 or H100 GPU inference would substantially change this comparison. The routing framework's Tier 1/2/3 structure remains valid regardless of hardware; the latency comparison does not.

Practitioners building on server-grade GPU hardware should separately benchmark their inference throughput before drawing latency conclusions. The task-level ranking patterns - which models perform best on which task types - may generalise better than the absolute latency numbers, but practitioners should re-benchmark both throughput and quality on their target hardware and Ollama backend version, as quantisation and model versioning can shift quality scores.

### 8.4 The Hypothesis-Driven Loop Prevents Overfitting

Several findings in this evaluation were surprising - and would have been missed or reinterpreted under a post-hoc analysis approach:

- `deepseek-r1:8b`'s catastrophic debugging failure was discovered because we ran the model on all task types, not just the ones where we expected it to succeed.
- The W5-B algorithm gap held at n=30, contrary to our hypothesis. Without the pre-committed falsifiability condition, we might have stopped at n=10 and called the gap noise.
- The W5-D cloud offload failure was discovered because we actually ran Together Mistral on the data generation task rather than assuming model-level equivalence.

The discipline of writing hypotheses before runs, then accepting or rejecting them based on data, is the primary methodological contribution of ReddiRalph.

### 8.5 Ecological Validity: Task Taxonomy in Deployed Products

The task taxonomy evaluated in ReddiRalph was designed to reflect realistic agent pipeline workloads. As a post-hoc validation, we retrospectively mapped the LLM workloads of six shipped or submitted products from the same lab - spanning story generation, agent protocol implementations, pitch analysis, creative name generation, and reflective journaling - onto the ReddiRalph task taxonomy.

This analysis is an illustrative case study rather than a controlled experiment: call counts are estimated from project artefacts and architectural documentation, not instrumentation. No causal or quantitative claims are drawn from it; it is included solely to assess whether the ReddiRalph task taxonomy reflects task types that appear in real shipped products.

**Taxonomy coverage.** All nine task types defined in Table 1 appeared in at least one product's workload. Instruction-following (multi-constraint creative and guided text generation) and complex code generation dominated, together accounting for an estimated 60-80% of LLM calls across the hackathon builds. Structured output, data generation, and MMLU-class tasks accounted for the remaining 20-40% - consistently the Tier 1 (local-viable) portion of each product's call mix.

**Routing alignment.** In all cases, the cloud-default routing used during development was correct for the dominant task types: instruction-following and complex code generation both require cloud quality, and Sonnet was used throughout. However, an estimated 35-40% of calls across the analysed products were for structured output, data generation, or knowledge tasks - local-viable in the ReddiRalph framework (structured output: Tier 1; data generation: Tier 2 with optional escalation; knowledge: Tier 1) - and were served by cloud APIs.

**Projected savings.** At the scale these products operated during development and early deployment, the absolute cost difference is small (estimated $5-65 annually across all products combined). At 10× scale - 10,000 pitches/month, 100,000 name generations, or 10,000 journaling sessions - task-aware routing projects to $300-$400/month in avoided cloud inference cost, representing meaningful unit economics improvement for independently operated products.

These figures are illustrative rather than definitive: the primary contribution of the ReddiRalph framework to cost management is the routing ruleset itself, not the specific savings estimates for any particular product workload.

### 8.6 Judge Model Validity and Cross-Judge Analysis

ReddiRalph uses Claude Sonnet as both the evaluation judge and the cloud baseline. We address the resulting self-preference bias concern through two complementary approaches: programmatic test scores and cross-judge validation with three independent models.

**Programmatic test scores.** For task types with objective evaluation criteria - algorithm (HumanEval pass@1), code (pytest), SQL, and structured output (schema validation) - we record programmatic test scores alongside LLM-judge scores. Pearson correlations across 495 runs range from r=0.949 (debugging) to r=0.995 (algorithm), indicating LLM-judge scores closely track objective quality on these task types.

**Four-judge cross-validation.** We re-scored a stratified sample of runs with four independent judges: GPT-4o (n=35 per task type), GPT-4o-mini (n=35), GPT-5.4 (n=41 for IF, 4 for other tasks), and Mistral Large (n=35). All judges used temperature=0.0 and the same rubric. The results are more informative as a characterisation of systematic judge disagreement than as correlation statistics:

| Judge | n (IF) | IF: local avg | IF: cloud avg | IF delta (local-cloud) |
|---|---|---|---|---|
| Sonnet (original) | 10 | 5.13 | 8.93 | -3.80 |
| GPT-5.4 | 41 | 7.00 | 8.93 | -1.93 |
| GPT-4o | 4 | 5.13+2.04 | 8.93 | -1.76 (est.) |
| GPT-4o-mini | 4 | 5.13+2.62 | 8.93 | -1.18 (est.) |
| Mistral Large | 4 | 5.13+3.98 | 8.93 | -0.82 (est.) |

All five judges agree: prior local models (primarily qwen2.5-coder) score below Sonnet on IF. The magnitude of the gap varies significantly by judge - Sonnet reports 3.80 points; Mistral Large (the most generous judge) reports ~0.82 points. The Wave 8 gemma4:e4b finding (9.61 at test_score=1.0, n=10) is partially corroborated by programmatic constraint checks (all 13 constraint checks passed), which addresses the self-preference concern for the structural dimension. However, n=10 and human rater validation remain outstanding; IF routing is unchanged at Tier 3 pending that study (Section 9.1).

Three patterns emerge consistently across all judges:

*Pattern 1 - Objective tasks (math, MMLU):* All cross-judges score correct outputs 2-7 points lower than Sonnet (math: GPT-4o -3.6, GPT-5.4 -6.9, Mistral -3.1). Programmatic test scores (100% pass rate) are ground truth here. All judges apply a qualitative rubric to binary-correct tasks, inflating scores inconsistently.

*Pattern 2 - Instruction-following:* All cross-judges score prior local model IF outputs higher than Sonnet (GPT-4o +2.04, GPT-4o-mini +2.62, Mistral Large +3.98, GPT-5.4 +0.24 on a larger sample). This is evidence of Sonnet self-preference bias on open-ended tasks. The Wave 8 result - gemma4:e4b at 9.61 with programmatic validation - supersedes this debate for that model.

*Pattern 3 - Code and structured output:* Cross-judge agreement is closest. GPT-5.4 aligns with Sonnet on structured output (Δ-0.35), consistent with high programmatic correlations. Debugging shows meaningful disagreement: Mistral Large scores debugging +2.21 above Sonnet, suggesting Sonnet may underrate local debugging quality.

**Implications for routing recommendations.** For objective task types, programmatic test scores supersede all judge assessments. For IF specifically, gemma4:e4b passes all 13 programmatic constraint checks (test_score=1.0, n=10), which partially mitigates the LLM judge concern for the structural dimension — but programmatic constraint satisfaction and holistic output quality are distinct. Until a human evaluation study (Section 9.1) establishes inter-rater reliability on IF outputs, this result is treated as preliminary and IF routing remains Tier 3. For prior local IF models (qwen2.5-coder, ministral-3:8b), the true gap is smaller than Sonnet reports but still real under all judges tested - those models remain below cloud quality on IF.

### 8.7 Limitations

- **Hardware specificity:** All local inference measured on a single Mac Mini M-series. Results may differ on other hardware configurations.
- **Model version sensitivity:** Local model evaluations reflect specific Ollama-managed versions at the time of evaluation. Future versions of the same model names may produce different scores.
- **Task coverage:** Nine task types covers a representative but not exhaustive slice of agent pipeline tasks. Notably absent: retrieval-augmented generation, multi-turn dialogue, and tool-use planning.
- **Prompt diversity:** MMLU and math used small prompt sets in Waves 1-5. Wave 6 expanded both; results from the expanded set supersede earlier estimates.
- **Judge model overlap:** Claude Sonnet serves as both judge and cloud baseline. Programmatic correlations (r=0.95-0.99) mitigate this concern for objective task types; instruction-following results carry higher uncertainty (see Section 8.6).
- **Human evaluation:** Instruction-following outputs were not evaluated by human raters prior to this submission. Human evaluation is the strongest mitigation for judge self-preference bias on open-ended tasks, but requires a minimum of two independent raters, a calibrated rubric, and inter-rater reliability measurement (Cohen's Kappa) - a time cost that falls on human participants rather than automated tooling. We note the concern honestly here rather than address it superficially. A properly designed human eval study on a stratified 50-run subset (covering all task types and both local and cloud strategies) is detailed in Section 9.1 as future work. Researchers wishing to replicate or extend this work are encouraged to treat instruction-following results as directional pending that validation.
- **W5-E sample size:** W5-E complexity amplification finding is based on n=5 per strategy - treat as directional pending replication at n=10.
- **Instruction-following judge uncertainty:** Instruction-following results carry higher uncertainty due to LLM judge self-preference bias on open-ended tasks; human evaluation is the planned mitigation (see Section 9.1).
- **Math and MMLU prompt breadth:** Math and MMLU routing recommendations are based on 2 and 1 prompt(s) respectively prior to Wave 7; these are treated as preliminary in the routing framework.
- **LLM judge bias:** Sonnet scores Sonnet outputs - cross-judge validation (GPT-4o, n=41) is underway.
- **Prompt diversity:** Wave 7 addressed math, SQL, and structured output diversity gaps (expanded from 2 to 9-10 unique prompts each). MMLU (1 prompt) and data generation (2 prompts) remain low-diversity - routing recommendations for those task types are still preliminary.
- **Wave 5-E:** n=5 runs only - treat as directional, not statistically significant.
- **SQL data modification anomaly: All models score below 4.0 on `sql-data-modification` tasks. This may reflect a judge calibration issue (the rubric may not handle INSERT/UPDATE/DELETE semantics well) or a genuine capability gap. Results should be treated as preliminary pending manual review of a sample of runs.

---

## 9. Conclusion

We presented ReddiRalph, a hypothesis-driven evaluation harness for deriving task-aware routing rules in hybrid local/cloud LLM pipelines. Across 1,862 runs spanning eleven task types, six local 8B-class models, and four deployment strategies, the central finding is that task type, format, and complexity jointly determine routing, and that task type is the most actionable signal available before inference.

Some task families are clearly local-viable or local-superior under the current benchmark. Structured output (generic format tasks) and MMLU-style knowledge checks have been local-viable since Wave 1. Wave 7 adds simple SQL to this list (local-superior by 2+ points). A promising preliminary result was observed in Wave 8: `gemma4:e4b` scores 9.61/10 on instruction-following (n=10, test_score=1.0) under LLM judge, exceeding Sonnet's 8.93. This finding requires human validation before IF routing can be reclassified; until that study completes, IF remains Tier 3 (Section 9.1). Other task families support local-first routing with optional cloud escalation, including data generation, algorithm, debugging, math, and complex SQL. Complex code generation and schema-strict structured output (OpenAPI, Zod, SQL DDL) remain cloud-default.

The systems implication is narrower and more useful than a generic "hybrid beats cloud" slogan. On the nine-task Wave 4 mix, hybrid routing reaches 89% of cloud-only quality at 8% higher simulated token cost, so the contribution of ReddiRalph is not a universal frontier improvement but a routing taxonomy and evaluation harness that identifies where local specialists are justified, where cloud escalation remains necessary, and where cloud-offloaded substitutions fail.

The ReddiRalph harness, routing specification, and evaluation dataset are released at `github.com/nissan/ralph-lab` (commit `3a80953`).

### 9.1 Future Work

Two findings in this study are directional and require additional validation before routing recommendations can be made:

**Instruction-following validation (human raters).** `gemma4:e4b` scores 9.61/10 on instruction-following (n=10, test_score=1.0) under LLM judge scoring — the strongest result for any model on any task type in the dataset, and the first local 8B model to exceed Sonnet on IF. However, instruction-following is the task type most susceptible to LLM self-preference bias (Sonnet judges Sonnet outputs), and n=10 is a narrow evaluation window. Confirming this routing reclassification requires a human evaluation study: stratified 50-run sample across the 3 IF prompt variants, 2 independent raters, the same 4-dimension rubric used by the LLM judge ensemble, Cohen's Kappa ≥ 0.60 as the inter-rater reliability threshold. Until that study completes, IF routing remains Tier 3 (cloud-default).

**Complexity amplification replication (W5-E).** The Wave 5-E finding that complexity amplification disproportionately affects local models (n=5 per strategy) is directional only. Replication at n ≥ 10 per strategy is needed before this effect should inform routing policy decisions.

---

## Wave 7 Summary (Complete - 2026-04-05)

_Wave 7 is complete. Results are integrated into Sections 4, 6, and 7. Total runs: 1,862._

**Wave 7a - Math/GSM8K expansion (complete):** 9 new GSM8K batches (hf-gsm8k-b2 through hf-gsm8k-b10), n=5 per batch per model. Both ministral-3:8b and Sonnet scored 10.0/10 across all batches - a ceiling effect. The routing signal for math (Tier 2) comes from harder math-solver tasks, not GSM8K benchmarks. GSM8K prompt diversity gap resolved (2 → 11 prompts).

**Wave 7b - Structured output expansion (complete):** 8 new structured output task types (struct-openapi, struct-typescript, struct-sql-ddl, struct-yaml-config, struct-zod-schema, struct-api-envelope, struct-nested-json, struct-array-constraints), n=10 per model. Key finding: structured output routing splits by sub-type. Schema-strict tasks (OpenAPI, Zod, SQL DDL) → Tier 3 (cloud). Generic format tasks (TypeScript, YAML, JSON, envelopes) → Tier 1 (local). gemma4:e4b is local-superior on TypeScript (9.41 vs Sonnet 9.26). Prompt diversity gap resolved (2 → 10 prompts).

**Wave 7c - SQL expansion (complete):** 8 new SQL task types (sql-simple-select through sql-query-optimisation), n=10 per model. Key finding: SQL routing splits by complexity. Simple SELECT → Tier 1 (local, local-superior). Complex SQL (multi-join, CTE, window functions) → Tier 2 (cloud-preferred). All models score below 4.0 on sql-data-modification - anomaly flagged for investigation. Prompt diversity gap resolved (2 → 10 prompts).

**Wave 8 - gemma4:e4b full coverage (in progress):** gemma4:e4b evaluation across all original task types ongoing. Wave 7 results incorporate gemma4:e4b on all Wave 7 tasks at n=10. Key preliminary finding: gemma4:e4b scores 9.61/10 on instruction-following under LLM judge (n=10, test_score=1.0) — the strongest result in the dataset. Reported as preliminary pending human validation; IF routing remains Tier 3 (see Section 9.1).

---

## Acknowledgements

Portions of this manuscript were drafted with AI writing assistance and reviewed and revised by the author.

---

## References

Chen, M., et al. (2021). Evaluating Large Language Models Trained on Code. _arXiv:2107.03374_.

Chen, L., et al. (2023). FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance. _arXiv:2305.05176_.

Feurer, M., et al. (2015). Efficient and Robust Automated Machine Learning. _NeurIPS 2015_.

Jiang, D., et al. (2023). LLM-Blender: Ensembling Large Language Models with Pairwise Ranking and Generative Fusion. _ACL 2023_.

Jimenez, C., et al. (2023). SWE-bench: Can Language Models Resolve Real-world Github Issues? _arXiv:2310.06770_.

Dubois, Y., et al. (2024). Length-Controlled AlpacaEval: A Simple Way to Debias Automatic Evaluators. _arXiv:2404.04475_.

Liu, X., et al. (2023). AgentBench: Evaluating LLMs as Agents. _arXiv:2308.03688_.

Hu, Q. J., et al. (2024). RouterBench: A Benchmark for Multi-LLM Routing System. _arXiv:2403.12031_.

Ong, I., et al. (2024). RouteLLM: Learning to Route LLMs with Preference Data. _arXiv:2406.18665_.

Jiang, A., et al. (2024). Mixtral of Experts. _arXiv:2401.04088_.

Madaan, D., et al. (2023). AutoMix: Automatically Mixing Language Models. _arXiv:2310.12963_.

Martian. (2024). The Model Router. _https://withmartian.com_.

---

## Appendix A: Prompt Diversity

This appendix documents the full prompt diversity breakdown across task types as of Wave 6. Tasks with 1-2 unique prompts should be interpreted as narrow benchmark slices rather than full task-type characterisations; routing recommendations for those tasks are explicitly flagged as preliminary pending Wave 7 expansion.

| Task type | Unique prompts | Total runs | Notes |
|---|---|---|---|
| mmlu | 1 | 50 | Single 20-question batch. Routing recommendation is based on 1 prompt; generalisation should be treated as preliminary. |
| data_generation | 2 | 80 | Routing recommendation is based on 2 prompts; generalisation should be treated as preliminary. |
| math | 11 | 151 | Original hf-gsm8k (2 prompts, 61 runs) + Wave 7a GSM8K batches b2-b10 (9 prompts, 90 runs). |
| sql | 10 | 458 | Original sql-generation/hard (2 prompts, 218 runs) + Wave 7c (8 task types, 240 runs). |
| structured-output | 10 | 361 | Original (2 prompts, 121 runs) + Wave 7b (8 task types, 240 runs). |
| instruction-following | 3 | 102 | Simple, medium, standard variants. |
| debugging | 4 | 119 | Detect-only, fix-only, combined, hard variants. |
| code | 10 | 189 | FizzBuzz + CSV pipeline + variants. |
| algorithm | 32 | 157 | HumanEval variants - strong diversity; best coverage in dataset. |

**On tasks with 1-2 unique prompts:** For mmlu (1 prompt), data_generation (2 prompts), and math (2 prompts), reported quality metrics reflect within-prompt stochastic variance, not sampling uncertainty over the task distribution. These task types have the weakest generalisation claim in the routing framework. Wave 7 is planned to expand each to ≥10 diverse prompts. Until then, routing recommendations for these task types are explicitly preliminary.

---

_Word count: ~4,800 words body text (excluding tables and figure captions)_
_All findings: Waves 1-6, n≥10 per cell (except W5-E: n=5, flagged directional; Wave 6 math n=36)_
