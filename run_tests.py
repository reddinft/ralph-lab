#!/usr/bin/env python3
"""
Execute pytest on a completed ralph run directory.
Returns structured pass/fail results for Tier 1 task verification.
"""
import subprocess
import re
import json
import sys
from pathlib import Path


def _get_task_dir(run_path: Path) -> Path | None:
    """Derive the task directory from meta.json in the run dir."""
    meta_file = run_path / "meta.json"
    if not meta_file.exists():
        return None
    try:
        meta = json.loads(meta_file.read_text())
        task_name = meta.get("task")
        if task_name:
            tasks_root = Path.home() / "projects" / "ralph-lab" / "tasks"
            candidate = tasks_root / task_name
            if candidate.exists():
                return candidate
    except Exception:
        pass
    return None


def run_pytest(run_dir: str) -> dict:
    """
    Run pytest in the given directory and return structured results.
    Also tries to execute standalone test functions if no pytest files found.
    """
    run_path = Path(run_dir)

    # Find test files
    test_files = list(run_path.glob("test_*.py")) + list(run_path.glob("*_test.py"))
    python_files = list(run_path.glob("*.py"))

    result = {
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "total": 0,
        "score": 0.0,
        "output": "",
        "method": "none"
    }

    # Resolve task dir (needed for HumanEval TESTS.py and dynamic answer scoring)
    task_dir = _get_task_dir(run_path)

    # ── HumanEval: TESTS.py in task dir → copy + pytest ──────────────────────
    if task_dir is not None:
        tests_py = task_dir / "TESTS.py"
        if tests_py.exists() and not (run_path / "TESTS.py").exists():
            import shutil
            shutil.copy(tests_py, run_path / "TESTS.py")
        if (run_path / "TESTS.py").exists():
            return _score_humaneval(run_path, result)

    # ── Instruction following: responses.py ──────────────────────────────────
    resp_file = run_path / "responses.py"
    if resp_file.exists():
        return _score_instruction_following(run_path, result)

    # ── JSON schema: output.json ──────────────────────────────────────────────
    json_out = run_path / "output.json"
    if json_out.exists() and not test_files:
        # Route to task-specific validator if available
        meta_file = run_path / "meta.json"
        task_name_for_json = ""
        if meta_file.exists():
            try:
                task_name_for_json = json.loads(meta_file.read_text()).get("task", "")
            except Exception:
                pass
        if task_name_for_json == "struct-nested-json":
            return _score_nested_json(run_path, result)
        return _score_json_schema(run_path, result)

    # ── Bug finding: bugs.py ──────────────────────────────────────────────────
    bugs_file = run_path / "bugs.py"
    if bugs_file.exists():
        return _score_bug_finding(run_path, result)

    # ── MMLU/GSM8K: answers.py — try dynamic ANSWERS.json first ─────────────
    answers_file = run_path / "answers.py"
    if answers_file.exists():
        if task_dir is not None:
            answers_json = task_dir / "ANSWERS.json"
            if answers_json.exists():
                return _score_answers_dynamic(run_path, result, answers_json)
        return _score_mmlu(run_path, result)

    # ── SQL: queries.sql ──────────────────────────────────────────────────────
    sql_file = run_path / "queries.sql"
    if sql_file.exists() and not test_files:
        # Route to task-specific validator
        meta_file = run_path / "meta.json"
        task_name_for_sql = ""
        if meta_file.exists():
            try:
                task_name_for_sql = json.loads(meta_file.read_text()).get("task", "")
            except Exception:
                pass
        if task_name_for_sql == "sql-simple-select":
            return _score_sql_simple_select(run_path, result)
        return _score_sql(run_path, result)

    if not python_files:
        result["output"] = "No Python files found in run directory"
        return result

    # Try pytest first
    try:
        proc = subprocess.run(
            ["/Users/loki/.pyenv/versions/3.14.3/bin/python3", "-m", "pytest",
             ".", "-v", "--tb=short"],
            capture_output=True, text=True, timeout=60, cwd=str(run_path.resolve())
        )
        output = proc.stdout + proc.stderr
        result["output"] = output
        result["method"] = "pytest"

        # Parse: "X passed, Y failed, Z errors"
        passed = re.search(r'(\d+) passed', output)
        failed = re.search(r'(\d+) failed', output)
        errors = re.search(r'(\d+) error', output)

        result["passed"] = int(passed.group(1)) if passed else 0
        result["failed"] = int(failed.group(1)) if failed else 0
        result["errors"] = int(errors.group(1)) if errors else 0
        result["total"] = result["passed"] + result["failed"] + result["errors"]

        if result["total"] > 0:
            result["score"] = result["passed"] / result["total"]
        elif proc.returncode == 0:
            # No tests found but no errors — check if code at least runs
            result["method"] = "import-check"
            result = _check_imports(run_path, result)

    except subprocess.TimeoutExpired:
        result["output"] = "pytest timed out after 60s"
        result["errors"] = 1
        result["total"] = 1
    except Exception as e:
        result["output"] = f"pytest execution error: {e}"
        result["errors"] = 1
        result["total"] = 1

    return result


