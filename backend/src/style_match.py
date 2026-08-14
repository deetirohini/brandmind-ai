"""
Style-matching layer — step 2 of the BrandMind AI pipeline.

Takes a "neutral" draft post from the repurposing engine, retrieves the
user's most similar past posts (by embedding similarity), and asks Claude
to rewrite the draft in that voice - using the retrieved posts as few-shot
style examples. This is the RAG piece of the pipeline.
"""

import argparse
import json

from bedrock_client import invoke_claude
from embeddings import embed_text
from vector_store import find_similar_posts

SYSTEM_PROMPT = """You are a writing-style transfer assistant. You are given
a draft social media post and a handful of examples of how this specific
person writes. Rewrite the draft so it matches their voice, tone, rhythm,
and quirks (sentence length, punctuation habits, capitalization style,
level of formality, use of humor, etc.).

Rules:
- Preserve the core message and information of the draft - do not add new
  claims or change the meaning.
- Match the voice of the examples as closely as possible.
- Keep the same platform's format constraints as the original draft
  (length, hashtag usage, etc.) unless the voice examples clearly override this.
- Output ONLY the rewritten post text. No preamble, no explanation, no
  markdown, no wrapping quotation marks.
"""


def build_user_prompt(draft: str, platform: str, examples: list[dict]) -> str:
    examples_block = "\n\n".join(
        f"Example {i + 1} ({ex['platform']}):\n{ex['text']}"
        for i, ex in enumerate(examples)
    )
    return f"""Here are examples of this person's writing voice:

{examples_block}

---

Draft post to rewrite (platform: {platform}):
{draft}

Rewrite the draft in this person's voice."""


def match_style(draft: str, platform: str, top_k: int = 3) -> dict:
    """
    Rewrite a single draft in the user's voice.

    Returns a dict with the original draft, the rewritten version, and
    which past posts were used as style references (useful for debugging
    and for showing "why this voice" in the eventual UI).
    """
    query_embedding = embed_text(draft)
    similar_posts = find_similar_posts(query_embedding, top_k=top_k)

    if not similar_posts:
        raise RuntimeError(
            "No past posts found in the vector store. "
            "Run `python src/seed_past_posts.py` first."
        )

    prompt = build_user_prompt(draft, platform, similar_posts)
    rewritten = invoke_claude(SYSTEM_PROMPT, prompt, max_tokens=800)

    return {
        "platform": platform,
        "original_draft": draft,
        "styled_post": rewritten.strip(),
        "style_references": [
            {"id": p["id"], "platform": p["platform"], "distance": round(p["distance"], 4)}
            for p in similar_posts
        ],
    }


def main():
    parser = argparse.ArgumentParser(description="Rewrite a draft post in the user's voice")
    parser.add_argument("--drafts-json", required=True, help="Path to JSON output from repurpose.py")
    parser.add_argument("--top-k", type=int, default=3, help="Number of style reference posts to retrieve")
    parser.add_argument("--out", default=None, help="Optional path to write JSON output")
    args = parser.parse_args()

    with open(args.drafts_json, "r", encoding="utf-8") as f:
        drafts = json.load(f)

    results = [match_style(d["content"], d["platform"], top_k=args.top_k) for d in drafts]

    print(json.dumps(results, indent=2))

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        print(f"\nWritten to {args.out}")


if __name__ == "__main__":
    main()
