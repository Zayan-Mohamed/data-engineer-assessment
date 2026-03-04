import pandas as pd
import numpy as np
from faker import Faker
import random

fake = Faker()
Faker.seed(42)
np.random.seed(42)

def generate_sales_data(num_records=12000):
    data = []
    categories = ['Electronics', 'Clothing', 'Home', 'Toys', 'Sports']

    for i in range(num_records):
        record = {
            'transaction_id': f"TXN-{fake.uuid4()[:8]}",
            'customer_name': fake.name() if random.random() > 0.05 else None, # 5% missing
            'category': random.choice(categories),
            'price': round(random.uniform(10.0, 500.0), 2) if random.random() > 0.02 else -15.0, # 2% negative/invalid
            'rating': random.randint(1, 5) if random.random() > 0.1 else None, # 10% missing
            'country': fake.country() if random.random() > 0.05 else fake.country().lower(), # Inconsistent casing
            'created_date': fake.date_between(start_date='-2y', end_date='today').strftime('%Y-%m-%d')
        }

        # Introduce inconsistent date formatting
        if random.random() > 0.95:
            record['created_date'] = fake.date_between(start_date='-2y', end_date='today').strftime('%m/%d/%Y')

        data.append(record)

    df = pd.DataFrame(data)

    # Introduce duplicates
    duplicates = df.sample(n=500, random_state=1)
    df = pd.concat([df, duplicates], ignore_index=True)

    df.to_csv('data/raw_sales_data.csv', index=False)
    print(f"Generated {len(df)} records in data/raw_sales_data.csv")

if __name__ == "__main__":
    generate_sales_data()
