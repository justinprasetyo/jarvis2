import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
from contextlib import contextmanager

from datetime import datetime, timezone

load_dotenv()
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

        cur.execute("""DROP TABLE IF EXISTS items CASCADE;""")
        cur.execute("""DROP TABLE IF EXISTS messages CASCADE;""")
        
        cur.execute("""     
            CREATE TABLE IF NOT EXISTS items (
            id SERIAL PRIMARY KEY,
            content TEXT NOT NULL,
            embedding VECTOR(768) NOT NULL
            );
        """)

        cur.execute("""     
            CREATE TABLE IF NOT EXISTS messages (
            id SERIAL PRIMARY KEY,
            user_prompt TEXT NOT NULL,
            llm_response TEXT NOT NULL,
            timestamp TIMESTAMPTZ DEFAULT NOW() 
            );
        """)
        conn.commit()

def update_memory(content, embedding):
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("""
            INSERT INTO items (content, embedding)
            VALUES (%s, %s)
        """, (content, embedding))
        conn.commit()

def update_chat_history(prompt, response):
    now_utc = datetime.now(timezone.utc)
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("""
            INSERT INTO messages (user_prompt, llm_response, timestamp)
            VALUES (%s, %s, %s)
        """, (prompt, response, now_utc))
        conn.commit()