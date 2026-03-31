# Task: JSON Transformer

Write a Python module `json_transform.py` with these functions:

1. `def flatten(d: dict, sep: str = ".") -> dict` — flattens nested dict with dot notation
   - `{"a": {"b": 1, "c": 2}}` → `{"a.b": 1, "a.c": 2}`
   - `{"x": {"y": {"z": 3}}}` → `{"x.y.z": 3}`

2. `def unflatten(d: dict, sep: str = ".") -> dict` — reverse of flatten
   - `{"a.b": 1, "a.c": 2}` → `{"a": {"b": 1, "c": 2}}`

3. `def filter_keys(d: dict, keys: list) -> dict` — returns new dict with only specified keys (supports dot notation for nested)
   - `filter_keys({"a": 1, "b": 2, "c": 3}, ["a", "c"])` → `{"a": 1, "c": 3}`

4. `def rename_keys(d: dict, mapping: dict) -> dict` — renames keys at top level
   - `rename_keys({"old_name": 1}, {"old_name": "new_name"})` → `{"new_name": 1}`

5. `def deep_merge(base: dict, override: dict) -> dict` — deep merges two dicts (override wins on conflicts)
   - `deep_merge({"a": {"x": 1, "y": 2}}, {"a": {"y": 3, "z": 4}})` → `{"a": {"x": 1, "y": 3, "z": 4}}`

Write `test_json_transform.py` with pytest tests for each function including edge cases (empty dict, deeply nested, key conflicts).

Output TASK_COMPLETE when done.
