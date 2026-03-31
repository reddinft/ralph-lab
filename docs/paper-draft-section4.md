# Section 4 — Per-Task Model Analysis
_Paper: "Task-Aware Model Routing for Cost-Efficient LLM Agent Pipelines"_
_Draft: 2026-03-31 — first prose pass_

---

## 4. Per-Task Model Analysis

A central claim of this work is that task type is the primary determinant of which model should be selected for a given inference call. To establish this empirically, we evaluated five local 8B-class models — qwen2.5-coder, qwen3:8b, ministral-3:8b, deepseek-r1:8b, and granite4:tiny-h — alongside the Claude Sonnet cloud baseline across nine task types, accumulating a minimum of ten runs per model-task pair before reporting results.

The results reveal a pattern that is consistent, surprising in its extremity, and consequential for system design: the same model that dominates one task type can catastrophically fail on another. No single local model provides a uniformly acceptable routing choice.

### 4.1 Structured Output: Local Reaches Cloud Quality

On strict schema-compliance tasks — generating JSON conforming to a precise specification — `deepseek-r1:8b` achieves an average score of 9.38/10, within 0.03 points of the Sonnet baseline (9.41). This is the strongest result for any local model across any task type in our evaluation.

The mechanism appears related to deepseek-r1's chain-of-thought architecture: explicit reasoning tokens allow the model to methodically walk through schema requirements before generating output, reducing the "hallucinated field" failure mode that affects instruction-following models on structured tasks. For production systems where strict JSON output is required — API response generation, config file construction, form data population — `deepseek-r1:8b` is a viable substitute for a cloud API call at roughly 4–5× lower per-token cost.

**Routing implication:** Route `structured_json` tasks to `deepseek-r1:8b` locally. A 0.03pt quality difference does not justify cloud API overhead.

### 4.2 The deepseek-r1 Paradox: 8.55 Points of Swing

The same model that excels at structured output collapses on debugging tasks, scoring an average of 0.83/10 across bug detection and repair runs — a swing of 8.55 points from its structured output performance. This is the starkest single finding in the dataset.

The failure mode is consistent across runs: deepseek-r1:8b generates extensive chain-of-thought reasoning about the buggy code, often correctly identifies that something is wrong, but fails to produce a clean, executable corrected function. Its output format — verbose reasoning interleaved with partial code — is ill-suited to the Ralph harness's rubric, which evaluates whether a complete, runnable fixed function is produced.

This illustrates a general principle: reasoning tokens are not universally beneficial. For tasks requiring concise, structured output (schema generation), they help. For tasks requiring decisive diagnosis and targeted repair (debugging), they become a liability.

**Routing implication:** Explicitly exclude `deepseek-r1:8b` from any debugging, bug repair, or code review routing path.

### 4.3 SQL: qwen3:8b's 1.94-Point Lead

SQL generation shows the clearest specialist advantage in the dataset. `qwen3:8b` achieves 7.51 average on `sql-generation-hard` (multi-join, window functions, subqueries), with a 1.94-point margin over the second-best local model (qwen2.5-coder at 5.57). At n=29, this gap has statistical weight.

The `sql-generation-hard` task includes queries that require reasoning about table relationships and result ordering — tasks where qwen3's general reasoning capability appears to transfer. qwen2.5-coder's code-specialised training appears to underweight relational database semantics relative to procedural code patterns.

**Routing implication:** Route all SQL tasks — generation and repair — to `qwen3:8b`. The 1.94pt specialist advantage is the largest local-model differentiation in the dataset.

### 4.4 Debugging: The Cloud Gap