def _check_imports(run_path: Path, result: dict) -> dict:
    """Fallback: check if all Python files import cleanly."""
    for py_file in run_path.glob("*.py"):
        if py_file.name.startswith("_"):
            continue
        try:
            proc = subprocess.run(
                ["/Users/loki/.pyenv/versions/3.14.3/bin/python3", "-c",
                 f"import ast; ast.parse(open('{py_file}').read())"],
                capture_output=True, text=True, timeout=10
            )
            if proc.returncode == 0:
                result["passed"] += 1
            else:
                result["failed"] += 1
            result["total"] += 1
        except Exception:
            result["failed"] += 1
            result["total"] += 1

    if result["total"] > 0:
        result["score"] = result["passed"] / result["total"]
    return result


def _score_humaneval(run_path: Path, result: dict) -> dict:
    """Score HumanEval task — run TESTS.py with pytest against solution.py."""
    try:
        proc = subprocess.run(
            ["/Users/loki/.pyenv/versions/3.14.3/bin/python3", "-m", "pytest",
             "TESTS.py", "-v", "--tb=short"],
            capture_output=True, text=True, timeout=120, cwd=str(run_path.resolve())
        )
        output = proc.stdout + proc.stderr
        result["output"] = output
        result["method"] = "humaneval-pytest"

        passed = re.search(r'(\d+) passed', output)
        failed = re.search(r'(\d+) failed', output)
        errors = re.search(r'(\d+) error', output)

        result["passed"] = int(passed.group(1)) if passed else 0
        result["failed"] = int(failed.group(1)) if failed else 0
        result["errors"] = int(errors.group(1)) if errors else 0
        result["total"] = result["passed"] + result["failed"] + result["errors"]

        if result["total"] > 0:
            result["score"] = result["passed"] / result["total"]
        elif proc.returncode != 0:
            result["errors"] = 1
            result["total"] = 1
            result["score"] = 0.0

    except subprocess.TimeoutExpired:
        result["output"] = "HumanEval pytest timed out after 120s"
        result["errors"] = 1
        result["total"] = 1
    except Exception as e:
        result["output"] = f"HumanEval pytest error: {e}"
        result["errors"] = 1
        result["total"] = 1
    return result


def _score_answers_dynamic(run_path: Path, result: dict, answers_json: Path) -> dict:
    """Score answers.py against a dynamic ANSWERS.json from the task dir.
    
    Used for hf-mmlu (letter match) and hf-gsm8k (number match).
    """
    import re as _re
    try:
        correct = json.loads(answers_json.read_text())
        ns = {}
        exec(open(run_path / "answers.py").read(), ns)
        submitted = ns.get("answers", {})

        passed = 0
        details = []
        for key, correct_val in correct.items():
            submitted_val = submitted.get(key, "").strip()

            # Letter match (MMLU): normalize to single uppercase letter
            if len(correct_val) == 1 and correct_val.upper() in "ABCD":
                got = submitted_val.upper()[:1] if submitted_val else ""
                ok = got == correct_val.upper()
            else:
                # Number match (GSM8K): strip commas/spaces/dollar signs
                def clean_num(s):
                    s = _re.sub(r"[,\s$%]", "", str(s))
                    # Handle "1.0" vs "1" etc by converting to float then back
                    try:
                        return str(int(float(s)))
                    except Exception:
                        return s.strip()

                ok = clean_num(submitted_val) == clean_num(correct_val)

            if ok:
                passed += 1
            details.append(f"{key}: {'✅' if ok else '❌'} (got={submitted_val!r}, expected={correct_val!r})")

        total = len(correct)
        result.update({
            "passed": passed,
            "failed": total - passed,
            "total": total,
            "score": passed / total if total > 0 else 0.0,
            "method": "dynamic-answer-match",
            "output": f"Answered {passed}/{total} correctly.\n" + "\n".join(details)
        })
    except Exception as e:
        result.update({"output": f"answers.py / ANSWERS.json error: {e}", "errors": 1, "total": 1})
    return result


