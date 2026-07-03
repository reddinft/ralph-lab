# Dataset Freeze — 2026-04-10

**Generated:** 2026-04-10T07:37:00Z  
**DB:** `scores.db`  
**Purpose:** Single source of truth for all paper numbers.  
If the paper states a figure, it must match the corresponding table here.  

---

## Strategy Comparison (Wave 4 mix — main results table)

**SQL:**
```sql
SELECT strategy,
       ROUND(AVG(llm_judge_score), 4) AS avg_quality,
       ROUND(AVG(simulated_cost_usd), 6) AS avg_cost,
       COUNT(*) AS n
FROM runs
WHERE llm_judge_score IS NOT NULL
GROUP BY strategy
ORDER BY avg_quality DESC;
```

**Results (8 rows):**

| strategy      | avg_quality | avg_cost | n   |
| ------------- | ----------- | -------- | --- |
| hybrid-w5a    | 8.79        | 0.020811 | 10  |
| cloud-only    | 8.5754      | 0.021472 | 297 |
| hybrid-routed | 7.7957      | 0.022358 | 70  |
| local-routed  | 7.4198      | 0.028656 | 663 |
| local-single  | 6.812       | 0.011433 | 75  |
| NULL          | 6.3493      | NULL     | 682 |
| math          | 0.0         | NULL     | 1   |
| code          | 0.0         | NULL     | 1   |

---

## Structured-Output Results by Model

**SQL:**
```sql
SELECT model,
       task_type,
       COUNT(*) AS n,
       ROUND(AVG(llm_judge_score), 4) AS avg_score,
       ROUND(MIN(llm_judge_score), 4) AS min_score,
       ROUND(MAX(llm_judge_score), 4) AS max_score
FROM runs
WHERE task_type IN ('struct', 'structured_output', 'structured-output')
  AND llm_judge_score IS NOT NULL
GROUP BY model, task_type
ORDER BY avg_score DESC;
```

**Results (9 rows):**

| model                            | task_type         | n  | avg_score | min_score | max_score |
| -------------------------------- | ----------------- | -- | --------- | --------- | --------- |
| together/deepseek-ai/DeepSeek-R1 | structured-output | 10 | 9.35      | 9.2       | 9.5       |
| claude-sonnet-4-6                | structured-output | 79 | 9.2823    | 8.8       | 9.8       |
| deepseek-r1:8b                   | structured-output | 20 | 9.245     | 8.5       | 9.5       |
| gemma4:e4b                       | structured-output | 80 | 8.615     | 5.5       | 9.5       |
| qwen2.5-coder:latest             | structured-output | 26 | 8.6       | 6.8       | 9.5       |
| qwen3:8b                         | structured-output | 16 | 8.5313    | 7.2       | 9.5       |
| qwen3:1.7b                       | structured-output | 10 | 8.04      | 7.8       | 8.2       |
| ministral-3:8b                   | structured-output | 83 | 7.0904    | 0.0       | 9.8       |
| granite4:tiny-h                  | structured-output | 16 | 2.675     | 0.0       | 7.2       |

---

## Per-Model Per-Task Summary (all task types)

**SQL:**
```sql
SELECT model,
       task_type,
       COUNT(*) AS n,
       ROUND(AVG(llm_judge_score), 4) AS avg
FROM runs
WHERE llm_judge_score IS NOT NULL
GROUP BY model, task_type
ORDER BY task_type, avg DESC;
```

**Results (76 rows):**

