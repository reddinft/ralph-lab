#!/usr/bin/env python3
"""
Math task judge bypass — creates judge_result.json from test_result.json
without calling the LLM API. Used for math tasks where test score = correct score.

Usage:
  python math_judge.py <run_dir>
"""
import json
import sys
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        print("Usage: math_judge.py <run_dir>", file=sys.stderr)
        sys.exit(1)

    run_dir = Path(sys.argv[1]).resolve()
    
    test_result_path = run_dir / "test_result.json"
    meta_path = run_dir / "meta.json"
    
    if not test_result_path.exists():
        print(f"ERROR: No test_result.json in {run_dir}", file=sys.stderr)
        sys.exit(1)
    
    test_result = json.loads(test_result_path.read_text())
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    
    test_score = test_result.get("score", 0.0)  # 0.0 to 1.0
    total_score = round(test_score * 10.0, 2)   # convert to 0-10 scale
    
    passed = test_result.get("passed", 0)
    total = test_result.get("total", 0)
    
    judge_result = {
        "total_score": total_score,
        "test_score": test_score,
        "llm_judge_score": None,
        "dimensions": {
            "correctness": round(test_score * 10),
            "completeness": round(test_score * 10),
            "code_quality": round(test_score * 10),
            "robustness": round(test_score * 10),
        },
        "reasoning": f"Math task: {passed}/{total} answers correct (exact match). Score = {test_score:.0%}.",
        "pass": total_score >= 6.0,
        "run_dir": str(run_dir),
        "task": meta.get("task", run_dir.parent.parent.name),
        "model": meta.get("model", "unknown"),
        "iterations": meta.get("iterations", 0),
        "completed": meta.get("completed", False),
        "judge_method": "math-exact-match",
    }
    
    result_path = run_dir / "judge_result.json"
    result_path.write_text(json.dumps(judge_result, indent=2))
    
    print(f"  Math judge: {passed}/{total} correct → {total_score:.1f}/10")
    print(f"  Saved: {result_path}")

if __name__ == "__main__":
    main()
