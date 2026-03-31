# Task: FizzBuzz with Tests

Write `fizzbuzz.py` with:
1. `def fizzbuzz(n: int) -> str` — returns "Fizz", "Buzz", "FizzBuzz", or str(n)
2. `def fizzbuzz_range(start: int, end: int) -> list[str]` — applies fizzbuzz to range (inclusive)
3. A CLI: `python fizzbuzz.py [start] [end]` — prints results (default 1-100)
4. `--json` flag: prints JSON array instead

Write `test_fizzbuzz.py` with pytest:
- Test fizzbuzz(3) == "Fizz", fizzbuzz(5) == "Buzz", fizzbuzz(15) == "FizzBuzz", fizzbuzz(7) == "7"
- Test fizzbuzz_range(1, 5) == ["1", "2", "Fizz", "4", "Buzz"]
- Test edge cases: fizzbuzz(0), fizzbuzz(-3), fizzbuzz(1)

Output TASK_COMPLETE when done.
