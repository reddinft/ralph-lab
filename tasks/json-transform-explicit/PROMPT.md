# Task: JSON Transformer (Explicit)

Write a Python module `json_transform.py` and a pytest file `test_json_transform.py`.

Implement these functions exactly:

1. `def flatten(d: dict, sep: str = ".") -> dict`
   - Flattens nested dicts with dot notation
   - Leave non-dict values (including lists) as leaf values
   - Example: `{"a": {"b": 1}, "x": [1, 2]}` → `{"a.b": 1, "x": [1, 2]}`

2. `def unflatten(d: dict, sep: str = ".") -> dict`
   - Reverse of `flatten`
   - Example: `{"a.b": 1, "a.c": 2}` → `{"a": {"b": 1, "c": 2}}`

3. `def filter_keys(d: dict, keys: list, sep: str = ".") -> dict`
   - Return a new dict containing only the requested keys
   - Supports both top-level keys and dot-notation paths
   - Ignore missing keys silently
   - Example: `filter_keys({"a": {"b": 1, "c": 2}, "x": 3}, ["a.b", "x"])` → `{"a": {"b": 1}, "x": 3}`

4. `def rename_keys(d: dict, mapping: dict) -> dict`
   - Rename top-level keys only
   - Keys not in the mapping stay unchanged
   - Example: `rename_keys({"old": 1, "keep": 2}, {"old": "new"})` → `{"new": 1, "keep": 2}`

5. `def deep_merge(base: dict, override: dict) -> dict`
   - Deep merge two dicts
   - Recurse only when both values are dicts
   - Otherwise, the override value wins
   - Example: `deep_merge({"a": {"x": 1}, "b": 2}, {"a": {"y": 3}, "b": 9})` → `{"a": {"x": 1, "y": 3}, "b": 9}`

## Test requirements

Write pytest tests that cover:
- basic behaviour for every function
- empty dict input
- nested dict input
- missing keys for `filter_keys`
- a merge conflict where one side has a dict and the other side has a non-dict

Keep the implementation readable and dependency-free.

Output TASK_COMPLETE when done.
