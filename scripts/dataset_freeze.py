#!/usr/bin/env /Users/loki/.pyenv/versions/3.14.3/bin/python3
"""
dataset_freeze.py — Export canonical query results for paper tables.

Run this to regenerate DATASET-FREEZE-2026-04-10.md from the live DB.
Output becomes the single source of truth for all paper numbers.
"""
import sqlite3
import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "scores.db"
OUT_PATH = Path(__file__).parent.parent / "docs" / "DATASET-FREEZE-2026-04-10.md"

QUERIES = [
    (
        "Strategy Comparison (Wave 4 mix — main results table)",
        """
SELECT strategy,
       ROUND(AVG(llm_judge_score), 4) AS avg_quality,
       ROUND(AVG(simulated_cost_usd), 6) AS avg_cost,
       COUNT(*) AS n
FROM runs
WHERE llm_judge_score IS NOT NULL
GROUP BY strategy
ORDER BY avg_quality DESC;
""",
    ),
    (
        "Structured-Output Results by Model",
        """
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
""",
    ),
    (
        "Per-Model Per-Task Summary (all task types)",
        """
SELECT model,
       task_type,
       COUNT(*) AS n,
       ROUND(AVG(llm_judge_score), 4) AS avg
FROM runs
WHERE llm_judge_score IS NOT NULL
GROUP BY model, task_type
ORDER BY task_type, avg DESC;
""",
    ),
    (
        "Cost Comparison by Strategy",
        """
SELECT strategy,
       ROUND(AVG(simulated_cost_usd), 6) AS avg_cost_usd,
       COUNT(*) AS n
FROM runs
WHERE simulated_cost_usd IS NOT NULL
GROUP BY strategy
ORDER BY avg_cost_usd ASC;
""",
    ),
    (
        "Math Task — Model Averages (for Tier 2 verification)",
        """
SELECT model,
       COUNT(*) AS n,
       ROUND(AVG(llm_judge_score), 4) AS avg_score
FROM runs
WHERE task_type = 'math'
  AND llm_judge_score IS NOT NULL
GROUP BY model
ORDER BY avg_score DESC;
""",
    ),
    (
        "Structured-Output Raw (deepseek-r1:8b vs Sonnet — primary claim)",
        """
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
""",
    ),
    (
        "Total Run Count and Date Range",
        """
SELECT COUNT(*) AS total_runs,
       MIN(created_at) AS earliest,
       MAX(created_at) AS latest,
       COUNT(DISTINCT model) AS models,
       COUNT(DISTINCT task_type) AS task_types
FROM runs;
""",
    ),
]


def run_query(conn: sqlite3.Connection, sql: str) -> tuple[list[str], list[tuple]]:
    cur = conn.cursor()
    cur.execute(sql.strip())
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    return cols, rows


def fmt_table(cols: list[str], rows: list[tuple]) -> str:
    if not rows:
        return "_No results._\n"
    col_widths = [len(c) for c in cols]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(val) if val is not None else "NULL"))
    sep = "| " + " | ".join("-" * w for w in col_widths) + " |"
    header = "| " + " | ".join(c.ljust(col_widths[i]) for i, c in enumerate(cols)) + " |"
    lines = [header, sep]
    for row in rows:
        cells = [str(v if v is not None else "NULL").ljust(col_widths[i]) for i, v in enumerate(row)]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    conn = sqlite3.connect(DB_PATH)
    now = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    sections = []
    sections.append(f"# Dataset Freeze — 2026-04-10\n\n"
                    f"**Generated:** {now}  \n"
                    f"**DB:** `{DB_PATH.name}`  \n"
                    f"**Purpose:** Single source of truth for all paper numbers.  \n"
                    f"If the paper states a figure, it must match the corresponding table here.  \n")

    for title, sql in QUERIES:
        cols, rows = run_query(conn, sql)
        sections.append(f"## {title}\n\n**SQL:**\n```sql\n{sql.strip()}\n```\n\n**Results ({len(rows)} rows):**\n\n{fmt_table(cols, rows)}")

    conn.close()
    OUT_PATH.write_text("\n---\n\n".join(sections))
    print(f"✅ Wrote {OUT_PATH}")
    print(f"   {sum(len(r) for _, r in [run_query(sqlite3.connect(DB_PATH), q) for _, q in QUERIES])} total result rows across {len(QUERIES)} queries")


if __name__ == "__main__":
    main()
