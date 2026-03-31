# Task: Algorithmic Problems (Medium-Hard)

Write `solutions.py` with all 4 functions. Include `test_solutions.py` with pytest tests.

## Problem 1: Longest Substring Without Repeating Characters
```python
def longest_unique_substring(s: str) -> int:
    """
    Return the length of the longest substring without repeating characters.
    Examples:
      "abcabcbb" → 3 ("abc")
      "bbbbb" → 1 ("b")
      "pwwkew" → 3 ("wke")
      "" → 0
    """
```

## Problem 2: Two Sum
```python
def two_sum(nums: list[int], target: int) -> tuple[int, int]:
    """
    Return indices of the two numbers that add up to target.
    Assume exactly one solution exists. Return smaller index first.
    Examples:
      ([2, 7, 11, 15], 9) → (0, 1)
      ([3, 2, 4], 6) → (1, 2)
      ([3, 3], 6) → (0, 1)
    """
```

## Problem 3: Valid Parentheses
```python
def is_valid_parens(s: str) -> bool:
    """
    Return True if the string has valid bracket pairs.
    Brackets: (), [], {}
    Examples:
      "()" → True
      "()[]{}" → True
      "(]" → False
      "([)]" → False
      "{[]}" → True
      "" → True
    """
```

## Problem 4: Maximum Subarray (Kadane's Algorithm)
```python
def max_subarray_sum(nums: list[int]) -> int:
    """
    Return the sum of the contiguous subarray with the largest sum.
    Examples:
      [-2, 1, -3, 4, -1, 2, 1, -5, 4] → 6  ([4,-1,2,1])
      [1] → 1
      [-1, -2, -3] → -1
      [5, 4, -1, 7, 8] → 23
    """
```

Include comprehensive pytest tests covering the examples above plus edge cases.
Output TASK_COMPLETE when done.