| model                                              | task_type             | n  | avg    |
| -------------------------------------------------- | --------------------- | -- | ------ |
| claude-sonnet-4-6                                  | algorithm             | 20 | 9.28   |
| granite4:tiny-h                                    | algorithm             | 1  | 8.2    |
| qwen2.5-coder:latest                               | algorithm             | 70 | 8.1443 |
| gemma4:e4b                                         | algorithm             | 10 | 7.9    |
| qwen3:8b                                           | algorithm             | 32 | 5.5125 |
| deepseek-r1:8b                                     | algorithm             | 2  | 5.5    |
| qwen3:1.7b                                         | algorithm             | 1  | 5.5    |
| ministral-3:8b                                     | algorithm             | 39 | 5.1026 |
| claude-sonnet-4-6                                  | code                  | 50 | 9.158  |
| gemma4:e4b                                         | code                  | 70 | 7.7357 |
| ministral-3:8b                                     | code                  | 58 | 7.2948 |
| qwen2.5-coder:latest                               | code                  | 63 | 6.8159 |
| deepseek-r1:8b                                     | code                  | 15 | 6.4267 |
| qwen3:8b                                           | code                  | 23 | 6.3087 |
| granite4:tiny-h                                    | code                  | 16 | 5.7938 |
| qwen2.5:latest                                     | code                  | 12 | 5.3333 |
| qwen3:1.7b                                         | code                  | 17 | 4.5941 |
| qwen3:4b                                           | code                  | 5  | 0.2    |
| claude-sonnet-4-6                                  | data_generation       | 10 | 8.75   |
| ministral-3:8b                                     | data_generation       | 10 | 8.18   |
| qwen2.5-coder:latest                               | data_generation       | 10 | 8.06   |
| qwen3:8b                                           | data_generation       | 10 | 8.04   |
| qwen3:1.7b                                         | data_generation       | 10 | 7.34   |
| together/mistralai/Mistral-Small-24B-Instruct-2501 | data_generation       | 10 | 6.84   |
| deepseek-r1:8b                                     | data_generation       | 10 | 5.52   |
| granite4:tiny-h                                    | data_generation       | 10 | 4.98   |
| claude-sonnet-4-6                                  | debugging             | 30 | 8.86   |
| ministral-3:8b                                     | debugging             | 34 | 7.5118 |
| qwen3:8b                                           | debugging             | 16 | 7.275  |
| qwen2.5-coder:latest                               | debugging             | 36 | 6.8389 |
| granite4:tiny-h                                    | debugging             | 4  | 6.6    |
| together/mistralai/Mistral-Small-24B-Instruct-2501 | debugging             | 10 | 6.36   |
| gemma4:e4b                                         | debugging             | 20 | 5.17   |
| qwen3:1.7b                                         | debugging             | 4  | 1.375  |
| deepseek-r1:8b                                     | debugging             | 3  | 0.8333 |
| gemma4:e4b                                         | instruction-following | 10 | 9.02   |
| claude-sonnet-4-6                                  | instruction-following | 20 | 8.935  |
| qwen2.5-coder:latest                               | instruction-following | 34 | 5.9    |
| qwen3:8b                                           | instruction-following | 15 | 5.56   |
| qwen3:1.7b                                         | instruction-following | 17 | 5.4176 |
| ministral-3:8b                                     | instruction-following | 19 | 4.7737 |
| deepseek-r1:8b                                     | instruction-following | 3  | 3.9333 |
| granite4:tiny-h                                    | instruction-following | 2  | 3.9    |
| claude-sonnet-4-6                                  | math                  | 19 | 9.3895 |
| ministral-3:8b                                     | math                  | 16 | 8.6    |
| gemma4:e4b                                         | math                  | 10 | 8.5    |
| granite4:tiny-h                                    | math                  | 6  | 7.55   |
| deepseek-r1:8b                                     | math                  | 7  | 6.8286 |
| qwen2.5-coder:latest                               | math                  | 6  | 6.7    |
| qwen3:8b                                           | math                  | 6  | 6.4167 |
| unknown                                            | math                  | 1  | 0.0    |
| claude-sonnet-4-6                                  | mmlu                  | 5  | 10.0   |
| gemma4:e4b                                         | mmlu                  | 10 | 10.0   |
| ministral-3:8b                                     | mmlu                  | 10 | 10.0   |
| granite4:tiny-h                                    | mmlu                  | 10 | 9.95   |
| deepseek-r1:8b                                     | mmlu                  | 10 | 9.87   |
| qwen3:8b                                           | mmlu                  | 10 | 9.8    |
| qwen2.5-coder:latest                               | mmlu                  | 10 | 9.0    |
| qwen3:8b                                           | sql                   | 49 | 7.4306 |
| claude-sonnet-4-6                                  | sql                   | 94 | 7.233  |
| granite4:tiny-h                                    | sql                   | 29 | 6.3759 |
| ministral-3:8b                                     | sql                   | 99 | 6.3202 |
| gemma4:e4b                                         | sql                   | 90 | 6.2956 |
| qwen2.5-coder:latest                               | sql                   | 39 | 5.8077 |
| deepseek-r1:8b                                     | sql                   | 29 | 5.6172 |
| qwen3:1.7b                                         | sql                   | 30 | 5.1633 |
| qwen2.5:latest                                     | sql                   | 3  | 4.0333 |
| together/deepseek-ai/DeepSeek-R1                   | structured-output     | 10 | 9.35   |
| claude-sonnet-4-6                                  | structured-output     | 79 | 9.2823 |
| deepseek-r1:8b                                     | structured-output     | 20 | 9.245  |
| gemma4:e4b                                         | structured-output     | 80 | 8.615  |
| qwen2.5-coder:latest                               | structured-output     | 26 | 8.6    |
| qwen3:8b                                           | structured-output     | 16 | 8.5313 |
| qwen3:1.7b                                         | structured-output     | 10 | 8.04   |
| ministral-3:8b                                     | structured-output     | 83 | 7.0904 |
| granite4:tiny-h                                    | structured-output     | 16 | 2.675  |

