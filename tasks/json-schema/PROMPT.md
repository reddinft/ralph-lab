# Task: JSON Schema Generation

Generate valid JSON objects that conform to each schema description. Write your output in `output.json` as a top-level dict with keys "E1" through "E4".

---

**E1 — E-commerce Product**
Generate a JSON object for a product listing with:
- `id`: integer
- `name`: string (non-empty)
- `category`: one of ["Electronics", "Clothing", "Books", "Home", "Sports"]
- `price`: number (> 0, max 2 decimal places)
- `in_stock`: boolean
- `tags`: array of strings (2–5 items)
- `dimensions`: object with `width`, `height`, `depth` (all numbers, in cm)

**E2 — User Profile**
Generate a JSON object for a user with:
- `user_id`: string (UUID format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
- `username`: string (3–20 chars, alphanumeric + underscore only)
- `email`: string (valid email format)
- `age`: integer (18–120)
- `preferences`: object with:
  - `theme`: "light" or "dark"
  - `notifications`: boolean
  - `language`: ISO 639-1 code (e.g. "en", "fr")
- `created_at`: ISO 8601 datetime string

**E3 — API Error Response**
Generate a JSON object representing an API error with:
- `error`: object with:
  - `code`: integer (HTTP status code)
  - `type`: string in SCREAMING_SNAKE_CASE
  - `message`: human-readable string
  - `details`: array of objects, each with `field` (string) and `issue` (string)
- `request_id`: string
- `timestamp`: ISO 8601 datetime string

**E4 — Batch Processing Result**
Generate a JSON object for a batch job result with:
- `job_id`: string
- `status`: one of ["pending", "running", "completed", "failed"]
- `total_items`: integer (> 0)
- `processed`: integer (0 to total_items)
- `failed_items`: array of objects, each with `item_id` (string) and `reason` (string)
- `started_at`: ISO 8601 datetime or null
- `completed_at`: ISO 8601 datetime or null (null if not complete)
- `metadata`: object (any additional key-value pairs, at least 2)

Output TASK_COMPLETE when done.
