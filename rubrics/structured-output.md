# Structured Output Task Rubric

Score each dimension 0-10:

**Correctness (40%):** Does the output conform to the required format and schema? Is the structure valid (valid YAML/JSON/TypeScript/SQL DDL/OpenAPI spec)? Are required fields present and correctly typed?

**Completeness (20%):** Are all required sections, fields, and components present? Nothing missing from the spec?

**Quality (20%):** Is the output well-structured, idiomatic for the format, and following best practices? Good naming conventions, appropriate use of optional fields, sensible defaults?

**Robustness (20%):** Does the output handle edge cases called out in the prompt? Are constraints, validations, or constraints correctly expressed? Is it realistic and usable in production?

---

## Evaluation Notes

- **Do NOT run pytest** on structured output tasks — the output is YAML, JSON, TypeScript types, SQL DDL, or similar. There are no Python tests.
- Evaluate the submitted file content directly against the task requirements.
- A valid, complete, well-formed OpenAPI spec / Zod schema / TypeScript interface / SQL DDL should score 8-9.
- A partial or invalid structure should score 4-6.
- An empty submission or completely wrong format should score 0-2.
- Syntactic validity (parseable YAML/JSON/TS) is part of Correctness — an unparseable file caps correctness at 3.
