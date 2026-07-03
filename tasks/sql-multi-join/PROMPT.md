# SQL Multi-Table Join

Write SQL queries using:

```sql
CREATE TABLE products (id INT, name VARCHAR, category VARCHAR, supplier_id INT, cost DECIMAL, price DECIMAL);
CREATE TABLE suppliers (id INT, name VARCHAR, country VARCHAR, rating DECIMAL);
CREATE TABLE inventory (product_id INT, warehouse_id INT, quantity INT, last_restocked DATE);
CREATE TABLE warehouses (id INT, name VARCHAR, city VARCHAR, capacity INT);
```

Q1) Product names with supplier country and total inventory across all warehouses.
Q2) Products from suppliers with rating > 4.0 that have inventory below 10 units.
Q3) Per category: total inventory value and the top supplier country.
Q4) Warehouses storing products from more than 3 different countries.
Q5) Top 5 most profitable products (price-cost) with supplier name and total inventory.

Write Q1–Q5 to `queries.sql`. Then output TASK_COMPLETE.
