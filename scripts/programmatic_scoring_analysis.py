#!/usr/bin/env python3
"""
Programmatic Scoring Analysis — Ralph Lab
Compares test_score (programmatic) vs total_score (LLM judge) per task_type.
Outputs Pearson r and interpretation to stdout and a markdown table to docs/.
"""

import sqlite3
import math
import statistics
from pathlib import Path

DB_PATH = "/Users/loki/projects/ralph-lab/scores.db"
MD_OUT  = "/Users/loki/projects/ralph-lab/docs/programmatic_scoring_table.md"


def pearson_r(xs: list[float], ys: list[float]) -> float | None:
    """Return Pearson r for two equal-length lists. Returns None if undefined."""
    n = len(xs)
    if n < 2:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(
        sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)
    )
    if den == 0:
        return None
    return num / den


def interpret(r: float | None, n: int) -> str:
    if n < 10:
        return "Insufficient data"
    if r is None:
        return "Undefined"
    if r >= 0.85:
        return "Strong"
    if r >= 0.70:
        return "Moderate"
    if r >= 0.50:
        return "Weak"
    return "Divergent"


def main():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    cur.execute("""
        SELECT task_type, test_score, total_score
        FROM   runs
        WHERE  test_score  IS NOT NULL
          AND  total_score IS NOT NULL
          AND  completed   = 1
        ORDER  BY task_type
    """)
    rows = cur.fetchall()
    con.close()

    # Group by task_type
    groups: dict[str, tuple[list[float], list[float]]] = {}
    for task_type, test_score, total_score in rows:
        tt = task_type or "unknown"
        if tt not in groups:
            groups[tt] = ([], [])
        groups[tt][0].append(float(test_score))
        groups[tt][1].append(float(total_score))

    # Build results
    results = []
    for tt, (prog, judge) in sorted(groups.items()):
        n          = len(prog)
        r          = pearson_r(prog, judge)
        mean_prog  = statistics.mean(prog)
        mean_judge = statistics.mean(judge)
        mean_delta = mean_judge - mean_prog
        interp     = interpret(r, n)
        results.append((tt, n, r, mean_prog, mean_judge, mean_delta, interp))

    # ── Console output ──────────────────────────────────────────────────────
    hdr = f"{'task_type':<22} {'n':>4}  {'r':>7}  {'mean_prog':>10}  {'mean_judge':>11}  {'mean_delta':>11}  interpretation"
    sep = "-" * len(hdr)
    print(sep)
    print(hdr)
    print(sep)
    for tt, n, r, mp, mj, md, interp in results:
        r_str = f"{r:7.4f}" if r is not None else "    N/A"
        print(
            f"{tt:<22} {n:>4}  {r_str}  {mp:>10.4f}  {mj:>11.4f}  {md:>+11.4f}  {interp}"
        )
    print(sep)
    print(f"Total qualifying runs: {sum(r[1] for r in results)}")

    # ── Markdown output ─────────────────────────────────────────────────────
    md_lines = [
        "# Programmatic Scoring Analysis",
        "",
        "Compares `test_score` (programmatic / unit-test) against `total_score` (LLM judge).",
        "Pearson *r* measures correlation between the two scoring signals per task type.",
        "",
        "| task_type | n | r | mean_prog | mean_judge | mean_delta | interpretation |",
        "|-----------|--:|--:|----------:|-----------:|-----------:|----------------|",
    ]
    for tt, n, r, mp, mj, md, interp in results:
        r_str = f"{r:.4f}" if r is not None else "N/A"
        md_lines.append(
            f"| {tt} | {n} | {r_str} | {mp:.4f} | {mj:.4f} | {md:+.4f} | {interp} |"
        )

    md_lines += [
        "",
        "## Interpretation key",
        "| Symbol | Meaning |",
        "|--------|---------|",
        "| Strong | r ≥ 0.85 — programmatic and judge scores are highly correlated |",
        "| Moderate | r ≥ 0.70 — good agreement, minor divergence |",
        "| Weak | r ≥ 0.50 — some agreement but notable gaps |",
        "| Divergent | r < 0.50 — scores measure different things for this task type |",
        "| Insufficient data | n < 10 — too few samples for reliable correlation |",
        "",
        f"*Total qualifying runs: {sum(r[1] for r in results)}*",
    ]

    Path(MD_OUT).parent.mkdir(parents=True, exist_ok=True)
    Path(MD_OUT).write_text("\n".join(md_lines) + "\n")
    print(f"\nMarkdown saved → {MD_OUT}")


if __name__ == "__main__":
    main()
