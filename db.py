import psycopg2
import os
from dotenv import load_dotenv
from contextlib import contextmanager

DATABASE_URL = os.environ["DATABASE_URL"]

connection_pool = psycopg2.pool.ThreadedConnectionPool(
    2, 10, DATABASE_URL,
    keepalives=1, keepalives_idle=30, keepalives_interval=10, keepalives_count=5,
)

@contextmanager
def get_db():
    conn = None
    for _ in range(3): #loop in case the next conn is still bad (limit to 3 times)
        conn = connection_pool.getconn()
        try:
            conn.cursor().execute("SELECT 1")
            break
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            connection_pool.putconn(conn, close=True)
    else:
        raise RuntimeError("couldn't get a working DB connection")
    
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        connection_pool.putconn(conn)

def init_db(): #initialize table on startup
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE EXTENSION IF NOT EXISTS vector;
        """)
        
        cur.execute("""     
            CREATE TABLE items (
            id SERIAL PRIMARY KEY,
            content TEXT,
            embedding VECTOR(768)
            );
        """)
        conn.commit()

if __name__ == "__main__":
    init_db()