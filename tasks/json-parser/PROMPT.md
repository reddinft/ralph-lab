# Task: Resilient JSON Parser

Write a Python module called `parser.py` that:
1. Parses JSON from a string, file path, or URL (use requests for URLs)
2. Handles malformed JSON gracefully (returns None + logs the error, doesn't crash)
3. Supports an optional schema validation (dict of key→type pairs)
4. Has a CLI: `python parser.py <input> [--schema '{"key": "str"}']`
5. Includes tests for happy path, malformed JSON, and schema validation

When complete, output TASK_COMPLETE.
