"""
Repurposing engine — step 1 of the BrandMind AI pipeline.

Takes a source text (blog post or transcript) and turns it into
platform-specific draft posts. This is deliberately kept separate from
style-matching (step 2) — this stage produces "neutral" drafts; the
RAG layer rewrites them in the user's voice afterward.
"""

import argparse
import json
from dataclasses import dataclass, asdict

from bedrock_client import invoke_claude

# Per-platform constraints, kept as data so it's easy to extend later.
PLATFORM_SPECS = {
    "twitter": {
        "label": "Twitter/X post",
        "constraints": "Max 280 characters. Punchy, hook in the first line. "
        "1-2 relevant hashtags max, no more.",
    },
    "linkedin": {
        "label": "LinkedIn post",
        "constraints": "300-600 words. Professional but conversational tone. "
        "Short paragraphs (1-3 sentences). End with a question or takeaway "
        "to invite engagement.",
    },
    "instagram": {
        "label": "Instagram caption",
        "constraints": "125-250 words. Engaging, can use emojis sparingly. "
        "End with 3-5 relevant hashtags on a new line.",
    },
    "threads": {
        "label": "Threads post",
        "constraints": "Max 500 characters. Casual, conversational tone.",
    },
}

SYSTEM_PROMPT = """You are a content repurposing assistant. You take long-form
source content (blog posts or video transcripts) and extract the single
strongest idea, angle, or takeaway to turn into a social media post for a
specific platform.

Rules:
- Do not simply summarize the whole source — pick ONE compelling angle.
- Follow the platform's format constraints exactly.
- Output ONLY the post text, nothing else (no preamble, no explanation, no
  markdown formatting, no quotation marks wrapping the whole thing).
"""


@dataclass
class RepurposedPost:
    platform: str
    content: str


def build_user_prompt(source_text: str, platform: str) -> str:
    spec = PLATFORM_SPECS[platform]
    return f"""Source content:
---
{source_text}
---

Turn this into a {spec['label']}.

Format constraints: {spec['constraints']}

Output only the post text."""


def repurpose(source_text: str, platforms: list[str]) -> list[RepurposedPost]:
    """Generate one draft post per requested platform."""
    results = []
    for platform in platforms:
        if platform not in PLATFORM_SPECS:
            raise ValueError(
                f"Unknown platform '{platform}'. "
                f"Supported: {list(PLATFORM_SPECS.keys())}"
            )
        prompt = build_user_prompt(source_text, platform)
        content = invoke_claude(SYSTEM_PROMPT, prompt, max_tokens=800)
        results.append(RepurposedPost(platform=platform, content=content.strip()))
    return results


def main():
    parser = argparse.ArgumentParser(description="Repurpose source content into social posts")
    parser.add_argument("--input", required=True, help="Path to a .txt file with the source content")
    parser.add_argument(
        "--platforms",
        default="twitter,linkedin",
        help="Comma-separated list of platforms (twitter,linkedin,instagram,threads)",
    )
    parser.add_argument("--out", default=None, help="Optional path to write JSON output")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        source_text = f.read()

    platforms = [p.strip() for p in args.platforms.split(",")]
    posts = repurpose(source_text, platforms)

    output = [asdict(p) for p in posts]
    print(json.dumps(output, indent=2))

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2)
        print(f"\nWritten to {args.out}")


if __name__ == "__main__":
    main()
