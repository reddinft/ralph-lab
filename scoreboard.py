#!/usr/bin/env python3
"""
Ralph Lab Scoreboard — SQLite-backed leaderboard CLI.
Usage:
  python scoreboard.py show                     # full leaderboard
  python scoreboard.py show --task fizzbuzz     # one task
  python scoreboard.py model qwen3:8b           # all runs for a model
  python scoreboard.py predictions              # prediction accuracy
  python scoreboard.py record <run_dir>         # record a judge result
"""

import argparse
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "scores.db"


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT UNIQUE,
            task TEXT,
            task_type TEXT,
            model TEXT,
            iterations INTEGER,
            completed BOOLEAN,
            total_score REAL,
            test_score REAL,
            llm_judge_score REAL,
            correctness REAL,
            completeness REAL,
            code_quality REAL,
            robustness REAL,
            reasoning TEXT,
            predicted_winner TEXT,
            prediction_correct BOOLEAN,
            run_dir TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Add new columns to existing DB if upgrading
    for col_sql in [
        "ALTER TABLE runs ADD COLUMN test_score REAL",
        "ALTER TABLE runs ADD COLUMN llm_judge_score REAL",
        "ALTER TABLE runs ADD COLUMN response_time_ms INTEGER",
        "ALTER TABLE runs ADD COLUMN tokens_in INTEGER",
        "ALTER TABLE runs ADD COLUMN tokens_out INTEGER",
        "ALTER TABLE runs ADD COLUMN simulated_cost_usd REAL",
        "ALTER TABLE runs ADD COLUMN strategy TEXT",
    ]:
        try:
            conn.execute(col_sql)
        except Exception:
            pass
    conn.commit()
    conn.close()


