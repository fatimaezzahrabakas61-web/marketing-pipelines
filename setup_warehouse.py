import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="warehouse_db",
    user="postgres",
    password="postgres",
    port=5434
)

cur = conn.cursor()

cur.execute("CREATE SCHEMA IF NOT EXISTS raw;")
cur.execute("CREATE SCHEMA IF NOT EXISTS staging;")
cur.execute("CREATE SCHEMA IF NOT EXISTS marts;")

conn.commit()

cur.close()
conn.close()

print("Schemas created successfully")