# Ralph Lab 🧪

**An empirical evaluation harness for deriving task-aware LLM routing rules.**

Ralph Lab answers the question: *which model should handle which task type in a production agent pipeline?* Instead of benchmarking models in the abstract, it evaluates them on the specific task types your agents actually run — code generation, SQL, structured output, debugging, instruction-following, and more.

> **Paper in progress:** "Task-Aware Model Routing for Cost-Efficient LLM Agent Pipelines"  
> See [`docs/PAPER-OUTLINE.md`](docs/PAPER-OUTLINE.md) for the full structure and findings.

---

## Key Findings (500+ runs, Waves 1–5)

**No single model wins across all task types.** The right routing decision depends entirely on what you're asking.

| Task type | Best local model | Avg score | vs Sonnet |
|---|---|---|---|
| Structured output (JSON/schema) | `deepseek-r1:8b` | 9.38 | −0.03 pts |
| MMLU (knowledge) | any 8B model | 9.7+ | comparable |
| SQL generation | `qwen3:8b` | 7.51 | −0.65 pts |
| Algorithm problems | `qwen2.5-coder` | 8.63 | −0.64 pts |
| Debugging | `ministral-3:8b` | 7.76 | −1.11 pts |
| Instruction-following | `qwen2.5-coder` | 5.95 | **−2.98 pts** |
| Complex code | `qwen2.5-coder` | 4.84 | **−4.16 pts** |

**The deepseek-r1 paradox:** same model, 8.55pt swing across task types (9.38 structured output → 0.83 debugging). This is the core argument for routing.

**Local LLMs are not faster.** On Mac Mini M-series hardware, Claude Sonnet is 4.5× faster than a local 8B model (14.8s vs 87s avg). Local is a cost play, not a latency play.

**Cloud offloads need testing.** Together.ai Mistral-Small-24B scored 6.84 on data generation vs local ministral-3:8b at 8.18. Cheaper API ≠ equivalent quality.

---

## Architecture

```
ralph.py          — Autonomous loop runner (task → model → file output → TASK_COMPLETE)
judge.py          — LLM-as-judge scoring (Sonnet evaluates 0–10 across 4 dimensions)
scoreboard.py     — SQLite scoreboard (record, query, strategy comparison)
run_strategy.py   — Wave 4+ strategy runner (cloud-only / local-single / local-routed / hybrid-routed)
charts/generate.py — Publication-ready chart generator (8 chart types)
```

### The Loop → Judge → Scoreboard cycle

```
tasks/<name>/PROMPT.md
        │
        ▼
    ralph.py ──── model (local Ollama or cloud API)
        │
        ▼
  runs/<task>/<model>/<timestamp>/
        │  fizzbuzz.py, test_fizzbuzz.py, ...
        │
        ▼
    judge.py ──── Claude Sonnet (judge)
        │
        ▼
  judge_result.json  (score 0–10, dimensions, reasoning)
        │
        ▼
  scoreboard.py record → scores.db
```

---

## Quick Start

```bash
# Requirements
pip install requests anthropic matplotlib pandas numpy

# Ollama running locally
ollama pull qwen2.5-coder:latest

# Run a task
python ralph.py tasks/fizzbuzz --model qwen2.5-coder:latest --max-iter 5

# Judge the output
python judge.py runs/fizzbuzz/qwen2.5-coder_latest/<timestamp>/ --rubric code --task fizzbuzz

# Record to scoreboard
python scoreboard.py record runs/fizzbuzz/qwen2.5-coder_latest/<timestamp>/

# View leaderboard
python scoreboard.py show
```

### Run a strategy experiment (Wave 4+ style)

```bash
# 10 runs of cloud-only vs local on SQL
python run_strategy.py --strategy cloud-only --task sql_complex --runs 10
python run_strategy.py --strategy local-routed --task sql_complex --runs 10

# Compare
python scoreboard.py strategy --task sql
```

---

## Task Types

