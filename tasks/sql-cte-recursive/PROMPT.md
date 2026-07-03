# SQL CTEs and Recursive Queries

Write SQL queries using CTEs on:

```sql
CREATE TABLE employees (id INT, name VARCHAR, manager_id INT, department VARCHAR, salary DECIMAL, level INT);
CREATE TABLE projects (id INT, name VARCHAR, lead_id INT, budget DECIMAL, start_date DATE, end_date DATE);
CREATE TABLE project_assignments (employee_id INT, project_id INT, hours_allocated INT, role VARCHAR);
```

Q1) Recursive CTE showing full org chart (id, name, manager name, depth) from CEO (manager_id IS NULL).
Q2) CTE to find employees earning more than their department average.
Q3) All employees reporting directly or indirectly to 'Sarah Chen'.
Q4) Each project's total hours, budget per hour, vs company average.
Q5) Detect circular reporting chains using recursive CTE with cycle detection.

Write Q1–Q5 to `queries.sql`. Then output TASK_COMPLETE.