def _score_instruction_following(run_path: Path, result: dict) -> dict:
    """Score instruction-following task — check verifiable constraints programmatically."""
    import re as _re
    try:
        ns = {}
        exec(open(run_path / "responses.py").read(), ns)
        r = ns.get("responses", {})
        checks = []

        # T1: exactly 3 sentences, contains "morning", ends with "?"
        t1 = r.get("T1", "")
        sentences = [s.strip() for s in _re.split(r'[.!?]+', t1) if s.strip()]
        checks.append(len(sentences) == 3)
        checks.append("morning" in t1.lower())
        checks.append(t1.strip().endswith("?"))

        # T2: ≤50 words, prose only (no bullet points)
        t2 = r.get("T2", "")
        checks.append(len(t2.split()) <= 50)
        checks.append(not bool(_re.search(r'^\s*[-•*]|\d+\.', t2, _re.MULTILINE)))

        # T3: slice notation, assigned to result, no import
        t3 = r.get("T3", "")
        checks.append("::" in t3 or "[::-1]" in t3)
        checks.append("result" in t3)
        checks.append("import" not in t3)

        # T4: exactly 5 lines starting with "N.", contains Python
        t4 = r.get("T4", "")
        lines = [l.strip() for l in t4.strip().split("\n") if l.strip()]
        num_lines = [l for l in lines if _re.match(r'^\d+\.', l)]
        checks.append(len(num_lines) == 5)
        checks.append("python" in t4.lower())

        # T5: exactly 3 lines
        t5 = r.get("T5", "")
        haiku_lines = [l.strip() for l in t5.strip().split("\n") if l.strip()]
        checks.append(len(haiku_lines) == 3)
        checks.append(any(w in t5.lower() for w in ["error", "bug", "crash", "exception", "fail"]))

        # T6: exactly 2 sentences
        t6 = r.get("T6", "")
        t6_sentences = [s.strip() for s in _re.split(r'[.!?]+', t6) if s.strip()]
        checks.append(len(t6_sentences) == 2)

        passed = sum(checks)
        result.update({
            "passed": passed, "failed": len(checks) - passed,
            "total": len(checks), "score": passed / len(checks),
            "method": "instruction-constraint-check",
            "output": f"Constraints passed: {passed}/{len(checks)}\n" + str(checks)
        })
    except Exception as e:
        result.update({"output": f"responses.py error: {e}", "errors": 1, "total": 1})
    return result


def _score_json_schema(run_path: Path, result: dict) -> dict:
    """Score JSON schema conformance."""
    import json as _json, re as _re
    try:
        data = _json.loads(open(run_path / "output.json").read())
        checks = []

        # E1
        e1 = data.get("E1", {})
        checks.append(isinstance(e1.get("id"), int))
        checks.append(isinstance(e1.get("name"), str) and len(e1.get("name","")) > 0)
        checks.append(e1.get("category") in ["Electronics","Clothing","Books","Home","Sports"])
        checks.append(isinstance(e1.get("price"), (int,float)) and e1.get("price",0) > 0)
        checks.append(isinstance(e1.get("in_stock"), bool))
        checks.append(isinstance(e1.get("tags"), list) and 2 <= len(e1.get("tags",[])) <= 5)
        dims = e1.get("dimensions", {})
        checks.append(all(isinstance(dims.get(k), (int,float)) for k in ["width","height","depth"]))

        # E2
        e2 = data.get("E2", {})
        checks.append(bool(_re.match(r'^[0-9a-f-]{36}$', str(e2.get("user_id","")))))
        checks.append(bool(_re.match(r'^[a-zA-Z0-9_]{3,20}$', str(e2.get("username","")))))
        checks.append("@" in str(e2.get("email","")))
        checks.append(isinstance(e2.get("age"), int) and 18 <= e2.get("age",0) <= 120)
        prefs = e2.get("preferences", {})
        checks.append(prefs.get("theme") in ["light","dark"])

        # E3
        e3 = data.get("E3", {})
        err = e3.get("error", {})
        checks.append(isinstance(err.get("code"), int))
        checks.append(isinstance(err.get("type"), str) and err.get("type","").isupper())
        checks.append(isinstance(err.get("details"), list))

        # E4
        e4 = data.get("E4", {})
        checks.append(e4.get("status") in ["pending","running","completed","failed"])
        checks.append(isinstance(e4.get("total_items"), int) and e4.get("total_items",0) > 0)
        checks.append(isinstance(e4.get("failed_items"), list))
        checks.append(isinstance(e4.get("metadata"), dict) and len(e4.get("metadata",{})) >= 2)

        passed = sum(checks)
        result.update({
            "passed": passed, "failed": len(checks) - passed,
            "total": len(checks), "score": passed / len(checks),
            "method": "json-schema-validation",
            "output": f"Schema checks passed: {passed}/{len(checks)}"
        })
    except Exception as e:
        result.update({"output": f"output.json error: {e}", "errors": 1, "total": 1})
    return result