| Task type | Directory | What it tests |
|---|---|---|
| `code_generation` | `tasks/fizzbuzz` | Multi-file code with CLI + pytest |
| `code_complex` | `tasks/code-complex` | CSV pipeline, type annotations, 12+ tests |
| `algorithm` | `tasks/algorithmic-hard` | 4 medium-hard algorithm problems |
| `sql_complex` | `tasks/sql-generation-hard` | Multi-join SQL with edge cases |
| `structured_json` | `tasks/json-schema` | Strict JSON schema enforcement |
| `debugging` | `tasks/bug-finding-hard` | Bug detection + repair, mixed |
| `instruction_following` | `tasks/instruction-following` | Multi-constraint text generation |
| `data_generation` | `tasks/json-transform` | JSON transformation pipeline |
| `math_algorithmic` | `tasks/math-solver` | Math word problems |
| `mmlu` | `tasks/hf-mmlu` | Mixed multi-choice knowledge |

---

## Models Evaluated

| Model | Size | Best at |
|---|---|---|
| `qwen2.5-coder:latest` | 4.7GB | Code generation, algorithm, instruction-following |
| `qwen3:8b` | 5.2GB | SQL (+1.94pt lead), reasoning |
| `ministral-3:8b` | 6.0GB | Debugging (7.76), data generation (8.18) |
| `deepseek-r1:8b` | 5.2GB | Structured output (9.38) — collapses on debugging |
| `granite4:tiny-h` | 4.2GB | Floor model, boilerplate, fast |
| `claude-sonnet-4-6` | API | Cloud baseline and judge |

> ⚠️ Do not use `qwen3:4b` — scored 0.20 avg, retired.

---

## Deployment Strategies (Wave 4)

Four strategies evaluated across 6 task types, n=10 per cell:

| Strategy | Quality | Speed | Cost/1k runs* |
|---|---|---|---|
| `cloud-only` | **8.99** | **14.8s** | $21.70 |
| `local-routed` | 8.18 | 87.2s | $20.12 |
| `hybrid-routed` | 7.80 | 31.0s | $22.36 |
| `local-single` | 6.95 | 85.8s | **$9.84** |

*Cost simulated at Sonnet rates ($3/M in, $15/M out) for apples-to-apples comparison.

**Recommended:** `hybrid-routed` — routes to Sonnet only where local confidence is low (instruction-following, algorithm, math, debugging). Achieves 89% cloud quality.

See [`run_strategy.py`](run_strategy.py) for the full routing table.

---

## Scoring Rubric

All runs evaluated by Claude Sonnet on four dimensions:

| Dimension | Weight | Description |
|---|---|---|
| Correctness | 40% | Solves the stated problem correctly |
| Completeness | 20% | All required parts present |
| Code Quality | 20% | Readable, typed, idiomatic |
| Robustness | 20% | Edge cases, error handling |

**Pass threshold:** ≥ 6.0/10

---

## Docs

| File | Contents |
|---|---|
| [`docs/FINDINGS.md`](docs/FINDINGS.md) | Cumulative findings, Waves 1–5, append-only |
| [`docs/PAPER-OUTLINE.md`](docs/PAPER-OUTLINE.md) | Paper structure, abstract draft, figure map |
| [`docs/WAVE5-PLAN.md`](docs/WAVE5-PLAN.md) | Wave 5 experiment designs and results |
| [`docs/HYPOTHESIS-FRAMEWORK.md`](docs/HYPOTHESIS-FRAMEWORK.md) | How we run hypothesis-driven experiments |

---

## Requirements

- Python 3.10+
- [Ollama](https://ollama.ai) running at `http://localhost:11434`
- Anthropic API key (for judging and cloud strategy runs)
- `pip install requests anthropic matplotlib pandas numpy`

---

## Wave Cohort vs Cumulative Averages

The Wave 4 scorecard (Table 4 in the paper) reflects only runs completed **before 2026-03-31 06:00 UTC** — a cohort snapshot tied to git commit `3a80953`. This means:

- Figures in the Wave 4 scorecard are **not** cumulative averages across all waves
- Subsequent Wave 5 and Wave 6 additions change per-task and per-strategy means when computed across the full dataset
- Researchers reproducing results should pin to commit `3a80953` for Wave 4 figures

Cumulative averages across all waves (Waves 1–6) differ from Wave 4 cohort figures and are reported separately in the paper's final policy evaluation (Section 7.5).

---

## License

MIT
