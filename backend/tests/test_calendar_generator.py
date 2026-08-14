"""Tests for the calendar generator's scheduling logic."""

import sys
import os
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from calendar_generator import generate_calendar, _spacing_days  # noqa: E402

FAKE_STYLED_POSTS = [
    {"platform": "twitter", "styled_post": "post one", "style_references": []},
    {"platform": "linkedin", "styled_post": "post two", "style_references": []},
    {"platform": "twitter", "styled_post": "post three", "style_references": []},
]


def test_spacing_days():
    assert _spacing_days(7) == 1.0
    assert _spacing_days(1) == 7.0


def test_generate_calendar_assigns_dates_in_order():
    start = date(2026, 1, 1)
    scheduled = generate_calendar(FAKE_STYLED_POSTS, start, posts_per_week=7)

    assert len(scheduled) == 3
    assert scheduled[0].date == "2026-01-01"
    assert scheduled[1].date == "2026-01-02"
    assert scheduled[2].date == "2026-01-03"
    assert scheduled[0].platform == "twitter"
    assert scheduled[0].content == "post one"


def test_generate_calendar_lower_cadence_spaces_further_apart():
    start = date(2026, 1, 1)
    scheduled = generate_calendar(FAKE_STYLED_POSTS, start, posts_per_week=1)

    # 7 days between posts at 1 post/week
    assert scheduled[0].date == "2026-01-01"
    assert scheduled[1].date == "2026-01-08"
    assert scheduled[2].date == "2026-01-15"


def test_generate_calendar_rejects_zero_cadence():
    try:
        generate_calendar(FAKE_STYLED_POSTS, date(2026, 1, 1), posts_per_week=0)
        assert False, "Expected ValueError for posts_per_week=0"
    except ValueError:
        pass


if __name__ == "__main__":
    test_spacing_days()
    test_generate_calendar_assigns_dates_in_order()
    test_generate_calendar_lower_cadence_spaces_further_apart()
    test_generate_calendar_rejects_zero_cadence()
    print("All tests passed.")
