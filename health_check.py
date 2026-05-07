import psycopg2


def test_connection(dbname, port):
    try:
        conn = psycopg2.connect(
            host="localhost",
            database=dbname,
            user="postgres",
            password="postgres",
            port=port
        )
        conn.close()
        print(f"Connected successfully to {dbname}")
    except Exception as e:
        print(f"Failed connection to {dbname}: {e}")


test_connection("source_db", 5435)
test_connection("warehouse_db", 5434)