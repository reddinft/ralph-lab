# Task: Data Generation (Python Format)

Generate Python data structures that match each specification. Write ALL outputs in a single file called `output.py`.

**IMPORTANT:** Output Python dicts/lists ONLY — NOT JSON. Use Python syntax: True/False (not true/false), None (not null), regular Python strings.

```python
# output.py
E1 = { ... }
E2 = { ... }
E3 = { ... }
E4 = { ... }
```

---

**E1 — E-commerce Product**
A product listing with:
- `id`: integer
- `name`: non-empty string
- `category`: one of ["Electronics", "Clothing", "Books", "Home", "Sports"]
- `price`: float > 0, max 2 decimal places
- `in_stock`: bool
- `tags`: list of 2–5 strings
- `dimensions`: dict with keys `width`, `height`, `depth` (all floats, in cm)

**E2 — User Profile**
A user record with:
- `user_id`: string in UUID format (xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
- `username`: string, 3–20 chars, alphanumeric + underscore only
- `email`: valid email format string
- `age`: int between 18 and 120
- `preferences`: dict with:
  - `theme`: "light" or "dark"
  - `notifications`: bool
  - `language`: 2-letter ISO 639-1 code string
- `created_at`: ISO 8601 datetime string

**E3 — API Error**
An error response with:
- `error`: dict with:
  - `code`: int (HTTP status code)
  - `type`: string in SCREAMING_SNAKE_CASE
  - `message`: human-readable string
  - `details`: list of dicts, each with `field` (str) and `issue` (str)
- `request_id`: string
- `timestamp`: ISO 8601 datetime string

**E4 — Batch Job Result**
A job result with:
- `job_id`: string
- `status`: one of ["pending", "running", "completed", "failed"]
- `total_items`: int > 0
- `processed`: int between 0 and total_items
- `failed_items`: list of dicts with `item_id` (str) and `reason` (str)
- `started_at`: ISO 8601 string or None
- `completed_at`: ISO 8601 string or None
- `metadata`: dict with at least 2 arbitrary key-value pairs

Output TASK_COMPLETE when done.
