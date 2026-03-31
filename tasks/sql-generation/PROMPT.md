# Task: SQL Query Generation

Given the following database schema, write SQL queries for each question. Output them in a file called `queries.sql`.

## Schema

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    age INTEGER,
    country TEXT,
    created_at DATE
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    product TEXT,
    amount DECIMAL(10,2),
    status TEXT,  -- 'pending', 'shipped', 'delivered', 'cancelled'
    ordered_at DATE
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT,
    price DECIMAL(10,2),
    stock INTEGER
);
```

## Queries to Write

**Q1:** Get all users from Australia, ordered by name alphabetically.

**Q2:** Count how many orders each user has made. Show user name and order count. Only include users with at least 1 order.

**Q3:** Find the top 3 most expensive products in the 'Electronics' category.

**Q4:** Get the total revenue (sum of amount) for all 'delivered' orders in the last 30 days. Assume today is 2026-03-23.

**Q5:** Find users who have never placed an order.

**Q6:** Get the average order amount per country, but only for countries with more than 5 orders. Sort by average amount descending.

**Q7:** Find all products with stock below 10 that have been ordered at least once. Show product name, stock, and total times ordered.

**Q8:** Get the most recent order for each user, showing user name, product, amount, and date.

Write all 8 queries in `queries.sql` with clear comments marking each query number (-- Q1, -- Q2, etc.).

Output TASK_COMPLETE when done.
