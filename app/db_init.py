import os
import time
import psycopg2

def wait_for_db(dsn, timeout=60):
    start = time.time()
    while True:
        try:
            conn = psycopg2.connect(**dsn)
            conn.close()
            return True
        except Exception:
            if time.time() - start > timeout:
                return False
            time.sleep(1)

def run_sql_file():
    dsn = {
        "host": os.environ.get("DATABASE_HOST", "db"),
        "port": os.environ.get("DATABASE_PORT", "5432"),
        "dbname": os.environ.get("DATABASE_NAME", "flask_database"),
        "user": os.environ.get("DATABASE_USERNAME", "flask_user"),
        "password": os.environ.get("DATABASE_PASSWORD", "flask_password"),
    }
    ok = wait_for_db(dsn)
    if not ok:
        raise RuntimeError("DB not available")
    sql_path = os.path.join(os.path.dirname(__file__), "..", "create_tables.sql")
    with open(sql_path, "r", encoding="utf-8") as f:
        sql = f.read()
    conn = psycopg2.connect(host=dsn["host"], port=dsn["port"], dbname=dsn["dbname"], user=dsn["user"], password=dsn["password"])
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(sql)
    conn.close()

if __name__ == "__main__":
    run_sql_file()
