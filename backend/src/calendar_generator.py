"""
Calendar generator — step 3 of the BrandMind AI pipeline.

Takes the styled posts (output of style_match.py) and arranges them across
dates, spaced according to a posts-per-week cadence starting from a given
date. Deliberately simple: even spacing across all platforms combined,
not per-platform cadences - that's a reasonable place to extend later if
needed, but adds complexity this MVP doesn't need yet.
"""

import argparse
import json
from datetime import date, timedelta
from dataclasses import dataclass, asdict


@dataclass
class ScheduledPost:
    date: str  # ISO format YYYY-MM-DD
    platform: str
    content: str
    style_references: list


def _spacing_days(posts_per_week: int) -> float:
    """Days between consecutive posts, given a target posts/week cadence."""
    if posts_per_week <= 0:
        raise ValueError("posts_per_week must be > 0")
    return 7 / posts_per_week


def generate_calendar(
    styled_posts: list[dict],
    start_date: date,
    posts_per_week: int = 3,
) -> list[ScheduledPost]:
    """
    Assign a publish date to each styled post, spaced evenly according to
    posts_per_week, starting from start_date. Posts keep their original
    order (whatever order they arrived in from style_match.py).
    """
    spacing = _spacing_days(posts_per_week)
    scheduled = []

    for i, post in enumerate(styled_posts):
        offset_days = round(i * spacing)
        publish_date = start_date + timedelta(days=offset_days)
        scheduled.append(
            ScheduledPost(
                date=publish_date.isoformat(),
                platform=post["platform"],
                content=post["styled_post"],
                style_references=post.get("style_references", []),
            )
        )

    return scheduled


def render_html(scheduled_posts: list[ScheduledPost], title: str = "Content Calendar") -> str:
    """Render a simple standalone HTML page showing the calendar as a list of cards."""
    platform_colors = {
        "twitter": "#1d9bf0",
        "linkedin": "#0a66c2",
        "instagram": "#e1306c",
        "threads": "#000000",
    }

    cards = ""
    for post in scheduled_posts:
        color = platform_colors.get(post.platform, "#555")
        content_escaped = (
            post.content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        )
        cards += f"""
        <div class="card">
          <div class="card-header">
            <span class="platform-badge" style="background:{color}">{post.platform}</span>
            <span class="date">{post.date}</span>
          </div>
          <div class="content">{content_escaped}</div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{title}</title>
<style>
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: #f5f5f7;
    margin: 0;
    padding: 40px 20px;
  }}
  h1 {{
    text-align: center;
    color: #1a1a1a;
    margin-bottom: 32px;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;
    max-width: 1100px;
    margin: 0 auto;
  }}
  .card {{
    background: white;
    border-radius: 12px;
    padding: 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  }}
  .card-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
  }}
  .platform-badge {{
    color: white;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .date {{
    color: #888;
    font-size: 13px;
  }}
  .content {{
    white-space: pre-wrap;
    font-size: 14px;
    line-height: 1.5;
    color: #222;
  }}
</style>
</head>
<body>
  <h1>{title}</h1>
  <div class="grid">
    {cards}
  </div>
</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description="Generate a content calendar from styled posts")
    parser.add_argument("--styled-json", required=True, help="Path to JSON output from style_match.py")
    parser.add_argument(
        "--start-date",
        default=date.today().isoformat(),
        help="Start date in YYYY-MM-DD format (default: today)",
    )
    parser.add_argument("--posts-per-week", type=int, default=3, help="Target posts per week (default: 3)")
    parser.add_argument("--out-json", default="calendar.json", help="Path to write calendar JSON")
    parser.add_argument("--out-html", default="calendar.html", help="Path to write calendar HTML view")
    args = parser.parse_args()

    with open(args.styled_json, "r", encoding="utf-8") as f:
        styled_posts = json.load(f)

    start = date.fromisoformat(args.start_date)
    scheduled = generate_calendar(styled_posts, start, posts_per_week=args.posts_per_week)

    output = [asdict(p) for p in scheduled]
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"Calendar JSON written to {args.out_json}")

    html = render_html(scheduled)
    with open(args.out_html, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Calendar HTML written to {args.out_html}")

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
