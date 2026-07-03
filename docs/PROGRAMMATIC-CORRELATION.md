# Programmatic Correlation Analysis

_Generated: 2026-04-03 09:32_

## Overview

This document correlates `test_score` (programmatic pass rate, 0–1) with `total_score`
(LLM judge composite score, 0–10) across all qualifying runs in `scores.db`.

**Key insight:** `test_score` and `total_score` are on different scales, so the raw delta
is expected to be large. What matters is the **Pearson r** — a scale-invariant measure
of how well the two rankings align.

- **n = 473** runs with both test_score > 0 and total_score > 0
- **Overall Pearson r = 0.9758** across all task types

---

## Correlation Table

| Task Type              |    n | Pearson r | Mean Test | Mean Judge | Verdict |
|:-----------------------|-----:|----------:|----------:|-----------:|:--------|
| algorithm              |   69 |    0.9949 |    0.8272 |     8.1342 | strong validation |
| code                   |   81 |    0.9809 |    0.8248 |     7.9364 | strong validation |
| debugging              |   29 |    0.7276 |    0.9517 |     8.5062 | moderate |
| instruction-following  |   27 |    0.9725 |    0.5014 |     5.3085 | strong validation |
| math                   |   34 |    0.8750 |    0.9971 |     9.6894 | strong validation |
| mmlu                   |   10 |       N/A |    1.0000 |    10.0000 | insufficient data |
| sql                    |  173 |    0.9765 |    0.6987 |     6.7286 | strong validation |
| structured-output      |   50 |    0.9690 |    0.9842 |     9.5160 | strong validation |
| **OVERALL**            |  473 | **0.9758** |           |            | strong validation |

> **Note:** `Mean Test` is a 0–1 pass rate; `Mean Judge` is a 0–10 LLM score.
> Mean delta is structurally large due to scale — Pearson r is scale-invariant and is the key metric.

---

## What This Means for the Paper

**Overall alignment (r = 0.9758):** LLM judge corroborated by programmatic testing — bias concern mitigated for this task type.

### Per task type:

- **algorithm** (r=0.9949): LLM judge corroborated by programmatic testing — bias concern mitigated for this task type.
- **code** (r=0.9809): LLM judge corroborated by programmatic testing — bias concern mitigated for this task type.
- **debugging** (r=0.7276): Moderate alignment — LLM judge partially corroborated; interpret with care.
- **instruction-following** (r=0.9725): LLM judge corroborated by programmatic testing — bias concern mitigated for this task type.
- **math** (r=0.8750): LLM judge corroborated by programmatic testing — bias concern mitigated for this task type.
- **mmlu** (r=N/A): Insufficient data to draw conclusions.
- **sql** (r=0.9765): LLM judge corroborated by programmatic testing — bias concern mitigated for this task type.
- **structured-output** (r=0.9690): LLM judge corroborated by programmatic testing — bias concern mitigated for this task type.

---

## Interpretation Guide

| Pearson r | Verdict | Research implication |
|:----------|:--------|:--------------------|
| ≥ 0.85 | Strong validation | LLM judge and programmatic tests strongly agree — bias concern mitigated |
| 0.70–0.85 | Moderate | Reasonable alignment — LLM judge broadly corroborated |
| 0.70–0.75 | Moderate (caution) | Partial corroboration — interpret with care |
| < 0.70 | Diverge — investigate | LLM and programmatic measures disagree — flag in paper |

---

## Methodology

- **Data source:** `scores.db`, `runs` table
- **Filter:** `test_score > 0 AND total_score > 0`
- **Correlation:** Pearson r (standard bivariate, no rank transform)
- **Grouping:** `task_type` column
- **Script:** `scripts/programmatic_correlation.py`
