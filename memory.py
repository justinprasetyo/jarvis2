from psycopg2.extras import RealDictCursor

from db import get_db

def get_top_3_memories(query_embedding):
    with get_db() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("""
            SELECT id, content, 1 - (embedding <=> %s::vector) AS cosine_similarity
            FROM items
            ORDER BY embedding <=> %s::vector
            LIMIT 3;
        """, (query_embedding, query_embedding))
        top_3_memories = cur.fetchall()
    return [dict(row) for row in top_3_memories]