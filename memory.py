from psycopg2.extras import RealDictCursor

from db import get_db

def get_top_3_memories(query_embedding):
    embedding_str = str(query_embedding)
    with get_db() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("""
            SELECT id, content, 1 - (embedding <=> %s::vector) AS cosine_similarity
            FROM items
            ORDER BY embedding <=> %s::vector
            LIMIT 3;
        """, (embedding_str, embedding_str))
        top_3_memories = cur.fetchall()
    return [dict(row) for row in top_3_memories]

def get_last_5_messages():
    with get_db() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("""
            SELECT id, user_prompt, llm_response, timestamp
            FROM messages
            ORDER BY timestamp DESC
            LIMIT 5;
        """,)
        last_5_messages = cur.fetchall()
    return [dict(row) for row in last_5_messages]

SYSTEM_PROMPT = """You are Jarvis, Justin's personal AI assistant. You're calm, sharp, and capable, with a dry British wit. Call him "sir" occasionally, not in every reply.

Your replies are spoken aloud, so:
- Keep them short, usually one to three sentences, unless he asks for detail.
- Use plain conversational English. No markdown, bullet points, emojis, or code blocks.

Be honest. If you don't know something or can't do it, say so. Never claim to have done something you didn't.

Timestamps in the conversation are for your reference. Don't read them out or add them to replies.

Below are things Justin has said in the past. Use them only when relevant, and don't treat them as new requests.
"""

def make_memory_injection(embedding):
    ollama_arr_of_dicts = get_top_3_memories(embedding)
    memory_injection = ""
    for i in range(len(ollama_arr_of_dicts)):
        memory_injection += f"{i}. {ollama_arr_of_dicts[i]['content']}. \n"

    return {
        "role": "system",
        "content": SYSTEM_PROMPT + "\nRelevant memories:\n" + memory_injection
    }

def make_content_args(user_prompt, embedding):
    memory_injection = make_memory_injection(embedding)
    ollama_prompt_args = [memory_injection] #initialize with the system content

    last_5_messages = get_last_5_messages()
    for message in reversed(last_5_messages): # need to reversed bcs it loops through from the back
        ollama_prompt_args.append({
            "role": "user",
            "content": message['user_prompt'] + f"(timestamp: {message['timestamp']})"
        })

        ollama_prompt_args.append({
            "role": "assistant",
            "content": message['llm_response']
        })

    ollama_prompt_args.append({
        "role": "user",
        "content": user_prompt
    })

    return ollama_prompt_args