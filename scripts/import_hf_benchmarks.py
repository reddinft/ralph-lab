#!/usr/bin/env python3
"""
import_hf_benchmarks.py — Pull HuggingFace benchmark datasets and create Ralph Lab task dirs.

Datasets:
  - openai/openai_humaneval  → 164 code problems → ~33 task dirs (batches of 5)
  - gsm8k "main"             → 50 problems → 1 task dir (10 problems)
  - cais/mmlu "all"          → 20 problems → 1 task dir

Usage:
  HF_TOKEN=<token> python3 import_hf_benchmarks.py [--dry-run]
"""
import os
import sys
import json
import random
import argparse
import textwrap
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
RALPH_TASKS = Path.home() / "projects" / "ralph-lab" / "tasks"
HF_TOKEN = os.environ.get("HF_TOKEN")
PYTHON = "/Users/loki/.pyenv/versions/3.14.3/bin/python3"

# ── CLI ───────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Import HF benchmark datasets into Ralph Lab")
parser.add_argument("--dry-run", action="store_true", help="Show what would be created, don't write files")
parser.add_argument("--humaneval-only", action="store_true")
parser.add_argument("--gsm8k-only", action="store_true")
parser.add_argument("--mmlu-only", action="store_true")
args = parser.parse_args()

run_all = not (args.humaneval_only or args.gsm8k_only or args.mmlu_only)
run_humaneval = run_all or args.humaneval_only
run_gsm8k = run_all or args.gsm8k_only
run_mmlu = run_all or args.mmlu_only


