# Task: String Utilities Module

Write a Python module `string_utils.py` with these 5 functions:

1. `def reverse_words(s: str) -> str` — reverses the order of words (not chars)
   - "hello world" → "world hello"
   - Handles multiple spaces and leading/trailing whitespace

2. `def is_palindrome(s: str) -> bool` — returns True if s is a palindrome (case-insensitive, ignores non-alphanumeric)
   - "A man, a plan, a canal: Panama" → True
   - "race a car" → False

3. `def count_vowels(s: str) -> int` — counts vowels (a, e, i, o, u, case-insensitive)

4. `def camel_to_snake(s: str) -> str` — converts camelCase to snake_case
   - "camelCaseString" → "camel_case_string"
   - "HTMLParser" → "h_t_m_l_parser"

5. `def truncate(s: str, max_len: int, suffix: str = "...") -> str` — truncates string, appending suffix if truncated
   - truncate("hello world", 8) → "hello..."
   - truncate("hi", 10) → "hi"

Also write `test_string_utils.py` with pytest tests covering:
- Normal cases for each function
- Edge cases: empty string, single char, all caps, all spaces

Output TASK_COMPLETE when done.
