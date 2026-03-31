# Task: Bug Finding (Detect Only)

Each function below may or may not contain a bug. For each:
1. State whether there is a bug (YES/NO)
2. If YES: identify the buggy line and explain why it is wrong, including what input would reveal the failure
3. If NO: explain briefly why the function is correct

Do **not** provide fixed code.

Write your answers in `bugs.py` as a list of dicts:

```python
findings = [
    {
        "id": "BUG1",
        "has_bug": True,
        "buggy_line": "the exact line that is wrong",  # or None if no bug
        "explanation": "why it is wrong, including a triggering input or edge case"
    },
    ...
]
```

## Function 1
```python
def first_char(text):
    if text is None:
        return ""
    return text[1]
```

## Function 2
```python
def clamp(n, low, high):
    return max(low, min(n, high))
```

## Function 3
```python
def average(nums):
    return sum(nums) / (len(nums) - 1)
```

## Function 4
```python
def title_case_words(words):
    return [w.title() for w in words]
```

## Function 5
```python
def remove_prefix(text, prefix):
    if text.startswith(prefix):
        return text[len(prefix) + 1:]
    return text
```

## Function 6
```python
def pairwise(items):
    return [(items[i], items[i + 1]) for i in range(0, len(items) - 1, 2)]
```

Note: Some functions above are correct. A correct function is NOT a bug — do not fabricate bugs.

Output TASK_COMPLETE when done.
