from datetime import timedelta

import pytest

from exchange_calendars import get_calendar
from exchange_calendars.errors import MinuteOutOfBounds


@pytest.mark.parametrize(
    ("calendar_side", "boundary", "offset", "query_side", "expected"),
    [
        ("left", "last_session_close", timedelta(seconds=-30), "left", True),
        ("left", "last_session_close", timedelta(0), "right", True),
        ("left", "last_session_close", timedelta(0), "left", False),
        ("right", "first_session_open", timedelta(seconds=30), "right", True),
        ("right", "first_session_open", timedelta(0), "left", True),
        ("right", "first_session_open", timedelta(0), "right", False),
    ],
)
def test_exact_time_uses_schedule_bounds(
    calendar_side, boundary, offset, query_side, expected
):
    calendar = get_calendar(
        "XNYS", start="2025-01-06", end="2025-01-08", side=calendar_side
    )
    timestamp = getattr(calendar, boundary) + offset

    assert calendar.is_open_at_time(timestamp, side=query_side) == expected


def test_exact_time_outside_the_schedule_still_raises():
    calendar = get_calendar("XNYS", start="2025-01-06", end="2025-01-08")
    one_second = timedelta(seconds=1)

    for timestamp in (
        calendar.first_session_open - one_second,
        calendar.last_session_close + one_second,
    ):
        with pytest.raises(MinuteOutOfBounds):
            calendar.is_open_at_time(timestamp)
