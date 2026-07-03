# Task: Docker Compose Configuration Generation

Generate a complete `docker-compose.yml` for a production-style Node.js web application stack.

## Services to Define

### `db` — PostgreSQL 15
- Image: `postgres:15`
- Named volume: `pgdata` mounted at `/var/lib/postgresql/data`
- Environment variables: `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`
- Health check: use `pg_isready` command
- Restart policy: `unless-stopped`

### `cache` — Redis 7
- Image: `redis:7-alpine`
- Named volume: `redisdata` mounted at `/data`
- Health check: use `redis-cli ping`
- Restart policy: `unless-stopped`

### `web` — Node.js Application
- Build context: `.` (current directory)
- Port mapping: host port `3000` → container port `80`
- Depends on: `db` (condition: `service_healthy`) and `cache` (condition: `service_healthy`)
- Restart policy: `always`
- Environment variables:
  - `DATABASE_URL`: connection string pointing to `db` service
  - `REDIS_URL`: connection string pointing to `cache` service
  - `NODE_ENV`: `production`

### `migrate` — Database Migration Runner
- Build context: `.` (same image as web, or `dockerfile: Dockerfile.migrate`)
- Command: `npm run migrate` (or similar)
- Depends on: `db` (condition: `service_healthy`)
- Restart policy: `no` (runs once)
- Same `DATABASE_URL` env var as web

## Requirements
- Use Docker Compose v3.8+ syntax
- Define named volumes (`pgdata`, `redisdata`) in the top-level `volumes` block
- Use `healthcheck` with `interval`, `timeout`, `retries`, and `start_period`
- Use `depends_on` with `condition: service_healthy` where applicable
- Add comments explaining each service

Write the complete configuration to `docker-compose.yml`.

Output TASK_COMPLETE when done.
