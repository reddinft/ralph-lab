# Task: Instruction Following (Constrained Generation)

Complete each task **exactly** as specified. Every constraint counts.

Write all outputs in a file called `responses.py` as a dict:
```python
responses = {
    "T1": "...",
    "T2": "...",
    ...
}
```

---

**T1:** Write a product description for a coffee mug.
Constraints:
- Exactly 3 sentences
- Must include the word "morning"
- Must end with a question

**T2:** Explain what a REST API is.
Constraints:
- Maximum 50 words
- Must use a real-world analogy
- No bullet points or lists — prose only

**T3:** Write a Python one-liner that reverses a string `s`.
Constraints:
- Must use slice notation
- Must be assigned to variable `result`
- No imports

**T4:** List exactly 5 programming languages, one per line.
Constraints:
- Each line must start with a number and period (e.g. "1.")
- Must include at least one language created after 2010
- Must include Python

**T5:** Write a haiku about debugging code.
Constraints:
- Exactly 3 lines
- Syllable pattern: 5-7-5
- Must mention an error or bug

**T6:** Summarise the plot of a book in exactly 2 sentences.
Constraints:
- Must be a real, well-known book
- First sentence introduces the protagonist
- Second sentence describes the central conflict

Output TASK_COMPLETE when done.