def write_file(path: Path, content: str):
    if args.dry_run:
        print(f"  [DRY-RUN] would write {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def make_task_dir(name: str) -> Path:
    p = RALPH_TASKS / name
    if not args.dry_run:
        p.mkdir(parents=True, exist_ok=True)
    return p


# ── HumanEval ─────────────────────────────────────────────────────────────────
def import_humaneval():
    print("\n=== HumanEval ===")
    from datasets import load_dataset

    print("Loading openai/openai_humaneval...")
    ds = load_dataset("openai/openai_humaneval", split="test", token=HF_TOKEN)
    problems = list(ds)
    print(f"  Loaded {len(problems)} problems")

    # Batch into groups of 5
    batch_size = 5
    batches = [problems[i:i+batch_size] for i in range(0, len(problems), batch_size)]
    dirs_created = []

    for batch_idx, batch in enumerate(batches):
        dir_name = f"hf-humaneval-{batch_idx+1:03d}"
        task_dir = make_task_dir(dir_name)

        # Build batch prompt
        prompt_lines = [
            f"# HumanEval Batch {batch_idx+1:03d} — Code Generation",
            "",
            "Implement each of the following Python functions.",
            "Write ALL functions in a single Python file called `solution.py`.",
            "Each function must exactly match the given signature.",
            "Output TASK_COMPLETE when done.",
            "",
        ]

        # Collect all test code for this batch
        all_tests = [
            "#!/usr/bin/env python3",
            "# Auto-generated HumanEval tests",
            "import pytest",
            "import sys, os",
            "sys.path.insert(0, os.path.dirname(__file__))",
            "",
            "# Import solution — try solution.py first",
            "try:",
            "    from solution import *",
            "except ImportError:",
            "    pass",
            "",
        ]

        for p in batch:
            task_id = p["task_id"]
            prompt_text = p["prompt"]  # includes function signature + docstring
            test_code = p["test"]      # unit test code
            entry_point = p["entry_point"]

            # Extract function signature line for display
            sig_line = ""
            for line in prompt_text.split("\n"):
                if line.strip().startswith("def "):
                    sig_line = line.strip()
                    break

            prompt_lines.extend([
                f"## Problem: {task_id}",
                "",
                "```python",
                prompt_text.rstrip(),
                "```",
                "",
            ])

            # Add test code. Each HumanEval item defines `check(candidate)`, so
            # we must rename it per problem to avoid collisions inside one batch.
            safe_task_id = task_id.lower().replace('/', '_').replace('-', '_')
            check_name = f"check_{safe_task_id}"
            rewritten_test_code = test_code.replace("def check(candidate):", f"def {check_name}(candidate):")

            all_tests.extend([
                f"# === {task_id} ===",
                rewritten_test_code.rstrip(),
                "",
                f"def test_{entry_point}_humaneval():",
                f"    {check_name}({entry_point})",
                "",
            ])

        # Write PROMPT.md
        write_file(task_dir / "PROMPT.md", "\n".join(prompt_lines))

        # Write TESTS.py
        write_file(task_dir / "TESTS.py", "\n".join(all_tests))

        # Write TASK_TYPE
        write_file(task_dir / "TASK_TYPE", "algorithm")

        # Write metadata for scoring
        metadata = {
            "dataset": "openai/openai_humaneval",
            "batch": batch_idx + 1,
            "problems": [p["task_id"] for p in batch],
            "scoring": "pytest-humaneval",
        }
        write_file(task_dir / "META.json", json.dumps(metadata, indent=2))

        dirs_created.append(dir_name)

    print(f"  Created {len(dirs_created)} HumanEval task dirs")
    return dirs_created


# ── GSM8K ─────────────────────────────────────────────────────────────────────
def import_gsm8k():
    print("\n=== GSM8K ===")
    from datasets import load_dataset

    print("Loading gsm8k (main, train split)...")
    ds = load_dataset("gsm8k", "main", split="train", token=HF_TOKEN)
    all_problems = list(ds)
    print(f"  Total available: {len(all_problems)}")

    # Random sample of 50, use first 10 for the task
    random.seed(42)
    sampled = random.sample(all_problems, 50)
    task_problems = sampled[:10]  # one task dir with 10 problems

    task_dir = make_task_dir("hf-gsm8k")

    prompt_lines = [
        "# GSM8K — Grade School Math Problems",
        "",
        "Solve each of the following math word problems.",
        "For each problem, show your reasoning step by step.",
        "",
        "**Output format:** Write your final answer as a Python dict in a file called `answers.py`:",
        "```python",
        "answers = {",
        '    "P1": "42",   # just the number, no units',
        '    "P2": "7",',
        '    # ...',
        "}",
        "```",
        "Then output TASK_COMPLETE.",
        "",
    ]

    correct_answers = {}
    for i, problem in enumerate(task_problems, 1):
        question = problem["question"]
        answer_text = problem["answer"]
        # Extract final number after ####
        import re
        final_answer = re.search(r"####\s*(.+)", answer_text)
        if final_answer:
            # Clean up the answer: remove commas, dollar signs, etc.
            ans_clean = final_answer.group(1).strip()
            ans_clean = re.sub(r"[,$%]", "", ans_clean).strip()
        else:
            ans_clean = answer_text.strip().split("\n")[-1].strip()

        correct_answers[f"P{i}"] = ans_clean

        prompt_lines.extend([
            f"## Problem P{i}",
            "",
            question,
            "",
        ])

    # Embed correct answers for scoring (hidden at bottom)
    prompt_lines.extend([
        "---",
        "<!-- CORRECT_ANSWERS: " + json.dumps(correct_answers) + " -->",
    ])

    write_file(task_dir / "PROMPT.md", "\n".join(prompt_lines))
    write_file(task_dir / "TASK_TYPE", "math")
    write_file(task_dir / "ANSWERS.json", json.dumps(correct_answers, indent=2))

    metadata = {
        "dataset": "gsm8k",
        "split": "train",
        "n_problems": len(task_problems),
        "scoring": "exact-number-match",
        "correct_answers": correct_answers,
    }
    write_file(task_dir / "META.json", json.dumps(metadata, indent=2))

    print(f"  Created hf-gsm8k with {len(task_problems)} problems")
    print(f"  Correct answers: {correct_answers}")
    return ["hf-gsm8k"]


# ── MMLU ──────────────────────────────────────────────────────────────────────
def import_mmlu():
    print("\n=== MMLU ===")
    from datasets import load_dataset

    print("Loading cais/mmlu (all, test split)...")
    # Load a few subjects to get variety
    subjects = [
        "abstract_algebra", "anatomy", "astronomy", "business_ethics",
        "clinical_knowledge", "college_biology", "college_chemistry",
        "computer_security", "econometrics", "electrical_engineering",
    ]

    all_problems = []
    for subj in subjects:
        try:
            ds = load_dataset("cais/mmlu", subj, split="test", token=HF_TOKEN)
            problems = list(ds)
            # Take 2 from each subject
            sampled = problems[:2]
            for p in sampled:
                p["_subject"] = subj
            all_problems.extend(sampled)
            if len(all_problems) >= 20:
                break
        except Exception as e:
            print(f"  Warning: could not load {subj}: {e}")
            continue

    # Trim to exactly 20
    task_problems = all_problems[:20]
    print(f"  Got {len(task_problems)} problems across {len(set(p['_subject'] for p in task_problems))} subjects")

    task_dir = make_task_dir("hf-mmlu")

    LETTERS = ["A", "B", "C", "D"]

    prompt_lines = [
        "# MMLU — Multi-Subject Knowledge (HuggingFace)",
        "",
        "Answer each question with ONLY the letter (A, B, C, or D). No explanation needed.",
        "",
        "Write your answers as a Python dict in a file called `answers.py`:",
        "```python",
        "answers = {",
        '    "Q1": "A",',
        '    "Q2": "C",',
        '    # ...',
        "}",
        "```",
        "Then output TASK_COMPLETE.",
        "",
    ]

    correct_answers = {}
    for i, problem in enumerate(task_problems, 1):
        q = problem["question"]
        choices = problem["choices"]  # list of 4 strings
        answer_idx = problem["answer"]  # 0-3 integer
        subject = problem["_subject"].replace("_", " ").title()

        correct_letter = LETTERS[answer_idx]
        correct_answers[f"Q{i}"] = correct_letter

        prompt_lines.extend([
            f"**Q{i} ({subject}):** {q}",
        ])
        for j, choice in enumerate(choices):
            prompt_lines.append(f"{LETTERS[j]}) {choice}")
        prompt_lines.append("")

    # Embed correct answers for scoring
    prompt_lines.extend([
        "---",
        "<!-- CORRECT_ANSWERS: " + json.dumps(correct_answers) + " -->",
    ])

    write_file(task_dir / "PROMPT.md", "\n".join(prompt_lines))
    write_file(task_dir / "TASK_TYPE", "mmlu")
    write_file(task_dir / "ANSWERS.json", json.dumps(correct_answers, indent=2))

    metadata = {
        "dataset": "cais/mmlu",
        "n_questions": len(task_problems),
        "subjects": list(set(p["_subject"] for p in task_problems)),
        "scoring": "letter-exact-match",
        "correct_answers": correct_answers,
    }
    write_file(task_dir / "META.json", json.dumps(metadata, indent=2))

    print(f"  Created hf-mmlu with {len(task_problems)} questions")
    print(f"  Correct answers: {correct_answers}")
    return ["hf-mmlu"]


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    if args.dry_run:
        print("=== DRY RUN — no files will be written ===")

    if not HF_TOKEN:
        print("WARNING: HF_TOKEN not set — may hit rate limits on gated datasets")

    all_dirs = []

    if run_humaneval:
        dirs = import_humaneval()
        all_dirs.extend(dirs)

    if run_gsm8k:
        dirs = import_gsm8k()
        all_dirs.extend(dirs)

    if run_mmlu:
        dirs = import_mmlu()
        all_dirs.extend(dirs)

    print(f"\n=== DONE ===")
    print(f"Total task dirs created: {len(all_dirs)}")
    for d in sorted(all_dirs):
        print(f"  {d}")


if __name__ == "__main__":
    main()
