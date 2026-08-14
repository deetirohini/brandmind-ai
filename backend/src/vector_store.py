"""
Vector store — thin wrapper around Postgres+pgvector for storing and
retrieving embeddings of the user's past posts.

Schema: one table, `past_posts`, holding the raw text, platform, and its
embedding vector. Titan Text Embeddings v2 produces 1024-dim vectors by
default, hence VECTOR(1024) below - update this if you switch embedding
models with a different output dimension.
"""

import os
import psycopg2
from pgvector.psycopg2 import register_vector
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://brandmind:brandmind_local_dev@localhost:5432/brandmind_ai",
)

EMBEDDING_DIM = 1024


def get_connection():
    conn = psycopg2.connect(DATABASE_URL)
    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    conn.commit()
    register_vector(conn)
    return conn


def init_schema():
    """Create the past_posts table if it doesn't already exist."""
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            f"""
            CREATE TABLE IF NOT EXISTS past_posts (
                id SERIAL PRIMARY KEY,
                platform TEXT NOT NULL,
                text TEXT NOT NULL,
                embedding VECTOR({EMBEDDING_DIM}) NOT NULL
            );
            """
        )
    conn.commit()
    conn.close()


def insert_post(platform: str, text: str, embedding: list[float]):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO past_posts (platform, text, embedding) VALUES (%s, %s, %s)",
            (platform, text, embedding),
        )
    conn.commit()
    conn.close()


def find_similar_posts(query_embedding: list[float], top_k: int = 3) -> list[dict]:
    """
    Return the top_k past posts most similar to query_embedding, using
    cosine distance (pgvector's <=> operator). Lower distance = more similar.
    """
    # Format as a pgvector literal string (e.g. "[0.1,0.2,...]") and cast
    # explicitly - passing a raw Python list lets psycopg2 send it as a
    # generic Postgres array, which <=> doesn't know how to compare against
    # the vector column.
    vector_literal = "[" + ",".join(str(x) for x in query_embedding) + "]"

    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, platform, text, embedding <=> %s::vector AS distance
            FROM past_posts
            ORDER BY distance ASC
            LIMIT %s;
            """,
            (vector_literal, top_k),
        )
        rows = cur.fetchall()
    conn.close()

    return [
        {"id": r[0], "platform": r[1], "text": r[2], "distance": float(r[3])}
        for r in rows
    ]


def clear_all_posts():
    """Wipe the table - useful for re-seeding sample data during dev."""
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE past_posts RESTART IDENTITY;")
    conn.commit()
    conn.close()
