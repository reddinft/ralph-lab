# Task: CSV Pipeline with Validation and Aggregation

Build a small data pipeline in Python. No external libraries beyond the standard library.

## Deliverables

### `csv_pipeline.py`
A module with the following:

#### 1. `load_csv(path: str) -> list[dict]`
Load a CSV file, returning a list of dicts (header row as keys). Strip whitespace from keys and values.

#### 2. `validate_rows(rows: list[dict], schema: dict) -> tuple[list[dict], list[dict]]`
Validate rows against a schema. Return `(valid_rows, invalid_rows)`.

Schema format:
```python
schema = {
    "name": {"type": "str", "required": True},
    "age":  {"type": "int", "required": True, "min": 0, "max": 150},
    "score": {"type": "float", "required": False, "min": 0.0, "max": 100.0},
}
```
Rules:
- `required: True` → field must be present and non-empty
- `type` → attempt to cast; if cast fails, row is invalid. Include reason in invalid row as `"_error"` key.
- `min` / `max` → numeric bounds check (after casting)
- Invalid rows get an added `"_error"` key explaining why

#### 3. `aggregate(rows: list[dict], group_by: str, metric: str, fn: str) -> dict`
Group rows by `group_by` field, compute `fn` on `metric` field. Return `{group_value: result}`.
Support `fn` values: `"sum"`, `"mean"`, `"min"`, `"max"`, `"count"`.
Skip rows where `metric` field is missing or non-numeric.

#### 4. `save_csv(rows: list[dict], path: str) -> None`
Write list of dicts to CSV. All keys from all rows as header (union, sorted).

#### 5. CLI: `python csv_pipeline.py <input.csv> --schema <schema.json> --group-by <field> --metric <field> --fn <sum|mean|min|max|count>`
Print aggregation results as JSON to stdout. Print validation summary to stderr:
`Validated: {n_valid} valid, {n_invalid} invalid rows`

### `test_csv_pipeline.py`
Pytest tests covering:
- `load_csv`: normal case, missing file raises `FileNotFoundError`, empty file returns `[]`
- `validate_rows`: valid row passes, missing required field fails, bad type fails, out-of-range fails
- `aggregate`: sum, mean, count; missing metric field skipped; unknown group value handled
- `save_csv`: round-trip (save then load returns same data)
- At least 12 test functions total

## Constraints
- Standard library only (`csv`, `json`, `argparse`, `pathlib`, `statistics` are fine)
- No `pandas`, `numpy`, or other third-party packages
- All functions must have type annotations
- `validate_rows` must return a tuple (not a single list)

Output TASK_COMPLETE when done.