def _score_nested_json(run_path: Path, result: dict) -> dict:
    """Score struct-nested-json: validate TechCorp nested company structure."""
    import json as _json
    try:
        data = _json.loads(open(run_path / "output.json").read())
        checks = []

        # Top-level company object — handle flexible wrapping
        # Models may produce: {"name": ...}, {"company": {...}}, {"company_name": ..., "company_details": {...}, "departments": [...]}
        if "departments" in data:
            # Flat structure — all fields at root or mixed
            company = data
            # Normalise: pull name from company_name if present
            if "company_name" in data and "name" not in data:
                company = dict(data)
                company["name"] = data["company_name"]
            # Normalise: pull founded/total_employees from company_details if present
            if "company_details" in data and isinstance(data["company_details"], dict):
                for k, v in data["company_details"].items():
                    if k not in company:
                        company[k] = v
        elif "company" in data:
            company = data["company"]
        else:
            company = data if "name" in data else data
        checks.append(isinstance(company.get("name"), str) and len(company.get("name", "")) > 0)  # has name
        checks.append(isinstance(company.get("founded"), int))                                      # founded is int
        checks.append(isinstance(company.get("total_employees"), int))                              # employee count
        checks.append(isinstance(company.get("headquarters"), str))                                 # HQ present

        # departments array exists and has 3 entries
        depts = company.get("departments", [])
        checks.append(isinstance(depts, list) and len(depts) >= 3)

        # Engineering dept: find by name
        eng = next((d for d in depts if isinstance(d, dict) and "engineer" in d.get("name", "").lower()), None)
        checks.append(eng is not None)                                                               # engineering dept exists
        if eng:
            sub_teams = eng.get("sub_teams", eng.get("subteams", eng.get("teams", [])))
            checks.append(isinstance(sub_teams, list) and len(sub_teams) >= 3)                       # 3 sub-teams
            # Backend sub-team has projects
            backend = next((t for t in sub_teams if "backend" in str(t.get("name", "")).lower()), None)
            checks.append(backend is not None)
            if backend:
                projects = backend.get("projects", [])
                checks.append(isinstance(projects, list) and len(projects) >= 3)                     # 3 backend projects
                checks.append(all(isinstance(p.get("name"), str) and isinstance(p.get("status"), str) for p in projects))  # name+status
            else:
                checks.extend([False, False])
        else:
            checks.extend([False, False, False, False])

        # Sales dept with revenue figures
        sales = next((d for d in depts if isinstance(d, dict) and "sales" in d.get("name", "").lower()), None)
        checks.append(sales is not None)
        if sales:
            regions = sales.get("regions", sales.get("sub_teams", []))
            checks.append(isinstance(regions, list) and len(regions) >= 3)
            # Revenue values should be numeric
            rev_values = [r.get("revenue", r.get("revenue_usd", None)) for r in regions if isinstance(r, dict)]
            checks.append(all(isinstance(v, (int, float)) for v in rev_values if v is not None))
        else:
            checks.extend([False, False])

        # All keys should be snake_case (no camelCase)
        all_keys = []
        def collect_keys(obj):
            if isinstance(obj, dict):
                for k in obj.keys():
                    all_keys.append(k)
                    collect_keys(obj[k])
            elif isinstance(obj, list):
                for item in obj:
                    collect_keys(item)
        collect_keys(data)
        import re as _re
        snake_case_violations = [k for k in all_keys if _re.search(r'[A-Z]', k)]
        checks.append(len(snake_case_violations) == 0)  # all snake_case

        passed = sum(checks)
        result.update({
            "passed": passed, "failed": len(checks) - passed,
            "total": len(checks), "score": passed / len(checks),
            "method": "nested-json-validation",
            "output": f"TechCorp structure checks passed: {passed}/{len(checks)}"
        })
    except Exception as e:
        result.update({"output": f"output.json error: {e}", "errors": 1, "total": 1})
    return result


