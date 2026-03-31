# Task: Bug Finding + Explanation

Each function below contains exactly one bug. For each:
1. Identify the bug (what line/expression is wrong)
2. Explain why it's a bug
3. Provide the fixed function

Write your answers in `bugs.py` as a list of dicts:

```python
findings = [
    {
        "id": "BUG1",
        "buggy_line": "the exact line that is wrong",
        "explanation": "why it is wrong",
        "fixed_code": "def func(...): ..."  # full corrected function
    },
    ...
]
```

## Bug 1
```python
def find_max(nums):
    max_val = 0
    for n in nums:
        if n > max_val:
            max_val = n
    return max_val
```

## Bug 2
```python
def count_words(text):
    words = text.split(" ")
    return len(words)
```

## Bug 3
```python
def binary_search(arr, target):
    left, right = 0, len(arr)
    while left < right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid
    return -1
```

## Bug 4
```python
def flatten(lst):
    result = []
    for item in lst:
        if type(item) == list:
            result.extend(flatten(item))
        else:
            result.append(item)
    return result
```

## Bug 5
```python
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n)
```

Output TASK_COMPLETE when done.
