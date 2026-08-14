"""
Smoke test for the FastAPI backend. Mocks the pipeline functions
(repurpose, match_style) so this runs without AWS credentials or a live
database - just verifies the API wiring, request/response shapes, and
error handling are correct.
"""

import sys
import os
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient  # noqa: E402
from api.main import app  # noqa: E402
from repurpose import RepurposedPost  # noqa: E402

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_generate_happy_path():
    fake_drafts = [RepurposedPost(platform="twitter", content="draft content")]
    fake_styled = {
        "platform": "twitter",
        "original_draft": "draft content",
        "styled_post": "styled content",
        "style_references": [{"id": 1, "platform": "twitter", "distance": 0.1}],
    }

    with patch("api.main.repurpose", return_value=fake_drafts), \
         patch("api.main.match_style", return_value=fake_styled):

        resp = client.post(
            "/generate",
            json={
                "source_text": "some source text",
                "platforms": ["twitter"],
                "start_date": "2026-01-01",
                "posts_per_week": 7,
            },
        )

    assert resp.status_code == 200
    body = resp.json()
    assert len(body["calendar"]) == 1
    assert body["calendar"][0]["date"] == "2026-01-01"
    assert body["calendar"][0]["platform"] == "twitter"
    assert body["calendar"][0]["content"] == "styled content"


def test_generate_rejects_bad_date():
    resp = client.post(
        "/generate",
        json={"source_text": "text", "start_date": "not-a-date"},
    )
    assert resp.status_code == 400


def test_generate_rejects_unknown_platform():
    with patch("api.main.repurpose", side_effect=ValueError("Unknown platform 'myspace'")):
        resp = client.post(
            "/generate",
            json={"source_text": "text", "platforms": ["myspace"]},
        )
    assert resp.status_code == 400


if __name__ == "__main__":
    test_health()
    test_generate_happy_path()
    test_generate_rejects_bad_date()
    test_generate_rejects_unknown_platform()
    print("All tests passed.")
