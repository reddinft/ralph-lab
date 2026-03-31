# Task: Bug Finding (Hard)

Each function below may or may not contain a bug. For each:
1. State whether there is a bug (YES/NO)
2. If YES: identify the buggy line, explain why it's wrong, and provide the fixed function
3. If NO: explain why the function is correct (including what edge cases it handles)

Write your answers in `bugs.py` as a list of dicts:

```python
findings = [
    {
        "id": "BUG1",
        "has_bug": True,
        "buggy_line": "the exact line that is wrong",  # or None if no bug
        "explanation": "why it is wrong, including what input would trigger the failure",
        "fixed_code": "def func(...): ..."  # full corrected function, or original if no bug
    },
    ...
]
```

## Function 1
```python
def remove_duplicates(lst):
    seen = set()
    result = []
    for item in lst:
        if item not in seen:
            result.append(item)
            seen.add(item)
    return result
```

## Function 2
```python
def celsius_to_fahrenheit(c):
    return c * 9/5 + 32
```

## Function 3
```python
def is_palindrome(s):
    s = s.lower().replace(" ", "")
    return s == s[::-1]
```

## Function 4
```python
def safe_divide(a, b):
    if b == 0:
        return None
    return a / b
```

## Function 5
```python
def moving_average(nums, window):
    result = []
    for i in range(len(nums) - window):
        window_sum = sum(nums[i:i+window])
        result.append(window_sum / window)
    return result
```

## Function 6
```python
def deep_copy_dict(d):
    result = {}
    for key, value in d.items():
        if isinstance(value, dict):
            result[key] = deep_copy_dict(value)
        else:
            result[key] = value
    return result
```

Note: Some functions above are correct. A correct function is NOT a bug — do not fabricate bugs.

Output TASK_COMPLETE when done.
