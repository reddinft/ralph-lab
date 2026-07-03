# Programmatic Scoring Analysis

Compares `test_score` (programmatic / unit-test) against `total_score` (LLM judge).
Pearson *r* measures correlation between the two scoring signals per task type.

| task_type | n | r | mean_prog | mean_judge | mean_delta | interpretation |
|-----------|--:|--:|----------:|-----------:|-----------:|----------------|
| algorithm | 83 | 0.9940 | 0.6877 | 6.8224 | +6.1347 | Strong |
| code | 104 | 0.9866 | 0.6424 | 6.4909 | +5.8485 | Strong |
| debugging | 34 | 0.9488 | 0.8118 | 7.6306 | +6.8188 | Strong |
| instruction-following | 33 | 0.9685 | 0.4103 | 4.6827 | +4.2725 | Strong |
| math | 34 | 0.8750 | 0.9971 | 9.6894 | +8.6924 | Strong |
| mmlu | 10 | N/A | 1.0000 | 10.0000 | +9.0000 | Undefined |
| sql | 174 | 0.9772 | 0.6947 | 6.6899 | +5.9953 | Strong |
| structured-output | 50 | 0.9690 | 0.9842 | 9.5160 | +8.5318 | Strong |

## Interpretation key
| Symbol | Meaning |
|--------|---------|
| Strong | r ≥ 0.85 — programmatic and judge scores are highly correlated |
| Moderate | r ≥ 0.70 — good agreement, minor divergence |
| Weak | r ≥ 0.50 — some agreement but notable gaps |
| Divergent | r < 0.50 — scores measure different things for this task type |
| Insufficient data | n < 10 — too few samples for reliable correlation |

*Total qualifying runs: 522*
