# Task: OpenAPI 3.0 Spec Generation

Generate a complete OpenAPI 3.0 specification in YAML for a **Task Management API**.

## Requirements

### Endpoints
Implement all four CRUD operations on `/tasks`:
- `POST /tasks` — Create a new task
- `GET /tasks` — List all tasks
- `GET /tasks/{id}` — Get a task by ID
- `PUT /tasks/{id}` — Update a task by ID
- `DELETE /tasks/{id}` — Delete a task by ID

### Task Schema
Each task must have the following fields:
- `id`: string (read-only, UUID)
- `title`: string (required, non-empty)
- `description`: string (optional)
- `status`: string enum — one of `pending`, `in-progress`, `done`
- `created_at`: string (ISO 8601 datetime, read-only)

### Error Responses
Include error response schemas and examples for:
- `400 Bad Request` — validation errors
- `404 Not Found` — task not found
- `500 Internal Server Error` — unexpected server errors

### Additional Requirements
- Use `components/schemas` for reusable schemas (`Task`, `TaskInput`, `ErrorResponse`)
- Include at least one request body example and one response example per operation
- Set appropriate `operationId` values
- Include API `info` block with title, version, and description

Write the complete OpenAPI spec to `api_spec.yaml`.

Output TASK_COMPLETE when done.
