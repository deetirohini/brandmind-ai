"""
Tests for the style-matching layer. Mocks embed_text, find_similar_posts,
and invoke_claude so these run without a live database or AWS credentials.
"""

import sys
import os
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from style_match import match_style  # noqa: E402


FAKE_SIMILAR_POSTS = [
    {"id": 1, "platform": "twitter", "text": "example post one", "distance": 0.12},
    {"id": 2, "platform": "twitter", "text": "example post two", "distance": 0.18},
]


def test_match_style_returns_expected_shape():
    with patch("style_match.embed_text", return_value=[0.1, 0.2, 0.3]), \
         patch("style_match.find_similar_posts", return_value=FAKE_SIMILAR_POSTS), \
         patch("style_match.invoke_claude", return_value="Rewritten in voice"):

        result = match_style("Some neutral draft", "twitter", top_k=2)

    assert result["platform"] == "twitter"
    assert result["original_draft"] == "Some neutral draft"
    assert result["styled_post"] == "Rewritten in voice"
    assert len(result["style_references"]) == 2
    assert result["style_references"][0]["id"] == 1


def test_match_style_raises_when_no_past_posts():
    with patch("style_match.embed_text", return_value=[0.1, 0.2, 0.3]), \
         patch("style_match.find_similar_posts", return_value=[]):

        try:
            match_style("Some draft", "twitter")
            assert False, "Expected RuntimeError when vector store is empty"
        except RuntimeError as e:
            assert "seed_past_posts" in str(e)


if __name__ == "__main__":
    test_match_style_returns_expected_shape()
    test_match_style_raises_when_no_past_posts()
    print("All tests passed.")
