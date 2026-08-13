"""
Basic tests for the repurposing engine. Mocks invoke_claude so these run
without needing real AWS credentials or making live Bedrock calls.
"""

import sys
import os
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from repurpose import repurpose, PLATFORM_SPECS  # noqa: E402


def test_repurpose_returns_one_post_per_platform():
    with patch("repurpose.invoke_claude", return_value="Mocked post content"):
        posts = repurpose("Some source text", ["twitter", "linkedin"])

    assert len(posts) == 2
    assert posts[0].platform == "twitter"
    assert posts[1].platform == "linkedin"
    assert all(p.content == "Mocked post content" for p in posts)


def test_repurpose_rejects_unknown_platform():
    try:
        repurpose("Some source text", ["myspace"])
        assert False, "Expected ValueError for unknown platform"
    except ValueError as e:
        assert "myspace" in str(e)


def test_all_platform_specs_have_required_keys():
    for platform, spec in PLATFORM_SPECS.items():
        assert "label" in spec
        assert "constraints" in spec


if __name__ == "__main__":
    test_repurpose_returns_one_post_per_platform()
    test_repurpose_rejects_unknown_platform()
    test_all_platform_specs_have_required_keys()
    print("All tests passed.")
