import pandas as pd
from sqlalchemy import create_engine, text
import os 

files = {
    'patients': 'data/patients.csv',
    'doctors': 'data/doctors.csv',
    'appointments': 'data/appointments.csv',
    'treatments': 'data/treatments.csv',
    'billing': 'data/billing.csv'
}

DB_URI = "postgresql+psycopg2://admin:adminpass@localhost:5432/hospital_dw"
engine = create_engine(DB_URI)

def init_db():
    """Ensures the staging schema exists before inserting data."""
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS staging;"))
    print("Schema 'staging' checked/created.")

def extract_data(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    return pd.read_csv(file_path)

def load_data_to_db(df, table_name):
    # Explicit connection block forces auto-commit and releases locks immediately
    with engine.begin() as conn:
        df.to_sql(
            name=f"stg_{table_name}",
            con=conn,
            schema="staging",  
            if_exists="replace",
            index=False
        )
    print(f" Loaded {len(df)} rows into staging.stg_{table_name}")

if __name__ == "__main__":
    print("Starting data extraction and loading process...")
    
    init_db()
    
    for table_name, file_path in files.items():
        try:
            print(f"Extracting data from {file_path}...")
            df = extract_data(file_path)
            print(f"Extracted {len(df)} rows from {file_path}.")
            
            print(f"Loading data into database table staging.stg_{table_name}...")
            load_data_to_db(df, table_name)
            print(f"Successfully loaded data into staging.stg_{table_name}.")
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            
    print("Data extraction and loading process completed.")