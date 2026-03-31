# Task: Bug Finding (Fix Only)

Each function below contains exactly one bug. The intended behaviour is described for you.
Your job is to provide the corrected function only.

Do **not** explain the bug. Do **not** include any prose outside the required structure.

Write your answers in `fixes.py` as a list of dicts:

```python
fixes = [
    {
        "id": "BUG1",
        "fixed_code": "def func(...): ..."  # full corrected function
    },
    ...
]
```

## Bug 1
This function should return the last item in a non-empty list.
```python
def last_item(items):
    return items[len(items)]
```

## Bug 2
This function should return `True` for even integers and `False` for odd integers.
```python
def is_even(n):
    return n % 2 == 1
```

## Bug 3
This function should preserve empty CSV fields instead of dropping them.
```python
def parse_csv_line(line):
    return [part.strip() for part in line.split(",") if part]
```

## Bug 4
This function should return the provided default only when the key is missing.
Existing falsey values such as `0`, `False`, or `""` must be preserved.
```python
def safe_get(mapping, key, default=None):
    return mapping[key] if mapping[key] else default
```

## Bug 5
This function should count all lowercase vowels in a string.
```python
def count_vowels(text):
    return sum(1 for ch in text if ch in "aeiouy")
```

Output TASK_COMPLETE when done.
