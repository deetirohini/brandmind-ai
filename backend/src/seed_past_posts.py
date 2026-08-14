"""
Seed script — embeds sample_past_posts.json and loads it into the pgvector
store. Run this once (after docker-compose up) to populate the "voice"
database that the style-matching layer retrieves from.

Usage:
    python src/seed_past_posts.py
"""

import json
import os

from embeddings import embed_text
from vector_store import init_schema, insert_post, clear_all_posts

SAMPLE_POSTS_PATH = os.path.join(os.path.dirname(__file__), "..", "sample_past_posts.json")


def main():
    print("Initializing schema...")
    init_schema()

    print("Clearing existing posts (dev convenience - remove this in prod)...")
    clear_all_posts()

    with open(SAMPLE_POSTS_PATH, "r", encoding="utf-8") as f:
        posts = json.load(f)

    print(f"Embedding and inserting {len(posts)} sample posts...")
    for post in posts:
        vector = embed_text(post["text"])
        insert_post(post["platform"], post["text"], vector)
        print(f"  - inserted post {post['id']} ({post['platform']})")

    print("Done.")


if __name__ == "__main__":
    main()