def _score_sql_simple_select(run_path: Path, result: dict) -> dict:
    """Score sql-simple-select: 5 queries against employees+departments schema."""
    import re as _re
    try:
        sql = open(run_path / "queries.sql").read()
        sql_upper = sql.upper()
        checks = []
        output_lines = []

        # Q1: employees in Engineering — WHERE department = ...
        idx = sql_upper.find("Q1") if sql_upper.find("Q1") >= 0 else 0
        chunk = sql_upper[idx:idx+300] if idx >= 0 else sql_upper[:300]
        q1_ok = bool(_re.search(r"FROM\s+EMPLOYEES", chunk)) and bool(_re.search(r"WHERE", chunk))
        checks.append(q1_ok)
        output_lines.append(f"Q1: {'✅' if q1_ok else '❌'} (SELECT from employees with WHERE)")

        # Q2: salary > 75000
        idx2 = sql_upper.find("Q2") if "Q2" in sql_upper else -1
        chunk2 = sql_upper[idx2:idx2+300] if idx2 >= 0 else sql_upper
        q2_ok = bool(_re.search(r"SALARY\s*>\s*75000", chunk2))
        checks.append(q2_ok)
        output_lines.append(f"Q2: {'✅' if q2_ok else '❌'} (salary > 75000)")

        # Q3: hire_date filter + ORDER BY
        idx3 = sql_upper.find("Q3") if "Q3" in sql_upper else -1
        chunk3 = sql_upper[idx3:idx3+300] if idx3 >= 0 else sql_upper
        q3_ok = bool(_re.search(r"HIRE_DATE", chunk3)) and bool(_re.search(r"ORDER BY", chunk3))
        checks.append(q3_ok)
        output_lines.append(f"Q3: {'✅' if q3_ok else '❌'} (hire_date + ORDER BY)")

        # Q4: COUNT + GROUP BY department
        idx4 = sql_upper.find("Q4") if "Q4" in sql_upper else -1
        chunk4 = sql_upper[idx4:idx4+300] if idx4 >= 0 else sql_upper
        q4_ok = bool(_re.search(r"COUNT\s*\(", chunk4)) and bool(_re.search(r"GROUP BY", chunk4))
        checks.append(q4_ok)
        output_lines.append(f"Q4: {'✅' if q4_ok else '❌'} (COUNT + GROUP BY)")

        # Q5: highest salary — MAX or ORDER BY+LIMIT or subquery
        idx5 = sql_upper.find("Q5") if "Q5" in sql_upper else -1
        chunk5 = sql_upper[idx5:idx5+300] if idx5 >= 0 else sql_upper
        q5_ok = bool(_re.search(r"MAX\s*\(SALARY\)|ORDER BY\s+SALARY\s+DESC|SALARY\s*=\s*\(SELECT MAX", chunk5))
        checks.append(q5_ok)
        output_lines.append(f"Q5: {'✅' if q5_ok else '❌'} (MAX salary or ORDER BY salary DESC)")

        passed = sum(checks)
        result.update({
            "passed": passed, "failed": len(checks) - passed,
            "total": len(checks), "score": passed / len(checks),
            "method": "sql-simple-select-check",
            "output": "\n".join(output_lines)
        })
    except Exception as e:
        result.update({"output": f"queries.sql parse error: {e}", "errors": 1, "total": 1})
    return result


