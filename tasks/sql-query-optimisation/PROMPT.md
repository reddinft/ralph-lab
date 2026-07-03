# SQL Query Optimisation

Rewrite these slow SQL queries for better performance. For each, write the optimised query AND a comment explaining the key optimisation.

Schema:

```sql
CREATE TABLE events (id INT, user_id INT, event_type VARCHAR(50), properties JSONB, created_at TIMESTAMP);
CREATE TABLE users (id INT, email VARCHAR, plan VARCHAR, created_at DATE, last_active TIMESTAMP);
-- Current indexes: events(user_id), users(email)
```

Q1 (slow): `SELECT * FROM events WHERE DATE(created_at) = '2024-01-15'`

Q2 (slow): `SELECT u.email, COUNT(e.id) FROM users u LEFT JOIN events e ON u.id = e.user_id WHERE u.plan = 'pro' GROUP BY u.email`

Q3 (slow): `SELECT * FROM events WHERE event_type LIKE '%purchase%'`

Q4 (slow): `SELECT DISTINCT user_id FROM events WHERE created_at > NOW() - INTERVAL '7 days' AND event_type = 'login'`

Q5 (slow): `SELECT u.*, (SELECT COUNT(*) FROM events WHERE user_id = u.id) as event_count FROM users u`

Write optimised Q1–Q5 with explanatory comments to `queries.sql`. Then output TASK_COMPLETE.
