# SQL Data Modification

Write SQL data modification statements using:

```sql
CREATE TABLE inventory (product_id INT PRIMARY KEY, name VARCHAR, quantity INT, reorder_level INT, unit_cost DECIMAL, last_updated TIMESTAMP);
CREATE TABLE price_history (id INT, product_id INT, old_price DECIMAL, new_price DECIMAL, changed_at TIMESTAMP, changed_by VARCHAR);
CREATE TABLE suppliers (id INT, name VARCHAR, reliability_score DECIMAL, last_order_date DATE);
```

Q1) Insert 3 new products with realistic data.
Q2) Update quantity += 100 and last_updated = NOW() for all products where quantity < reorder_level.
Q3) Delete price_history records older than 1 year only for products with quantity > 500.
Q4) UPSERT: insert new inventory record or update quantity if product exists.
Q5) Update supplier reliability_score: decrease by 0.5 if last_order_date > 90 days ago, minimum 1.0.

Write Q1–Q5 to `queries.sql`. Then output TASK_COMPLETE.
