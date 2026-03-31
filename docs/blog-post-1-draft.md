---
title: "The model that wins at JSON fails at debugging"
subtitle: "An 8.55-point swing in one model, and what it means for how you route LLM calls"
date: 2026-03-31
tags: [llm, agents, routing, local-models, evaluation]
status: draft
---

We ran the same model on two tasks.

On the first — generating a JSON object that conforms to a strict schema — it scored **9.38 out of 10**. Near-perfect. Better than Claude Sonnet (9.41).

On the second — finding and fixing a bug in a Python function — it scored **0.83 out of 10**. A consistent, catastrophic failure.

Same model. Same hardware. Different task. **8.55-point swing.**

The model is `deepseek-r1:8b`, a local 8B reasoning model that uses chain-of-thought tokens before generating its answer. And this result — replicated across 10+ runs on each task — is the clearest argument we've found for why task-aware routing matters in LLM agent pipelines.

---

## Why it happens

deepseek-r1 reasons explicitly. Before generating output, it thinks out loud in `<think>` tags — working through the problem, considering edge cases, checking its own logic.

For schema generation, this is an asset. The model methodically walks through each required field, its type, its constraints. The output arrives cleanly structured because the reasoning process mirrors the structure of the task.

For debugging, this is a liability. When asked to identify and fix a bug, deepseek-r1 generates paragraphs of analysis — often correctly diagnosing the problem — and then fails to produce a clean, runnable corrected function. The output format (verbose reasoning interleaved with partial code) scores poorly on every dimension of the rubric: the function is incomplete, the variable names from the reasoning bleed into the output, and the fix is buried in explanation.

The same architectural feature — explicit reasoning tokens — helps in one context and actively hurts in another.

---

## The broader pattern

This isn't a deepseek-r1 edge case. It's a pattern we see across all five local models we tested.

**qwen3:8b** leads on SQL generation (7.51 avg, a 1.94-point lead over every other local model) and holds up well on algorithms. It's weak on instruction-following (5.70), where its general reasoning strength doesn't transfer to multi-constraint text generation.

**ministral-3:8b** is the best local model for debugging (7.76) and data generation (8.18). It scores mediocre on SQL (5.60), which qwen3:8b dominates.

**granite4:tiny-h** — the smallest model at 4.2GB — scores 9.95 on MMLU-style knowledge questions. It can barely do code.

No single model is a generalist that you'd want handling all your agent tasks. Task type is the signal, and the routing table looks nothing like what you'd guess from a marketing overview.

---

## What this means if you're building agents

Most agent pipelines today use one model for everything. You pick GPT-4 or Sonnet or a local model, and every tool call, every code generation step, every structured extraction goes through the same endpoint.

This works well when your tasks are uniform. It's expensive when you're routing JSON schema generation to a cloud model that costs $15/M output tokens when a free local model does the job equally well. And it quietly fails when you're routing debugging to a reasoning model that produces the right analysis but can't write a clean fix.

Our evaluation found that local 8B models match or approach cloud quality on three task types out of nine:

- **Structured output** (deepseek-r1:8b): 9.38 vs Sonnet's 9.41 — effectively tied
- **MMLU / knowledge** (any local model): 9.72 avg — cloud escalation is pure waste  
- **SQL generation** (qwen3:8b): 7.51 vs Sonnet's 8.16 — 0.65pt gap, acceptable for most uses

For these tasks, routing to a local model eliminates the API call entirely. At scale, that's not a minor optimisation.

For two task types, cloud is genuinely necessary:

- **Instruction-following**: best local model scores 5.95. Sonnet scores 8.93. No local model we tested crosses the 6.0 pass threshold. This is a hard rule.
- **Complex code generation**: the gap is 4.16 points on realistic multi-file tasks. Local models satisfy the spec but miss the robustness, error handling, and edge case coverage that makes code production-ready.

---

## The surprise: local models aren't faster

A finding we didn't expect: routing to local doesn't save latency. On Mac Mini M-series hardware, Claude Sonnet averages **14.8 seconds** per task. Our local 8B models average **87 seconds**.

Sonnet is 4.5× faster.

This inverts the conventional argument for local inference. "Local is faster, cloud is smarter" turns out to be neither — cloud is both faster AND smarter on most tasks. Local inference is a **cost play**, not a latency play. The economics only work if you're running enough volume that the per-token cost saving outweighs the engineering overhead of running local inference, or if your data can't leave your hardware.

---

## How we measured this

We built [Ralph Lab](https://github.com/reddinft/ralph-lab) — a lightweight evaluation harness that runs tasks through models in an autonomous loop (the model writes files, signals completion with `TASK_COMPLETE`), then scores the output with an LLM judge using a four-dimension rubric (correctness 40%, completeness 20%, code quality 20%, robustness 20%).

Everything runs on a Mac Mini. Tasks live in markdown files. Scores go into SQLite. Reproducible, local, cheap.

The dataset now has 1,063 runs across 9 task types, 5 local models + Sonnet, and 4 deployment strategies. The data and code are open-sourced.

**→ [reddinft/ralph-lab on GitHub](https://github.com/reddinft/ralph-lab)**

---

## The routing table

Here's what the data recommends:

| Task | Route to | Why |
|---|---|---|
| JSON schema / structured output | local `deepseek-r1:8b` | 0.03pt gap vs Sonnet — no reason to pay for cloud |
| MMLU / knowledge | local (any model) | 9.7+ avg — cloud is pure waste |
| SQL generation | local `qwen3:8b` | Strong specialist advantage, 0.65pt gap acceptable |
| Data generation | local `ministral-3:8b` | 8.18 avg, Sonnet 8.75 — 0.57pt gap |
| Debugging | local `ministral-3:8b` or Sonnet | 1.11pt gap; escalate if quality-critical |
| Algorithm problems | local `qwen2.5-coder` | 0.64pt gap — CI confirms gap is real but moderate |
| Instruction-following | **cloud (Sonnet)** | Hard rule — no local model passes 6.0 |
| Complex code | **cloud (Sonnet)** | 4.16pt gap on realistic code tasks |

The full routing spec and experiment data are in the repo.

---

*Ralph Lab is a running experiment. Wave 6 is planned: more task types, tighter confidence intervals on the ambiguous cells, and a comparison of Together.ai vs Fireworks vs local for the hybrid strategy. Follow along at [reddinft/ralph-lab](https://github.com/reddinft/ralph-lab).*
