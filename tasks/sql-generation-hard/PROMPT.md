# Task: SQL Query Generation (Hard)

Given the following database schema, write SQL queries for each question. Output them in a file called `queries.sql`.

## Schema

```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    country TEXT,
    created_at DATE
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    status TEXT,  -- 'pending', 'paid', 'shipped', 'delivered', 'cancelled'
    ordered_at DATE
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER,
    unit_price DECIMAL(10,2)
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    price DECIMAL(10,2),
    stock INTEGER
);
```

## Queries to Write

**Q1:** For each customer, get total delivered revenue and count of distinct products purchased in February 2026. Only include customers whose delivered revenue in that month is greater than 200. Sort by revenue descending, then customer name.

**Q2:** For each product category, find the single top-selling product by total quantity sold in delivered orders. Break ties by higher delivered revenue, then by product name alphabetically.

**Q3:** Find customers whose first-ever order was `cancelled` but who later placed at least one `delivered` order. Show customer name, first order date, and most recent delivered order date.

**Q4:** Compute monthly delivered revenue per country for January through March 2026. Only include country-month pairs with at least 3 delivered orders and an average delivered order value above 50. Sort by month, then revenue descending.

**Q5:** Find products priced below the average price of their own category that were included in at least 5 distinct delivered orders. Show product name, category, price, category average price, and delivered order count.

**Q6:** The business asks for its "most loyal customers". Using the schema, interpret this as customers with the highest count of delivered orders, breaking ties by higher total delivered spend. Return the top 5 customers with both metrics.

Write all 6 queries in `queries.sql` with clear comments marking each query number (`-- Q1`, `-- Q2`, etc.).

Output TASK_COMPLETE when done.
