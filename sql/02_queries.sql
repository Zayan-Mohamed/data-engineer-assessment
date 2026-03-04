-- Query 1: Top 10 categories by revenue
EXPLAIN ANALYZE
SELECT category, SUM(price) as total_revenue
FROM sales_transactions
GROUP BY category
ORDER BY total_revenue DESC
LIMIT 10;

-- Query 2: Monthly growth analysis (Revenue by month)
EXPLAIN ANALYZE
SELECT DATE_TRUNC('month', created_date) as sales_month, SUM(price) as monthly_revenue
FROM sales_transactions
GROUP BY sales_month
ORDER BY sales_month;

-- Query 3: Average rating by country
EXPLAIN ANALYZE
SELECT country, AVG(rating) as avg_rating
FROM sales_transactions
WHERE rating IS NOT NULL
GROUP BY country
ORDER BY avg_rating DESC;
