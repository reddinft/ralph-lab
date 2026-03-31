# Task: Schema Repair

Repair each invalid Python data structure so it conforms to the specification.

**IMPORTANT:**
- Write Python data structures only — NOT JSON
- Use Python syntax: `True`/`False`, `None`, regular Python strings
- Preserve the original intent where possible
- Make the smallest reasonable change set needed to become valid
- Output only the repaired structures, not explanations

Write ALL outputs in a single file called `output.py`:

```python
E1 = { ... }
E2 = { ... }
E3 = { ... }
E4 = { ... }
```

---

## E1 — Product Listing
Repair this invalid object:
```python
{
    "id": "101",
    "name": "",
    "category": "Gadgets",
    "price": "19.999",
    "in_stock": "yes",
    "tags": ["sale"],
    "dimensions": {"width": 10, "height": "5", "depth": -2}
}
```
Valid rules:
- `id`: integer
- `name`: non-empty string
- `category`: one of ["Electronics", "Clothing", "Books", "Home", "Sports"]
- `price`: float > 0, max 2 decimal places
- `in_stock`: bool
- `tags`: list of 2–5 strings
- `dimensions`: dict with keys `width`, `height`, `depth` (all positive floats, in cm)

## E2 — User Record
Repair this invalid object:
```python
{
    "user_id": "12345",
    "username": "mia-chen",
    "email": "mia.example.com",
    "age": 16,
    "preferences": {
        "theme": "blue",
        "notifications": "true",
        "language": "eng"
    },
    "created_at": "03/27/2026"
}
```
Valid rules:
- `user_id`: string in UUID format (xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
- `username`: string, 3–20 chars, alphanumeric + underscore only
- `email`: valid email format string
- `age`: int between 18 and 120
- `preferences.theme`: "light" or "dark"
- `preferences.notifications`: bool
- `preferences.language`: 2-letter ISO 639-1 code string
- `created_at`: ISO 8601 datetime string

## E3 — API Error
Repair this invalid object:
```python
{
    "error": {
        "code": "404",
        "type": "not_found",
        "message": ["Missing resource"],
        "details": {"field": "id", "issue": "unknown"}
    },
    "request_id": 999,
    "timestamp": "yesterday"
}
```
Valid rules:
- `error.code`: int (HTTP status code)
- `error.type`: string in SCREAMING_SNAKE_CASE
- `error.message`: human-readable string
- `error.details`: list of dicts, each with `field` (str) and `issue` (str)
- `request_id`: string
- `timestamp`: ISO 8601 datetime string

## E4 — Batch Job Result
Repair this invalid object:
```python
{
    "job_id": 77,
    "status": "done",
    "total_items": 0,
    "processed": 12,
    "failed_items": {"item_id": "A1", "reason": "timeout"},
    "started_at": 123,
    "completed_at": False,
    "metadata": {"source": "import"}
}
```
Valid rules:
- `job_id`: string
- `status`: one of ["pending", "running", "completed", "failed"]
- `total_items`: int > 0
- `processed`: int between 0 and total_items
- `failed_items`: list of dicts with `item_id` (str) and `reason` (str)
- `started_at`: ISO 8601 string or `None`
- `completed_at`: ISO 8601 string or `None`
- `metadata`: dict with at least 2 arbitrary key-value pairs

Output TASK_COMPLETE when done.
