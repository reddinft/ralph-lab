# Task: SQL DDL Schema Generation

Generate SQL `CREATE TABLE` statements for a **hospital management system**. Write all DDL to `schema.sql`.

## Tables to Create

### `patients`
- `id`: primary key (SERIAL or UUID)
- `first_name`: VARCHAR, NOT NULL
- `last_name`: VARCHAR, NOT NULL
- `date_of_birth`: DATE, NOT NULL
- `email`: VARCHAR, UNIQUE
- `phone`: VARCHAR
- `created_at`: TIMESTAMP, default now()

### `doctors`
- `id`: primary key
- `first_name`: VARCHAR, NOT NULL
- `last_name`: VARCHAR, NOT NULL
- `specialisation`: VARCHAR, NOT NULL
- `email`: VARCHAR, UNIQUE, NOT NULL
- `phone`: VARCHAR
- `created_at`: TIMESTAMP, default now()

### `appointments`
- `id`: primary key
- `patient_id`: foreign key → `patients.id` (CASCADE on delete)
- `doctor_id`: foreign key → `doctors.id` (CASCADE on delete)
- `scheduled_at`: TIMESTAMP, NOT NULL
- `status`: enum — `scheduled` | `completed` | `cancelled` | `no_show` (use CHECK constraint or custom type)
- `notes`: TEXT (optional)
- `created_at`: TIMESTAMP, default now()

### `prescriptions`
- `id`: primary key
- `appointment_id`: foreign key → `appointments.id` (CASCADE on delete)
- `medication_name`: VARCHAR, NOT NULL
- `dosage`: VARCHAR, NOT NULL
- `frequency`: VARCHAR, NOT NULL
- `duration_days`: INTEGER, NOT NULL
- `notes`: TEXT (optional)
- `created_at`: TIMESTAMP, default now()

## Requirements
- Use PostgreSQL-compatible syntax
- Add `NOT NULL` constraints where appropriate
- Add indexes on all foreign key columns
- Include a comment block at the top with a brief description
- Tables must be created in dependency order (no FK reference before table exists)

Write the complete DDL to `schema.sql`.

Output TASK_COMPLETE when done.
