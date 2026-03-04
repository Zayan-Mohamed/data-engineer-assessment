-- Index on category for grouping and aggregation
CREATE INDEX idx_sales_category ON sales_transactions(category);

-- Index on created_date for time-series grouping
CREATE INDEX idx_sales_date ON sales_transactions(created_date);

-- Index on country for grouping
CREATE INDEX idx_sales_country ON sales_transactions(country);
