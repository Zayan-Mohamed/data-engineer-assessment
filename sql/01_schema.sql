DROP TABLE IF EXISTS sales_transactions;

CREATE TABLE sales_transactions (
    transaction_id VARCHAR(50) PRIMARY KEY,
    customer_name VARCHAR(255),
    category VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
    rating INT CHECK (rating >= 1 AND rating <= 5),
    country VARCHAR(100),
    created_date DATE NOT NULL
);
