# SQL Simple Select

Write SQL queries using this schema:

```sql
CREATE TABLE employees (id INT, name VARCHAR, department VARCHAR, salary DECIMAL, hire_date DATE, manager_id INT);
CREATE TABLE departments (id INT, name VARCHAR, budget DECIMAL, location VARCHAR);
```

Tasks:

Q1) Select all employees in 'Engineering'.
Q2) Find employees with salary > 75000.
Q3) List employees hired after 2020-01-01, ordered by hire_date ASC.
Q4) Count employees per department.
Q5) Find the employee with the highest salary.

Write labelled Q1–Q5 to `queries.sql`. Then output TASK_COMPLETE.
