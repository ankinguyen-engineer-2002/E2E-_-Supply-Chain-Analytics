import pandas as pd
from sqlalchemy import create_engine

try:
    # Connect to PostgreSQL
    db_connection_str = 'postgresql+psycopg2://airflow:airflow@localhost:5432/supply_chain'
    db_connection = create_engine(db_connection_str)
    
    # Test Query
    query = "SELECT count(*) FROM public_marts.fact_sales"
    df = pd.read_sql(query, db_connection)
    
    print("✅ Connection Successful!")
    print(f"Row Count: {df.iloc[0,0]}")
    
except Exception as e:
    print("❌ Connection Failed!")
    print(e)
