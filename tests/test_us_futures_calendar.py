import pandas as pd
import pytest

from exchange_calendars.calendar_helpers import UTC
from exchange_calendars.us_futures_calendar import QuantopianUSFuturesCalendar
from .test_utils import assert_index_equal


@pytest.fixture(scope="module")
def us_futures_calendar():
    return QuantopianUSFuturesCalendar(start="2024-01-01", end="2024-12-31")


@pytest.mark.parametrize(
    ("start", "stop"),
    [
        ("2024-01-06", "2024-01-07"),  # weekend
        ("2024-01-06", "2024-01-06"),  # single weekend day
        ("2024-12-25", "2024-12-25"),  # Christmas holiday
        ("2024-03-29", "2024-03-31"),  # Good Friday through Sunday
        ("2024-01-05", "2024-01-02"),  # reversed range
    ],
)
def test_execution_minutes_for_sessions_in_range_empty(
    us_futures_calendar, start, stop
):
    result = us_futures_calendar.execution_minutes_for_sessions_in_range(start, stop)
    assert isinstance(result, pd.DatetimeIndex)
    assert result.empty
    assert result.tz == UTC
    assert_index_equal(result, pd.DatetimeIndex([], tz=UTC))


def test_execution_minutes_for_sessions_in_range_non_empty(us_futures_calendar):
    single = us_futures_calendar.execution_minutes_for_sessions_in_range(
        "2024-01-02", "2024-01-02"
    )
    expected_single = us_futures_calendar.execution_minutes_for_session(
        pd.Timestamp("2024-01-02")
    )
    assert single.tz == UTC
    assert_index_equal(single, expected_single, check_freq=False)

    across_weekend = us_futures_calendar.execution_minutes_for_sessions_in_range(
        "2024-01-05", "2024-01-08"
    )
    expected_across_weekend = us_futures_calendar.execution_minutes_for_session(
        pd.Timestamp("2024-01-05")
    ).append(
        us_futures_calendar.execution_minutes_for_session(pd.Timestamp("2024-01-08"))
    )
    assert across_weekend.tz == UTC
    assert_index_equal(across_weekend, expected_across_weekend, check_freq=False)

    starting_on_holiday = us_futures_calendar.execution_minutes_for_sessions_in_range(
        "2024-12-25", "2024-12-26"
    )
    expected_after_holiday = us_futures_calendar.execution_minutes_for_session(
        pd.Timestamp("2024-12-26")
    )
    assert starting_on_holiday.tz == UTC
    assert_index_equal(starting_on_holiday, expected_after_holiday, check_freq=False)
