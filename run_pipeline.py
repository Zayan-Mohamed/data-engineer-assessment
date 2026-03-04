import os
import pandas as pd
import boto3
from sqlalchemy import create_engine
from dotenv import load_dotenv
from io import StringIO

# Load environment variables
load_dotenv()

def extract_local_data():
    print("Extracting raw dataset locally...")
    return pd.read_csv('data/raw_sales_data.csv')

def transform_data(df):
    print("Cleaning and transforming data...")
    initial_count = len(df)
    
    # 1. Remove exact duplicates
    df = df.drop_duplicates()
    
    # 2. Standardize formats (Casing and missing text)
    df['country'] = df['country'].str.title()
    df['customer_name'] = df['customer_name'].fillna('Unknown Customer')
    
    # 3. Standardize dates
    df['created_date'] = pd.to_datetime(df['created_date'], format='mixed', errors='coerce')
    
    # 4. Clean missing/invalid values & Validate constraints
    # Valid records: valid date AND price >= 0
    valid_mask = df['created_date'].notna() & (df['price'] >= 0)
    
    valid_data = df[valid_mask].copy()
    rejected_data = df[~valid_mask].copy()
    
    # Log rejected records
    os.makedirs('data', exist_ok=True)
    rejected_data.to_csv('data/rejected_records.csv', index=False)
    print(f"Logged {len(rejected_data)} rejected records to data/rejected_records.csv.")
    
    print(f"Transformation complete. Kept {len(valid_data)} out of {initial_count} rows.")
    return valid_data

def load_to_postgres(df):
    print("Loading cleaned data into PostgreSQL...")
    db_url = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    engine = create_engine(db_url)
    
    # Load to DB
    df.to_sql('sales_transactions', engine, if_exists='append', index=False)
    print("Database load complete.")

def load_to_s3(df):
    print("Uploading cleaned dataset to AWS S3...")
    s3 = boto3.client(
        's3',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
        region_name=os.getenv('AWS_REGION')
    )
    
    bucket = os.getenv('S3_BUCKET_NAME')
    file_key = 'cleaned_sales_data.csv'
    
    # Convert dataframe to CSV format in memory
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    
    # Upload the in-memory CSV to S3
    s3.put_object(Bucket=bucket, Key=file_key, Body=csv_buffer.getvalue())
    print(f"Successfully uploaded {file_key} to S3 bucket: {bucket}")

if __name__ == "__main__":
    try:
        raw_df = extract_local_data()
        clean_df = transform_data(raw_df)
        load_to_postgres(clean_df)
        load_to_s3(clean_df)
        print("ETL Pipeline executed successfully.")
    except Exception as e:
        print(f"Pipeline failed: {e}")
