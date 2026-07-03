#!/usr/bin/env python3
"""
LLM-as-Judge: evaluates a completed ralph run against a rubric.
Usage: python judge.py <run_dir> --rubric code --task-description "..."
       python judge.py <run_dir> --task hello-world  (auto-loads description from PROMPT.md)
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import anthropic

RALPH_LAB_DIR = Path(__file__).parent.resolve()

JUDGE_SYSTEM = """You are an expert AI evaluator. You evaluate AI agent submissions objectively and fairly.
Respond with ONLY valid JSON — no markdown, no explanation outside the JSON."""

JUDGE_PROMPT_TEMPLATE = """You are evaluating an AI agent's completed work. Score it on these dimensions:

TASK: {task_description}

RUBRIC:
{rubric_content}

SUBMITTED FILES:
{submitted_files}

Respond with ONLY valid JSON (no markdown code blocks, no extra text):
{{
  "total_score": 7.5,
  "dimensions": {{
    "correctness": 8,
    "completeness": 7,
    "code_quality": 8,
    "robustness": 7
  }},
  "reasoning": "brief explanation",
  "pass": true
}}

Rules:
- total_score is 0-10
- pass is true if total_score >= 6.0
- If no files were submitted, score everything 0
- Be strict but fair
"""


def get_anthropic_key() -> str:
    """Get Anthropic API key from 1Password or environment."""
    # Try environment first
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if key:
        return key
    # Try 1Password
    try:
        result = subprocess.run(
            ["op", "read", "op://OpenClaw/Anthropic API Key/notesPlain"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    raise RuntimeError("Could not retrieve Anthropic API key. Set ANTHROPIC_API_KEY or configure 1Password.")


def load_rubric(rubric_name: str) -> str:
    """Load a rubric from the rubrics/ directory."""
    rubric_path = RALPH_LAB_DIR / "rubrics" / f"{rubric_name}.md"
    if rubric_path.exists():
        return rubric_path.read_text()
    # Fallback to code rubric
    fallback = RALPH_LAB_DIR / "rubrics" / "code.md"
    if fallback.exists():
        return fallback.read_text()
    return "Score the submission 0-10 on correctness, completeness, quality, and robustness."


def load_task_description(run_dir: Path, task_name: str) -> str:
    """Load task description from PROMPT.md."""
    # Try to find PROMPT.md in the tasks directory
    prompt_path = RALPH_LAB_DIR / "tasks" / task_name / "PROMPT.md"
    if prompt_path.exists():
        return prompt_path.read_text()
    # Try parent directories of run_dir
    for parent in run_dir.parents:
        candidate = parent / "PROMPT.md"
        if candidate.exists():
            return candidate.read_text()
    return f"Complete the task: {task_name}"


def collect_submitted_files(run_dir: Path) -> str:
    """Collect all submitted files from the run directory."""
    excluded = {"run.log", "meta.json", "judge_result.json", "DONE"}
    files = []
    for f in sorted(run_dir.iterdir()):
        if f.is_file() and f.name not in excluded and not f.name.startswith("."):
            try:
                content = f.read_text()
                files.append(f"### {f.name}\n```\n{content}\n```")
            except Exception:
                files.append(f"### {f.name}\n[binary or unreadable file]")

    if not files:
        return "No files were submitted."
    return "\n\n".join(files)


def load_test_result(test_result_path: str) -> dict | None:
    """Load pytest result JSON if provided."""
    if not test_result_path:
        return None
    try:
        path = Path(test_result_path)
        if path.exists():
            return json.loads(path.read_text())
    except Exception as e:
        print(f"WARNING: Could not load test result: {e}", file=sys.stderr)
    return None


def get_task_type(task_name: str) -> str:
    """Read TASK_TYPE file for a given task name."""
    task_type_path = RALPH_LAB_DIR / "tasks" / task_name / "TASK_TYPE"
    if task_type_path.exists():
        return task_type_path.read_text().strip()
    return "code"


TASK_TYPE_RUBRIC_MAP = {
    "structured-output": "structured-output",
    "sql": "code",
    "math": "reasoning",
    "instruction-following": "reasoning",
    "code": "code",
}


def judge_run(run_dir: Path, rubric: str = "code", task_description: str = None,
              task_name: str = None, test_result: dict = None) -> dict:
    """Run the judge on a completed ralph run."""
    run_dir = run_dir.resolve()

    if not run_dir.exists():
        raise FileNotFoundError(f"Run directory not found: {run_dir}")

    # Load metadata
    meta_path = run_dir / "meta.json"
    meta = {}
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())

    # Determine task name
    if not task_name:
        task_name = meta.get("task", run_dir.parent.parent.name)

    # Load task description
    if not task_description:
        task_description = load_task_description(run_dir, task_name)

    # Auto-select rubric from TASK_TYPE if not explicitly overridden
    task_type = get_task_type(task_name)
    if rubric == "code":  # Only auto-select if no explicit rubric was provided
        rubric = TASK_TYPE_RUBRIC_MAP.get(task_type, "code")
        print(f"Auto-selected rubric '{rubric}' for task_type '{task_type}'", file=sys.stderr)

    # Load rubric
    rubric_content = load_rubric(rubric)

    # Collect submitted files
    submitted_files = collect_submitted_files(run_dir)

    print(f"Judging run: {run_dir.name}", file=sys.stderr)
    print(f"Task: {task_name}, Rubric: {rubric}", file=sys.stderr)
    print(f"Submitted files: {len(submitted_files.split('### ')) - 1} file(s)", file=sys.stderr)

    # Build prompt
    prompt = JUDGE_PROMPT_TEMPLATE.format(
        task_description=task_description,
        rubric_content=rubric_content,
        submitted_files=submitted_files,
    )

    # Call Claude
    api_key = get_anthropic_key()
    client = anthropic.Anthropic(api_key=api_key)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=JUDGE_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )

    result_text = response.content[0].text.strip()
    print(f"Judge response: {result_text[:200]}...", file=sys.stderr)

    # Parse JSON
    # Strip markdown code blocks if present
    if result_text.startswith("```"):
        result_text = re.sub(r"^```(?:json)?\n?", "", result_text)
        result_text = re.sub(r"\n?```$", "", result_text)

    try:
        result = json.loads(result_text)
    except json.JSONDecodeError as e:
        print(f"WARNING: Could not parse judge JSON: {e}", file=sys.stderr)
        print(f"Raw response: {result_text}", file=sys.stderr)
        result = {
            "total_score": 0,
            "dimensions": {"correctness": 0, "completeness": 0, "code_quality": 0, "robustness": 0},
            "reasoning": f"Judge returned invalid JSON: {result_text[:200]}",
            "pass": False,
        }

    # Attach metadata
    result["run_dir"] = str(run_dir)
    result["task"] = task_name
    result["model"] = meta.get("model", "unknown")
    result["iterations"] = meta.get("iterations", 0)
    result["completed"] = meta.get("completed", False)

    # Apply Tier 1 test weighting if pytest results provided
    llm_score_raw = result.get("total_score", 0)
    llm_score_normalized = llm_score_raw / 10.0  # normalize to 0-1

    if test_result and test_result.get("total", 0) > 0:
        pytest_score = test_result.get("score", 0.0)
        final_score_normalized = (pytest_score * 0.6) + (llm_score_normalized * 0.4)
        final_score = round(final_score_normalized * 10.0, 2)
        result["test_score"] = pytest_score
        result["llm_judge_score"] = llm_score_raw
        result["total_score"] = final_score
        print(f"  pytest score: {pytest_score:.0%}  |  LLM judge: {llm_score_raw:.1f}/10  |  Combined: {final_score:.1f}/10", file=sys.stderr)
    else:
        result["test_score"] = None
        result["llm_judge_score"] = llm_score_raw

    # Save result
    result_path = run_dir / "judge_result.json"
    result_path.write_text(json.dumps(result, indent=2))
    print(f"Judge result saved to: {result_path}", file=sys.stderr)

    # Pretty print to stdout
    print("\n" + "="*60)
    print(f"JUDGE RESULT: {task_name} / {result.get('model', 'unknown')}")
    print("="*60)
    test_score = result.get("test_score")
    test_label = f"  [pytest: {test_score:.0%}]" if test_score is not None else ""
    print(f"Total Score:  {result.get('total_score', 0):.1f}/10  {'✅ PASS' if result.get('pass') else '❌ FAIL'}{test_label}")
    dims = result.get("dimensions", {})
    print(f"Correctness:  {dims.get('correctness', 0):.1f}")
    print(f"Completeness: {dims.get('completeness', 0):.1f}")
    print(f"Code Quality: {dims.get('code_quality', 0):.1f}")
    print(f"Robustness:   {dims.get('robustness', 0):.1f}")
    print(f"\nReasoning: {result.get('reasoning', '')}")
    print("="*60 + "\n")

    return result


def main():
    parser = argparse.ArgumentParser(description="LLM-as-Judge for Ralph Lab runs")
    parser.add_argument("run_dir", help="Path to run directory")
    parser.add_argument("--rubric", default="code", help="Rubric name (code|reasoning) default: code")
    parser.add_argument("--task", help="Task name (to find PROMPT.md)")
    parser.add_argument("--task-description", help="Task description (overrides PROMPT.md)")
    parser.add_argument("--test-result", help="Path to test_result.json from run_tests.py")
    args = parser.parse_args()

    test_result = load_test_result(args.test_result) if args.test_result else None

    result = judge_run(
        run_dir=Path(args.run_dir),
        rubric=args.rubric,
        task_description=args.task_description,
        task_name=args.task,
        test_result=test_result,
    )

    # Output run_dir for pipeline capture
    print(args.run_dir)


if __name__ == "__main__":
    main()
