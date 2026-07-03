# SQL Window Functions

Write SQL queries using window functions on:

```sql
CREATE TABLE sales (id INT, salesperson_id INT, amount DECIMAL, sale_date DATE, region VARCHAR);
CREATE TABLE salespersons (id INT, name VARCHAR, team VARCHAR, hire_date DATE);
```

Q1) Rank salespersons by total sales within each region.
Q2) For each salesperson, show their sales and the previous month's sales (LAG).
Q3) Running total of sales ordered by sale_date.
Q4) Salespersons whose last-30-day sales are above the 75th percentile for their region.
Q5) Each sale with the 3-sale moving average for that salesperson.

Write Q1–Q5 to `queries.sql`. Then output TASK_COMPLETE.
