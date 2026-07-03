# Task: Zod Schema Generation

Generate a Zod validation schema (TypeScript) for a **user registration form**. Write the schema to `validation.ts`.

## Schema Fields

### `email`
- Must be a valid email address format
- Use `z.string().email()`

### `password`
- Minimum 8 characters
- Must contain at least one uppercase letter
- Must contain at least one lowercase letter
- Must contain at least one number
- Must contain at least one special character (e.g. `!@#$%^&*`)
- Use `.regex()` with appropriate patterns or `.refine()` with custom checks

### `confirmPassword`
- Must match the `password` field
- Use `.refine()` at the schema level to cross-validate

### `username`
- Between 3 and 20 characters
- Only alphanumeric characters and underscores allowed
- Use `.regex(/^[a-zA-Z0-9_]+$/)`

### `dateOfBirth`
- Must be a valid date (use `z.string().datetime()` or `z.coerce.date()`)
- User must be at least 18 years old at time of validation
- Use `.refine()` to check age

### `phoneNumber`
- Optional field
- If provided, must match E.164 format: `+` followed by 7–15 digits
- Use `z.string().regex().optional()`

### `termsAccepted`
- Boolean
- Must be `true` (user must accept terms)
- Use `.refine(val => val === true)`

### `role`
- Enum: `user` | `admin`
- Default value: `user`
- Use `z.enum(['user', 'admin']).default('user')`

## Exports Required
- Export the schema as `registrationSchema`
- Export the inferred TypeScript type as `RegistrationFormData` using `z.infer<typeof registrationSchema>`

## Requirements
- Import `z` from `'zod'`
- Use `.refine()` for cross-field validation (confirmPassword matches password)
- Add descriptive error messages to each validation rule

Write the complete schema to `validation.ts`.

Output TASK_COMPLETE when done.
