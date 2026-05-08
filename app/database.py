from sqlalchemy import create_engine

DB_URL = "postgresql://postgres:postgres@warehouse_db:5432/warehouse_db"

def get_engine():
    return create_engine(DB_URL)