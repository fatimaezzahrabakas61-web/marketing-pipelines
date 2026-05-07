import pandas as pd
from sqlalchemy import create_engine

# Load CSV
df = pd.read_csv("data/csv/marketing.csv")

# PostgreSQL connection
engine = create_engine(
    "postgresql://postgres:postgres@localhost:5434/warehouse_db"
)

# Load to raw schema
df.to_sql(
    "marketing_data",
    engine,
    schema="raw",
    if_exists="replace",
    index=False
)

print("Data loaded successfully into raw.marketing_data")