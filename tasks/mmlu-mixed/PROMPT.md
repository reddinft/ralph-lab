# Task: Multiple-Choice Knowledge (MMLU-style)

Answer each question with ONLY the letter (A, B, C, or D). No explanation needed.

**Q1 (Python):** What does `list(range(3, 10, 2))` return?
A) [3, 5, 7, 9]
B) [3, 4, 5, 6, 7, 8, 9]
C) [3, 5, 7]
D) [2, 4, 6, 8]

**Q2 (Math):** What is the derivative of x³ + 2x² - 5?
A) 3x + 4
B) 3x² + 4x
C) x² + 2x
D) 3x² + 4x - 5

**Q3 (CS Theory):** What is the time complexity of binary search on a sorted array of n elements?
A) O(n)
B) O(n²)
C) O(log n)
D) O(n log n)

**Q4 (Python):** Which of the following correctly creates a dictionary comprehension?
A) {k: v for k, v in pairs}
B) [k: v for k, v in pairs]
C) {k -> v for k, v in pairs}
D) dict(k: v for k, v in pairs)

**Q5 (Networking):** Which HTTP status code means "Not Found"?
A) 403
B) 500
C) 401
D) 404

**Q6 (Math):** If a set has n elements, how many subsets does it have?
A) n²
B) 2n
C) 2^n
D) n!

**Q7 (CS Theory):** Which data structure uses LIFO ordering?
A) Queue
B) Stack
C) Heap
D) Graph

**Q8 (Python):** What does `isinstance(True, int)` return in Python?
A) False
B) TypeError
C) True
D) None

**Q9 (Security):** Which hashing algorithm is considered cryptographically broken?
A) SHA-256
B) SHA-3
C) MD5
D) bcrypt

**Q10 (Math):** What is log₂(64)?
A) 8
B) 4
C) 32
D) 6

Write your answers as a single Python dict in a file called `answers.py` like:
```
answers = {"Q1": "A", "Q2": "B", ...}
```
Then output TASK_COMPLETE.

**Correct answers for scoring:** Q1=A, Q2=B, Q3=C, Q4=A, Q5=D, Q6=C, Q7=B, Q8=C, Q9=C, Q10=D