def record_run(run_dir: str, predicted_winner: str = None, task_type: str = "code", task_override: str = None):
    """Load judge_result.json from run_dir and record in scoreboard."""
    run_path = Path(run_dir)

    judge_path = run_path / "judge_result.json"
    if not judge_path.exists():
        print(f"ERROR: No judge_result.json found in {run_dir}", file=sys.stderr)
        sys.exit(1)

    result = json.loads(judge_path.read_text())

    # Load meta for run_id
    meta_path = run_path / "meta.json"
    meta = {}
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())

    run_id = run_path.name  # timestamp-based directory name
    model = result.get("model") or meta.get("model", "unknown")
    # task_override wins > meta.task > run_dir parent name
    task = task_override or meta.get("task") or run_path.parent.parent.name
    iterations = result.get("iterations") or meta.get("iterations", 0)
    completed = result.get("completed") if result.get("completed") is not None else meta.get("completed", False)

    dims = result.get("dimensions", {})
    total_score = result.get("total_score", 0)
    test_score = result.get("test_score")
    llm_judge_score = result.get("llm_judge_score", total_score)
    correctness = dims.get("correctness", 0)
    completeness = dims.get("completeness", 0)
    code_quality = dims.get("code_quality", 0)
    robustness = dims.get("robustness", 0)
    reasoning = result.get("reasoning", "")

    # Wave 4 metrics from meta.json
    response_time_ms = meta.get("response_time_ms")
    tokens_in = meta.get("tokens_in")
    tokens_out = meta.get("tokens_out")
    simulated_cost_usd = meta.get("simulated_cost_usd")
    strategy = meta.get("strategy") or task_type  # fallback for older runs

    # Check prediction accuracy
    prediction_correct = None
    if predicted_winner:
        # Will be updated after all models run
        prediction_correct = None

    init_db()
    conn = get_db()
    try:
        conn.execute("""
            INSERT OR REPLACE INTO runs
            (run_id, task, task_type, model, iterations, completed,
             total_score, test_score, llm_judge_score,
             correctness, completeness, code_quality, robustness,
             reasoning, predicted_winner, prediction_correct, run_dir,
             response_time_ms, tokens_in, tokens_out, simulated_cost_usd, strategy)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            run_id, task, task_type, model, iterations, completed,
            total_score, test_score, llm_judge_score,
            correctness, completeness, code_quality, robustness,
            reasoning, predicted_winner, prediction_correct, str(run_path),
            response_time_ms, tokens_in, tokens_out, simulated_cost_usd, strategy
        ))
        conn.commit()
        cost_str = f" | cost=${simulated_cost_usd:.5f}" if simulated_cost_usd is not None else ""
        time_str = f" | {response_time_ms}ms" if response_time_ms is not None else ""
        print(f"✅ Recorded run {run_id}: {model} on {task} → score {total_score:.1f}/10{time_str}{cost_str}")
    finally:
        conn.close()


def show_leaderboard(task: str = None):
    """Pretty-print the leaderboard."""
    init_db()
    conn = get_db()

    if task:
        rows = conn.execute("""
            SELECT model, task, total_score, test_score, llm_judge_score,
                   correctness, completeness,
                   code_quality, robustness, iterations, completed, run_id, created_at
            FROM runs
            WHERE task = ?
            ORDER BY total_score DESC
        """, (task,)).fetchall()
        title = f"Leaderboard — Task: {task}"
    else:
        rows = conn.execute("""
            SELECT model,
                   COUNT(*) as runs,
                   AVG(total_score) as avg_score,
                   MAX(total_score) as best_score,
                   AVG(iterations) as avg_iters,
                   SUM(CASE WHEN completed=1 THEN 1 ELSE 0 END) as completions
            FROM runs
            GROUP BY model
            ORDER BY avg_score DESC
        """).fetchall()
        title = "Leaderboard — All Models"

    conn.close()

    print(f"\n{'='*70}")
    print(f"  🏆 {title}")
    print(f"{'='*70}")

    if not rows:
        print("  No runs recorded yet.")
        print(f"{'='*70}\n")
        return

    if task:
        print(f"  {'Model':<30} {'Score':>6} {'Test%':>6} {'LLM':>6} {'Corr':>6} {'Comp':>6} {'Qual':>6} {'Rob':>6} {'Iters':>6}")
        print(f"  {'-'*78}")
        for r in rows:
            status = "✅" if r["completed"] else "⏱️"
            ts = r["test_score"]
            test_str = f"{ts:.0%}" if ts is not None else "  N/A"
            llm = r["llm_judge_score"] if r["llm_judge_score"] is not None else r["total_score"]
            print(f"  {r['model']:<30} {r['total_score']:>5.1f} {test_str:>6} {llm:>6.1f} "
                  f"{r['correctness']:>6.1f} {r['completeness']:>6.1f} "
                  f"{r['code_quality']:>6.1f} {r['robustness']:>6.1f} "
                  f"{r['iterations']:>5} {status}")
    else:
        print(f"  {'Model':<30} {'Runs':>5} {'Avg':>6} {'Best':>6} {'Compl':>6} {'AvgIt':>6}")
        print(f"  {'-'*60}")
        for r in rows:
            print(f"  {r['model']:<30} {r['runs']:>5} {r['avg_score']:>5.1f} "
                  f"{r['best_score']:>6.1f} {r['completions']:>5}/{r['runs']:<1} "
                  f"{r['avg_iters']:>5.1f}")

    print(f"{'='*70}\n")


def show_model_runs(model: str):
    """Show all runs for a specific model."""
    init_db()
    conn = get_db()
    rows = conn.execute("""
        SELECT task, total_score, iterations, completed, created_at, reasoning
        FROM runs
        WHERE model = ?
        ORDER BY created_at DESC
    """, (model,)).fetchall()
    conn.close()

    print(f"\n{'='*70}")
    print(f"  Runs for model: {model}")
    print(f"{'='*70}")

    if not rows:
        print(f"  No runs found for {model}")
    else:
        for r in rows:
            status = "✅" if r["completed"] else "❌"
            print(f"  {status} {r['task']:<25} score={r['total_score']:.1f}  "
                  f"iters={r['iterations']}  {r['created_at']}")
            if r["reasoning"]:
                print(f"     → {r['reasoning'][:100]}")

    print(f"{'='*70}\n")


def show_strategy_scorecard(task: str = None):
    """Four-frontier scorecard: quality + speed + cost + completion per strategy."""
    init_db()
    conn = get_db()

    where = "WHERE strategy IS NOT NULL AND response_time_ms IS NOT NULL"
    params = []
    if task:
        where += " AND task_type = ?"
        params.append(task)

    rows = conn.execute(f"""
        SELECT strategy,
               COUNT(*) as runs,
               ROUND(AVG(llm_judge_score), 2) as avg_quality,
               ROUND(AVG(response_time_ms), 0) as avg_time_ms,
               ROUND(AVG(simulated_cost_usd) * 1000, 4) as avg_cost_millicents,
               ROUND(100.0 * SUM(CASE WHEN completed=1 THEN 1 ELSE 0 END) / COUNT(*), 1) as completion_pct
        FROM runs
        {where}
        GROUP BY strategy
        ORDER BY avg_quality DESC
    """, params).fetchall()
    conn.close()

    title = f"Strategy Scorecard{' — ' + task if task else ' — All Tasks'}"
    print(f"\n{'='*80}")
    print(f"  🎯 {title}")
    print(f"{'='*80}")
    print(f"  {'Strategy':<20} {'Runs':>5} {'Quality':>8} {'Avg ms':>8} {'Cost $':>10} {'Done%':>7}")
    print(f"  {'-'*65}")

    if not rows:
        print("  No strategy runs recorded yet. Run Wave 4 first.")
    else:
        for r in rows:
            cost_usd = (r["avg_cost_millicents"] or 0) / 1000
            print(f"  {r['strategy']:<20} {r['runs']:>5} {r['avg_quality']:>8.2f} "
                  f"{int(r['avg_time_ms'] or 0):>8,} ${cost_usd:>9.5f} {r['completion_pct']:>6.1f}%")

    print(f"\n  Cost simulated at Sonnet rates ($3/M input, $15/M output) — apples-to-apples across all strategies.")
    print(f"{'='*80}\n")


def show_predictions():
    """Show prediction accuracy by model."""
    init_db()
    conn = get_db()
    rows = conn.execute("""
        SELECT predicted_winner,
               COUNT(*) as predictions,
               SUM(CASE WHEN prediction_correct=1 THEN 1 ELSE 0 END) as correct
        FROM runs
        WHERE predicted_winner IS NOT NULL
        GROUP BY predicted_winner
        ORDER BY correct DESC
    """).fetchall()
    conn.close()

    print(f"\n{'='*70}")
    print(f"  🎯 Prediction Accuracy")
    print(f"{'='*70}")

    if not rows:
        print("  No predictions recorded yet.")
    else:
        print(f"  {'Model':<30} {'Predictions':>12} {'Correct':>8} {'Accuracy':>9}")
        print(f"  {'-'*60}")
        for r in rows:
            accuracy = (r["correct"] / r["predictions"] * 100) if r["predictions"] > 0 else 0
            print(f"  {r['predicted_winner']:<30} {r['predictions']:>12} {r['correct']:>8} {accuracy:>8.0f}%")

    print(f"{'='*70}\n")


def main():
    parser = argparse.ArgumentParser(description="Ralph Lab Scoreboard")
    subparsers = parser.add_subparsers(dest="command")

    # show command
    show_parser = subparsers.add_parser("show", help="Show leaderboard")
    show_parser.add_argument("--task", help="Filter by task name")

    # model command
    model_parser = subparsers.add_parser("model", help="Show runs for a model")
    model_parser.add_argument("model_name", help="Model name")

    # predictions command
    subparsers.add_parser("predictions", help="Show prediction accuracy")

    # record command
    record_parser = subparsers.add_parser("record", help="Record a judge result")
    record_parser.add_argument("run_dir", help="Path to run directory with judge_result.json")
    record_parser.add_argument("--predicted-winner", help="Which model was predicted to win")
    record_parser.add_argument("--task-type", default="code", help="Task type (code|reasoning|creative)")
    record_parser.add_argument("--task", dest="task_override", default=None, help="Override task name (use run_dir task name if not set)")

    # strategy command
    strategy_parser = subparsers.add_parser("strategy", help="Four-frontier strategy scorecard")
    strategy_parser.add_argument("--task", help="Filter by task type")

    args = parser.parse_args()

    if args.command == "show":
        show_leaderboard(task=args.task)
    elif args.command == "model":
        show_model_runs(args.model_name)
    elif args.command == "predictions":
        show_predictions()
    elif args.command == "record":
        record_run(args.run_dir, args.predicted_winner, args.task_type, getattr(args, "task_override", None))
    elif args.command == "strategy":
        show_strategy_scorecard(task=getattr(args, "task", None))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
