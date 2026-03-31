#!/usr/bin/env python3
"""
Ralph Lab Prediction Layer — suggests the best model for a task type.
Usage:
  python predict.py <task_name_or_description>
  python predict.py fizzbuzz
  python predict.py "write a sorting algorithm"
"""

import argparse
import re
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).parent / "scores.db"
TASKS_DIR = Path(__file__).parent / "tasks"

# Default rankings based on known strengths (used when no history available)
DEFAULT_RANKINGS = {
    "code": ["qwen2.5-coder:latest", "qwen3:8b", "qwen2.5:latest", "deepseek-r1:8b", "qwen3:4b",
             "ministral-3:8b", "qwen3:1.7b", "granite4:tiny-h"],
    "reasoning": ["deepseek-r1:8b", "qwen3:8b", "qwen3:4b", "qwen2.5:latest", "qwen2.5-coder:latest",
                  "ministral-3:8b", "qwen3:1.7b", "granite4:tiny-h"],
    "creative": ["qwen3:8b", "qwen2.5:latest", "ministral-3:8b", "qwen3:4b", "deepseek-r1:8b",
                 "qwen2.5-coder:latest", "qwen3:1.7b", "granite4:tiny-h"],
}

CODE_KEYWORDS = re.compile(
    r"\b(python|javascript|code|script|function|class|algorithm|implement|write|parse|"
    r"sort|search|api|module|program|cli|json|sql|test|pytest|unittest|debug|fix)\b",
    re.IGNORECASE
)

REASONING_KEYWORDS = re.compile(
    r"\b(reason|explain|analyze|analyse|compare|evaluate|think|why|how|logic|proof|"
    r"math|calculate|solve|problem|decision|strategy|plan|design)\b",
    re.IGNORECASE
)

CREATIVE_KEYWORDS = re.compile(
    r"\b(story|write|creative|poem|blog|article|describe|imagine|generate|narrate|"
    r"dialogue|character|plot|essay|summarize)\b",
    re.IGNORECASE
)


def classify_task_type(description: str) -> str:
    """Classify task type from description using keyword matching."""
    code_score = len(CODE_KEYWORDS.findall(description))
    reasoning_score = len(REASONING_KEYWORDS.findall(description))
    creative_score = len(CREATIVE_KEYWORDS.findall(description))

    scores = {"code": code_score, "reasoning": reasoning_score, "creative": creative_score}
    best = max(scores, key=scores.get)

    # Default to code if tied or all zero
    if scores[best] == 0:
        return "code"
    return best


def load_task_description(task_name: str) -> str:
    """Try to load task description from PROMPT.md."""
    prompt_path = TASKS_DIR / task_name / "PROMPT.md"
    if prompt_path.exists():
        return prompt_path.read_text()
    return task_name


def get_historical_scores(task_type: str) -> list[dict]:
    """Get historical average scores per model for a task type."""
    if not DB_PATH.exists():
        return []

    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT model,
                   AVG(total_score) as avg_score,
                   COUNT(*) as run_count
            FROM runs
            WHERE task_type = ?
            GROUP BY model
            ORDER BY avg_score DESC
        """, (task_type,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        return []


def predict_winner(task_description: str, task_type: str = None) -> dict:
    """
    Predict the best model for a task.
    Returns: {"model": "qwen2.5-coder:latest", "confidence": 0.82, "basis": "3 prior code tasks",
              "task_type": "code"}
    """
    # Classify task type if not provided
    if not task_type:
        task_type = classify_task_type(task_description)

    # Look up historical scores
    history = get_historical_scores(task_type)

    if history and len(history) > 0:
        best = history[0]
        run_count = best["run_count"]
        avg_score = best["avg_score"]

        # Confidence based on number of data points and score margin
        if len(history) > 1:
            score_gap = avg_score - history[1]["avg_score"]
            confidence = min(0.95, 0.5 + (run_count * 0.05) + (score_gap * 0.1))
        else:
            confidence = min(0.7, 0.4 + run_count * 0.05)

        return {
            "model": best["model"],
            "confidence": round(confidence, 2),
            "basis": f"{run_count} prior {task_type} task(s), avg score {avg_score:.1f}/10",
            "task_type": task_type,
            "source": "history",
        }
    else:
        # Use default rankings
        defaults = DEFAULT_RANKINGS.get(task_type, DEFAULT_RANKINGS["code"])
        return {
            "model": defaults[0],
            "confidence": 0.0,
            "basis": f"No historical data — defaulting to known {task_type} strengths",
            "task_type": task_type,
            "source": "default",
        }


def main():
    parser = argparse.ArgumentParser(description="Predict best model for a Ralph Lab task")
    parser.add_argument("task", help="Task name or description")
    parser.add_argument("--task-type", choices=["code", "reasoning", "creative"],
                        help="Override task type classification")
    args = parser.parse_args()

    # Load full description if it's a task name
    description = load_task_description(args.task)
    if description == args.task:
        description = args.task  # Was already a description

    result = predict_winner(description, args.task_type)

    print(f"\n🎯 Prediction for: {args.task}")
    print(f"   Task type:  {result['task_type']}")
    print(f"   Best model: {result['model']}")
    print(f"   Confidence: {result['confidence']:.0%}")
    print(f"   Basis:      {result['basis']}")
    print(f"   Source:     {result['source']}\n")

    # Return model name for pipeline use
    return result["model"]


if __name__ == "__main__":
    main()
