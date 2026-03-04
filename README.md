# Associate Data Engineer — Technical Assessment

**📺 [Click Here to Watch the Video Walkthrough](https://youtu.be/BW7djf6_BIk)**

## Overview

This repository contains a production-style **ETL (Extract, Transform, Load) pipeline** developed as part of a Data Engineering technical assessment. The pipeline ingests a synthetically generated sales dataset (~12,500 records), applies a series of data quality and transformation rules, persists the cleaned data to a **PostgreSQL** relational database, and archives the final dataset to **AWS S3** for downstream consumption.

---

## Technology Stack

| Component          | Technology           |
| ------------------ | -------------------- |
| Language           | Python 3.x           |
| Data Processing    | Pandas               |
| Database           | PostgreSQL           |
| Cloud Storage      | AWS S3 (via `boto3`) |
| ORM / DB Connector | SQLAlchemy, psycopg2 |
| Data Generation    | Faker                |
| Environment Config | python-dotenv        |

---

## Project Structure

```
.
├── generate_mock_data.py   # Synthetic dataset generator (12,000 base records + 500 duplicates)
├── run_pipeline.py         # Main ETL orchestration script
├── requirements.txt        # Python dependency manifest
├── sql/
│   ├── 01_schema.sql       # Table DDL for sales_transactions
│   ├── 02_queries.sql      # Analytical queries with EXPLAIN ANALYZE
│   └── 03_indexes.sql      # B-Tree index definitions for query optimization
└── data/
    ├── raw_sales_data.csv      # Generated raw input data (git-ignored)
    └── rejected_records.csv    # Records failing validation (git-ignored)
```

---

## Dataset Schema

The pipeline operates on the `sales_transactions` table with the following schema:

| Column           | Type            | Constraints                      |
| ---------------- | --------------- | -------------------------------- |
| `transaction_id` | `VARCHAR(50)`   | Primary Key                      |
| `customer_name`  | `VARCHAR(255)`  | Nullable                         |
| `category`       | `VARCHAR(100)`  | NOT NULL                         |
| `price`          | `DECIMAL(10,2)` | NOT NULL, CHECK (`price >= 0`)   |
| `rating`         | `INT`           | CHECK (`rating BETWEEN 1 AND 5`) |
| `country`        | `VARCHAR(100)`  | Nullable                         |
| `created_date`   | `DATE`          | NOT NULL                         |

---

## ETL Pipeline Stages

### 1. Extract

Raw data is read from `data/raw_sales_data.csv` into a Pandas DataFrame.

### 2. Transform

The following data quality operations are applied sequentially:

- **Deduplication:** Exact duplicate rows are removed.
- **Standardisation:** Country names are normalised to title case; missing `customer_name` values are replaced with `'Unknown Customer'`.
- **Date Parsing:** The `created_date` field is parsed with mixed-format support (`%Y-%m-%d` and `%m/%d/%Y`) using `errors='coerce'`.
- **Validation:** Records are accepted only if `created_date` is non-null and `price >= 0`. Records failing these constraints are written to `data/rejected_records.csv` for audit and review.

### 3. Load — PostgreSQL

Validated records are appended to the `sales_transactions` table using SQLAlchemy's `to_sql` method.

### 4. Load — AWS S3

The cleaned DataFrame is serialised in-memory to CSV format and uploaded to a configurable S3 bucket as `cleaned_sales_data.csv`.

---

## Prerequisites

- Python 3.8 or higher
- A running PostgreSQL instance with an existing database (e.g., `etl_db`)
- AWS credentials with `s3:PutObject` permissions on the target bucket

---

## Setup & Execution

**1. Install Dependencies**

```bash
pip install -r requirements.txt
```

**2. Configure Environment Variables**

Create a `.env` file in the project root. The following variables are required:

```ini
# PostgreSQL
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=etl_db

# AWS S3
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1
S3_BUCKET_NAME=your_bucket_name
```

**3. Generate Raw Dataset**

```bash
python generate_mock_data.py
```

This produces `data/raw_sales_data.csv` containing 12,500 records (12,000 base records with 500 intentional duplicates) and controlled noise including missing values, inconsistent casing, and invalid prices.

**4. Initialise the Database Schema**

```bash
psql -U postgres -d etl_db -f sql/01_schema.sql
```

**5. Apply Performance Indexes**

```bash
psql -U postgres -d etl_db -f sql/03_indexes.sql
```

**6. Execute the ETL Pipeline**

```bash
python run_pipeline.py
```

---

## Analytical Queries

The file [sql/02_queries.sql](sql/02_queries.sql) contains three pre-built analytical queries instrumented with `EXPLAIN ANALYZE`:

| Query                            | Description                                                    |
| -------------------------------- | -------------------------------------------------------------- |
| **Top 10 Categories by Revenue** | Aggregates total sales revenue per category.                   |
| **Monthly Revenue Growth**       | Groups revenue by calendar month using `DATE_TRUNC`.           |
| **Average Rating by Country**    | Computes per-country average customer rating, excluding nulls. |

---

## Scalability & Architectural Considerations

### Scaling to 1 Million+ Records

The current implementation uses Pandas, which loads the entire dataset into memory. For datasets at the scale of 1M+ records, the following strategies would be applied:

1. **Chunked Processing:** Use `pd.read_csv(chunksize=N)` to process data in configurable batches, keeping memory consumption bounded.
2. **Distributed Processing:** Migrate transformation logic to a distributed framework such as **Apache Spark (PySpark)** or **Polars**, enabling parallel execution across worker nodes.

### Pipeline Orchestration & Scheduling

Rather than manual execution, the pipeline would be managed by **Apache Airflow**. A DAG (Directed Acyclic Graph) would encapsulate each ETL stage as an individual task, providing:

- Dependency management between pipeline steps
- Automated retries with configurable back-off policies
- Scheduled execution (e.g., nightly at 02:00 UTC)
- Alerting via Slack or email on task failure

### Partitioning & Indexing Strategy

As data volume grows, full-table scans become prohibitively expensive. The following optimisations would be employed:

- **Table Partitioning:** Partition `sales_transactions` by `created_date` (monthly range partitions) to align with the most common query pattern — time-series aggregations.
- **B-Tree Indexes:** Indexes on `category`, `country`, and `created_date` are already defined in `sql/03_indexes.sql` to accelerate `GROUP BY` and `WHERE` clause performance.
- **BRIN Indexes:** For append-only, time-ordered data at large scale, Block Range Indexes (BRIN) would be evaluated as a space-efficient alternative to B-Tree on the `created_date` column.

### Failure Handling & Data Reliability

- **Validation Failures:** Records that fail data quality checks are written to `data/rejected_records.csv`. In a production environment, these would be routed to an **S3 Dead Letter Queue (DLQ)** for asynchronous human review and reprocessing.
- **Transactional Integrity:** Database insert operations would be wrapped in explicit transactions (`BEGIN` / `COMMIT`). Any mid-load failure would trigger a `ROLLBACK`, preventing partial writes or duplicate data from persisting.
- **Operational Alerting:** Pipeline failures would trigger notifications to a designated Slack channel via Airflow callbacks, enabling rapid incident response.