---

## Cost Comparison by Strategy

**SQL:**
```sql
SELECT strategy,
       ROUND(AVG(simulated_cost_usd), 6) AS avg_cost_usd,
       COUNT(*) AS n
FROM runs
WHERE simulated_cost_usd IS NOT NULL
GROUP BY strategy
ORDER BY avg_cost_usd ASC;
```

**Results (5 rows):**

| strategy      | avg_cost_usd | n   |
| ------------- | ------------ | --- |
| local-single  | 0.011433     | 75  |
| cloud-only    | 0.01962      | 342 |
| hybrid-w5a    | 0.020811     | 10  |
| hybrid-routed | 0.022358     | 70  |
| local-routed  | 0.027328     | 709 |

---

## Math Task — Model Averages (for Tier 2 verification)

**SQL:**
```sql
SELECT model,
       COUNT(*) AS n,
       ROUND(AVG(llm_judge_score), 4) AS avg_score
FROM runs
WHERE task_type = 'math'
  AND llm_judge_score IS NOT NULL
GROUP BY model
ORDER BY avg_score DESC;
```

**Results (8 rows):**

| model                | n  | avg_score |
| -------------------- | -- | --------- |
| claude-sonnet-4-6    | 19 | 9.3895    |
| ministral-3:8b       | 16 | 8.6       |
| gemma4:e4b           | 10 | 8.5       |
| granite4:tiny-h      | 6  | 7.55      |
| deepseek-r1:8b       | 7  | 6.8286    |
| qwen2.5-coder:latest | 6  | 6.7       |
| qwen3:8b             | 6  | 6.4167    |
| unknown              | 1  | 0.0       |

---

## Structured-Output Raw (deepseek-r1:8b vs Sonnet — primary claim)

**SQL:**
```sql
SELECT model,
       task_type,
       COUNT(*) AS n,
       ROUND(AVG(llm_judge_score), 4) AS avg_score
FROM runs
WHERE task_type = 'structured-output'
  AND model IN ('deepseek-r1:8b', 'claude-sonnet-4-6')
  AND llm_judge_score IS NOT NULL
GROUP BY model, task_type
ORDER BY avg_score DESC;
```

**Results (2 rows):**

| model             | task_type         | n  | avg_score |
| ----------------- | ----------------- | -- | --------- |
| claude-sonnet-4-6 | structured-output | 79 | 9.2823    |
| deepseek-r1:8b    | structured-output | 20 | 9.245     |

---

## Total Run Count and Date Range

**SQL:**
```sql
SELECT COUNT(*) AS total_runs,
       MIN(created_at) AS earliest,
       MAX(created_at) AS latest,
       COUNT(DISTINCT model) AS models,
       COUNT(DISTINCT task_type) AS task_types
FROM runs;
```

**Results (1 rows):**

| total_runs | earliest            | latest              | models | task_types |
| ---------- | ------------------- | ------------------- | ------ | ---------- |
| 1893       | 2026-03-22 02:07:06 | 2026-04-04 23:28:49 | 13     | 9          |