Debugging (combined bug detection and repair) is the task type with the largest gap between local best and cloud baseline. `ministral-3:8b` leads local models at 7.76/10, but Claude Sonnet scores 8.87 — a 1.11-point gap that widens to 2.51 points when using cloud-offloaded substitutes (Together.ai Mistral-Small-24B scored 6.36 in Wave 5's W5-A experiment).

Local `ministral-3:8b` outperforms `qwen2.5-coder` (7.57) by 0.19 points — a real but narrow advantage. The cloud gap is more significant. For production systems where debugging quality directly affects code correctness and downstream security, the 1.11-point gap toward Sonnet is a meaningful argument for cloud escalation.

**Routing implication:** In a cost-agnostic system, route debugging to Sonnet. In a cost-constrained system, route to `ministral-3:8b` locally (not cloud-offloaded substitutes — they underperform the local specialist).

### 4.5 Instruction-Following: The Local Ceiling

Instruction-following — generating text that satisfies multiple simultaneous constraints (word count, format, topic, tone) — surfaces a hard ceiling for all local models tested. No local model exceeds 6.01/10. The best performer, `qwen2.5-coder`, achieves 5.95 at n=14 — below the 6.0 pass threshold defined in our rubric.

Claude Sonnet scores 8.93, a 2.98-point gap from the local ceiling. This is the largest sustained quality gap between local and cloud for any task type in the evaluation.

The failure modes are consistent: local models satisfy some constraints while silently ignoring others, particularly when constraints interact (e.g., "write a haiku about networking that includes the word 'latency' and uses only monosyllabic words in the first line"). Sonnet demonstrates stronger constraint-tracking across multi-step generations.

**Routing implication:** Always route `instruction_following` to a cloud model. No 8B-class local model tested approaches acceptable quality on this task type. This is a hard rule, not a cost-optimisation choice.

### 4.6 MMLU: Local Is Sufficient

In contrast to instruction-following, general knowledge tasks (MMLU-style multi-choice questions) show minimal gaps between local and cloud models. All five local models score between 9.0 and 10.0 at n=10, with `ministral-3:8b` achieving a perfect 10.0 average and even `granite4:tiny-h` scoring 9.95.

This result is consistent with the broader LLM literature: factual recall and multiple-choice reasoning are well-served by instruction-tuned models of modest scale, particularly when questions are drawn from common knowledge domains. For agent pipelines that use MMLU-class tasks as routing signals or capability checks, cloud escalation is unnecessary.

**Routing implication:** Route `mmlu` and general knowledge tasks to any local model. `granite4:tiny-h` (the smallest model tested) achieves 9.95 — cloud escalation wastes budget here.

### 4.7 Code Generation: Complexity Amplifies the Gap

Code generation shows a task-complexity dependency not captured by a single task-type label. On a simple code task (fizzbuzz: a two-function implementation with CLI and pytest), qwen2.5-coder achieves 6.00/10 versus Sonnet's 9.32 — a 3.32-point gap. On a complex code task (csv-pipeline: a five-function data processing module with validation, aggregation, CLI, type annotations, and 12+ pytest cases), the same model drops to 4.84 versus Sonnet's 9.00 — a 4.16-point gap.

Sonnet is robust to increasing complexity (9.32 → 9.00, −0.32 pts). qwen2.5-coder degrades significantly (6.00 → 4.84, −1.16 pts). The quality gap widens by 25% from simple to complex code tasks.

This finding suggests that task type alone is insufficient for routing decisions on code tasks — task complexity is a second-order routing signal. A heuristic based on solution length estimation or deliverable count (number of files, number of required functions) could approximate this signal at routing time.

**Routing implication:** For simple, well-defined code tasks (≤2 files, ≤5 functions), local models are viable. For complex, multi-file code tasks requiring significant design reasoning, route to cloud.

### 4.8 Summary Table

**Table 2: Per-task routing recommendations (local models only)**

| Task type | Recommended local model | Avg score (local) | Avg score (Sonnet) | Gap | Route to cloud? |
|---|---|---|---|---|---|
| Structured output | deepseek-r1:8b | 9.38 | 9.41 | 0.03 | No |
| MMLU / knowledge | any (granite4 viable) | 9.72 | — | — | No |
| Algorithm | qwen2.5-coder | 8.63 | 9.27 | 0.64 | Optional |
| SQL | qwen3:8b | 7.51 | 8.16 | 0.65 | Optional |
| Debugging | ministral-3:8b | 7.76 | 8.87 | 1.11 | Recommended |
| Data generation | ministral-3:8b | 8.18 | 8.75 | 0.57 | No |
| Code (simple) | qwen2.5-coder | 6.00 | 9.32 | 3.32 | Recommended |
| Code (complex) | qwen2.5-coder | 4.84 | 9.00 | 4.16 | Yes |
| Instruction-following | qwen2.5-coder | 5.95 | 8.93 | 2.98 | **Yes (hard rule)** |

*Gap = Sonnet score minus best local model score. "Route to cloud?" reflects quality-first recommendation; cost constraints may shift the decision for optional cases.*