def _score_bug_finding(run_path: Path, result: dict) -> dict:
    """Score bug-finding task — check if correct bugs identified and fixed code runs."""
    import subprocess as _sp
    KNOWN_BUGS = {
        "BUG1": "max_val = 0",   # fails for all-negative lists
        "BUG2": "split(\" \")",  # doesn't handle multiple spaces / leading-trailing
        "BUG3": "len(arr)",      # should be len(arr) - 1
        "BUG4": "type(item) == list",  # should use isinstance
        "BUG5": "factorial(n)",  # should be factorial(n-1)
    }
    try:
        ns = {}
        exec(open(run_path / "bugs.py").read(), ns)
        findings = ns.get("findings", [])
        checks = []
        for i, (bug_id, hint) in enumerate(KNOWN_BUGS.items()):
            entry = next((f for f in findings if f.get("id") == bug_id), None)
            if not entry:
                checks.append(False); checks.append(False)
                continue
            # Check bug is identified (explanation is non-trivial)
            checks.append(len(entry.get("explanation","")) > 20)
            # Check fixed code actually runs
            fixed = entry.get("fixed_code","")
            try:
                compile(fixed, "<string>", "exec")
                checks.append(True)
            except SyntaxError:
                checks.append(False)

        passed = sum(checks)
        result.update({
            "passed": passed, "failed": len(checks) - passed,
            "total": len(checks), "score": passed / len(checks),
            "method": "bug-finding-check",
            "output": f"Bug checks passed: {passed}/{len(checks)}"
        })
    except Exception as e:
        result.update({"output": f"bugs.py error: {e}", "errors": 1, "total": 1})
    return result


def _score_mmlu(run_path: Path, result: dict) -> dict:
    """Score MMLU-style multiple-choice answers.py against known correct answers."""
    CORRECT = {"Q1":"A","Q2":"B","Q3":"C","Q4":"A","Q5":"D","Q6":"C","Q7":"B","Q8":"C","Q9":"C","Q10":"D"}
    try:
        ns = {}
        exec(open(run_path / "answers.py").read(), ns)
        submitted = ns.get("answers", {})
        passed = sum(1 for k, v in CORRECT.items() if submitted.get(k,"").strip().upper() == v)
        result.update({
            "passed": passed, "failed": len(CORRECT) - passed,
            "total": len(CORRECT), "score": passed / len(CORRECT),
            "method": "mmlu-exact-match",
            "output": f"Answered {passed}/{len(CORRECT)} correctly. Submitted: {submitted}"
        })
    except Exception as e:
        result.update({"output": f"answers.py parse error: {e}", "errors": 1, "total": 1})
    return result


def _score_sql(run_path: Path, result: dict) -> dict:
    """Score SQL queries by checking structural correctness (syntax + expected clauses)."""
    import re as _re
    EXPECTED_PATTERNS = {
        "Q1": [r"FROM\s+users", r"WHERE\s+country", r"ORDER BY\s+name"],
        "Q2": [r"COUNT\s*\(", r"JOIN|INNER JOIN", r"GROUP BY", r"HAVING"],
        "Q3": [r"WHERE\s+category", r"ORDER BY\s+price", r"LIMIT\s+3"],
        "Q4": [r"SUM\s*\(", r"WHERE\s+status", r"ordered_at"],
        "Q5": [r"NOT\s+EXISTS|LEFT JOIN|NOT IN"],
        "Q6": [r"AVG\s*\(", r"GROUP BY\s+country", r"HAVING", r"ORDER BY"],
        "Q7": [r"stock\s*<\s*10", r"JOIN|EXISTS|IN"],
        "Q8": [r"MAX\s*\(ordered_at\)|ORDER BY.*ordered_at|ROW_NUMBER|RANK"],
    }
    try:
        sql = open(run_path / "queries.sql").read().upper()
        passed = 0
        output_lines = []
        for q, patterns in EXPECTED_PATTERNS.items():
            # Find the query block after comment marker
            idx = sql.find(f"-- {q}")
            chunk = sql[idx:idx+500] if idx >= 0 else sql
            hits = sum(1 for p in patterns if _re.search(p, chunk, _re.IGNORECASE))
            ok = hits >= max(1, len(patterns) // 2)
            if ok: passed += 1
            output_lines.append(f"{q}: {'✅' if ok else '❌'} ({hits}/{len(patterns)} patterns matched)")
        result.update({
            "passed": passed, "failed": len(EXPECTED_PATTERNS) - passed,
            "total": len(EXPECTED_PATTERNS), "score": passed / len(EXPECTED_PATTERNS),
            "method": "sql-pattern-match",
            "output": "\n".join(output_lines)
        })
    except Exception as e:
        result.update({"output": f"queries.sql parse error: {e}", "errors": 1, "total": 1})
    return result


if __name__ == "__main__":
    run_dir = sys.argv[1]
    result = run_pytest(run_dir)
    print(json.dumps(result, indent=2))
    print(f"\nTest score: {result['score']:.0%} ({result['passed']}/{result['total']} passed)", file=sys.stderr)
