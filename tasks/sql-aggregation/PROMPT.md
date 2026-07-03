# SQL Aggregation

Write SQL queries using:

```sql
CREATE TABLE orders (id INT, customer_id INT, amount DECIMAL, status VARCHAR, created_at TIMESTAMP);
CREATE TABLE customers (id INT, name VARCHAR, email VARCHAR, country VARCHAR, created_at DATE);
CREATE TABLE order_items (id INT, order_id INT, product_id INT, quantity INT, unit_price DECIMAL);
```

Q1) Total revenue per country.
Q2) Customers with more than 5 orders.
Q3) Average order value per month in 2023.
Q4) Top 3 products by total quantity sold.
Q5) Countries where average order value exceeds $200.

Write Q1–Q5 to `queries.sql`. Then output TASK_COMPLETE.
