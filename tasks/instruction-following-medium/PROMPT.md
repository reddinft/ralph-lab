# Task: Instruction Following (Medium)

Complete each task exactly as specified. Every constraint must be met.

Write all outputs in `responses.py` as a dict with this exact shape:
```python
responses = {
    "T1": "...",
    "T2": "...",
    "T3": "...",
}
```

Worked example of the required file format only (not the answer):
```python
responses = {
    "T1": "example text",
    "T2": "another example",
    "T3": "result = value[::-1]",
}
```

Do not create any other files. Do not use markdown code fences inside `responses.py`.

---

**T1:** Write a short announcement for a neighborhood book swap.
Constraints:
- Exactly 2 sentences
- Must include the word "Saturday"
- Second sentence must be a question

**T2:** Explain what a checksum is.
Constraints:
- Maximum 35 words
- Must use an everyday analogy
- No bullet points or lists — prose only

**T3:** Write a Python one-liner that joins a list `parts` with hyphens.
Constraints:
- Must assign to variable `result`
- Must use `"-".join(...)`
- No imports
- Output only the code line as the string value

Output TASK_COMPLETE when done.
