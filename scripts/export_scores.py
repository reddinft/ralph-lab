#!/usr/bin/env python3
"""
Export scores.db to JSON for reproducibility / paper data release.

Usage:
  python scripts/export_scores.py                    # exports to data/scores_export.json
  python scripts/export_scores.py --output my.json
"""
import argparse
import json
import sqlite3
from pathlib import Path

RALPH_DIR = Path(__file__).parent.parent
DB_PATH = RALPH_DIR / "scores.db"


def export(output_path: Path):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    # All runs with key fields (strip run_dir for privacy/portability)
    rows = conn.execute("""
        SELECT
            run_id, task, task_type, model, strategy,
            iterations, completed,
            llm_judge_score, total_score, test_score,
            correctness, completeness, code_quality, robustness,
            response_time_ms, tokens_in, tokens_out, simulated_cost_usd,
            created_at
        FROM runs
        WHERE llm_judge_score IS NOT NULL
        ORDER BY created_at, task, model
    """).fetchall()

    data = {
        "meta": {
            "description": "Ralph Lab evaluation scores — task-aware LLM routing study",
            "paper": "Task-Aware Model Routing for Cost-Efficient LLM Agent Pipelines",
            "total_runs": len(rows),
            "cost_note": "simulated_cost_usd priced at Sonnet rates ($3/M in, $15/M out) for all models",
            "judge_model": "claude-sonnet-4-6",
            "rubric_dimensions": ["correctness (40%)", "completeness (20%)", "code_quality (20%)", "robustness (20%)"],
        },
        "runs": [dict(r) for r in rows],
    }

    output_path.parent.mkdir(exist_ok=True)
    output_path.write_text(json.dumps(data, indent=2, default=str))
    print(f"Exported {len(rows)} runs → {output_path}")

    # Also print summary
    conn2 = sqlite3.connect(DB_PATH)
    cur = conn2.cursor()
    cur.execute("SELECT task_type, COUNT(*), ROUND(AVG(llm_judge_score),2) FROM runs WHERE llm_judge_score IS NOT NULL GROUP BY task_type ORDER BY task_type")
    print("\nSummary by task type:")
    for r in cur.fetchall():
        print(f"  {r[0]:25} n={r[1]:4}  avg={r[2]}")
    conn.close()
    conn2.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/scores_export.json")
    args = parser.parse_args()
    export(RALPH_DIR / args.output)


if __name__ == "__main__":
    main()
