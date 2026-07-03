#!/usr/bin/env python3
"""
Programmatic Correlation Analysis — Ralph Lab
Correlates test_score (programmatic pass rate) with total_score (LLM judge 0–10)
by task_type. Reports Pearson r and interprets alignment for research paper bias section.
"""

import sqlite3
import math
import statistics
from datetime import datetime

DB_PATH = "/Users/loki/projects/ralph-lab/scores.db"
OUT_PATH = "/Users/loki/projects/ralph-lab/docs/PROGRAMMATIC-CORRELATION.md"


def pearson_r(xs, ys):
    """Compute Pearson correlation coefficient for two lists."""
    n = len(xs)
    if n < 2:
        return float("nan")
    mean_x = statistics.mean(xs)
    mean_y = statistics.mean(ys)
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mean_x) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - mean_y) ** 2 for y in ys))
    if den_x == 0 or den_y == 0:
        return float("nan")
    return num / (den_x * den_y)


def verdict(r):
    if math.isnan(r):
        return "insufficient data"
    if r >= 0.85:
        return "strong validation"
    if r >= 0.70:
        return "moderate"
    return "diverge—investigate"


def paper_note(r):
    if math.isnan(r):
        return "Insufficient data to draw conclusions."
    if r >= 0.75:
        return "LLM judge corroborated by programmatic testing — bias concern mitigated for this task type."
    if r < 0.70:
        return "Programmatic and LLM scores diverge — treat with additional caution."
    # 0.70 <= r < 0.75
    return "Moderate alignment — LLM judge partially corroborated; interpret with care."


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Pull all qualifying rows
    cur.execute("""
        SELECT task_type, test_score, total_score
        FROM runs
        WHERE test_score > 0 AND total_score > 0
        ORDER BY task_type
    """)
    rows = cur.fetchall()
    conn.close()

    # Group by task_type
    groups = {}
    for task_type, ts, js in rows:
        groups.setdefault(task_type, {"test": [], "judge": []})
        groups[task_type]["test"].append(ts)
        groups[task_type]["judge"].append(js)

    # Compute per-group stats
    results = []
    all_test, all_judge = [], []
    for task_type in sorted(groups):
        xs = groups[task_type]["test"]
        ys = groups[task_type]["judge"]
        r = pearson_r(xs, ys)
        n = len(xs)
        mean_test = statistics.mean(xs)
        mean_judge = statistics.mean(ys)
        mean_delta = mean_judge - mean_test  # expected to be large (scale difference)
        results.append({
            "task_type": task_type,
            "n": n,
            "r": r,
            "mean_test": mean_test,
            "mean_judge": mean_judge,
            "mean_delta": mean_delta,
            "verdict": verdict(r),
        })
        all_test.extend(xs)
        all_judge.extend(ys)

    overall_r = pearson_r(all_test, all_judge)

    # --- STDOUT TABLE ---
    header = f"{'Task Type':<22} {'n':>5} {'Pearson r':>10} {'Mean Test':>10} {'Mean Judge':>11} {'Mean Δ':>9}  Verdict"
    sep = "-" * len(header)
    print()
    print("Ralph Lab — Programmatic vs LLM Judge Correlation")
    print(sep)
    print(header)
    print(sep)
    for row in results:
        r_str = f"{row['r']:.4f}" if not math.isnan(row['r']) else "  N/A "
        print(
            f"{row['task_type']:<22} {row['n']:>5} {r_str:>10} "
            f"{row['mean_test']:>10.4f} {row['mean_judge']:>11.4f} "
            f"{row['mean_delta']:>9.4f}  {row['verdict']}"
        )
    print(sep)
    overall_r_str = f"{overall_r:.4f}" if not math.isnan(overall_r) else "N/A"
    print(f"{'OVERALL':<22} {len(all_test):>5} {overall_r_str:>10}")
    print()
    print(f"Note: test_score is a 0–1 pass rate; total_score is 0–10.")
    print(f"Mean Δ is expected to be large due to scale difference.")
    print(f"Pearson r is scale-invariant — this is the key signal.")
    print()

    # --- MARKDOWN OUTPUT ---
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    md_rows = []
    for row in results:
        r_str = f"{row['r']:.4f}" if not math.isnan(row['r']) else "N/A"
        md_rows.append(
            f"| {row['task_type']:<22} | {row['n']:>4} | {r_str:>9} "
            f"| {row['mean_test']:>9.4f} | {row['mean_judge']:>10.4f} | {row['verdict']} |"
        )

    # Build per-task paper notes
    paper_notes = []
    for row in results:
        note = paper_note(row['r'])
        r_str = f"{row['r']:.4f}" if not math.isnan(row['r']) else "N/A"
        paper_notes.append(f"- **{row['task_type']}** (r={r_str}): {note}")

    overall_note = paper_note(overall_r)
    overall_r_str = f"{overall_r:.4f}" if not math.isnan(overall_r) else "N/A"

    md = f"""# Programmatic Correlation Analysis

_Generated: {now}_

## Overview

This document correlates `test_score` (programmatic pass rate, 0–1) with `total_score`
(LLM judge composite score, 0–10) across all qualifying runs in `scores.db`.

**Key insight:** `test_score` and `total_score` are on different scales, so the raw delta
is expected to be large. What matters is the **Pearson r** — a scale-invariant measure
of how well the two rankings align.

- **n = {len(all_test)}** runs with both test_score > 0 and total_score > 0
- **Overall Pearson r = {overall_r_str}** across all task types

---

## Correlation Table

| Task Type              |    n | Pearson r | Mean Test | Mean Judge | Verdict |
|:-----------------------|-----:|----------:|----------:|-----------:|:--------|
{chr(10).join(md_rows)}
| **OVERALL**            | {len(all_test):>4} | **{overall_r_str}** |           |            | {verdict(overall_r)} |

> **Note:** `Mean Test` is a 0–1 pass rate; `Mean Judge` is a 0–10 LLM score.
> Mean delta is structurally large due to scale — Pearson r is scale-invariant and is the key metric.

---

## What This Means for the Paper

**Overall alignment (r = {overall_r_str}):** {overall_note}

### Per task type:

{chr(10).join(paper_notes)}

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
"""

    with open(OUT_PATH, "w") as f:
        f.write(md)

    print(f"✅ Markdown written to: {OUT_PATH}")


if __name__ == "__main__":
    main()
