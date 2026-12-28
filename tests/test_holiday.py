import datetime

import pandas as pd

from exchange_calendars.pandas_extensions.holiday import Holiday


def test_holiday_tz_aware_start_date_string():
    holiday = Holiday("test", month=1, day=1, start_date="2020-01-01T00:00:00Z")
    expected_start = pd.Timestamp("2020-01-01T00:00:00Z")

    assert holiday.tz == expected_start.tz
    assert holiday.start_date == expected_start
    assert holiday.end_date is None


def test_holiday_tz_aware_end_date_string():
    holiday = Holiday("test", month=1, day=1, end_date="2020-12-31T00:00:00Z")
    expected_end = pd.Timestamp("2020-12-31T00:00:00Z")

    assert holiday.tz == expected_end.tz
    assert holiday.start_date is None
    assert holiday.end_date == expected_end


def test_holiday_tz_aware_start_and_end_date_strings():
    holiday = Holiday(
        "test",
        month=1,
        day=1,
        start_date="2020-01-01T00:00:00+09:00",
        end_date="2021-12-31T00:00:00+09:00",
    )
    expected_start = pd.Timestamp("2020-01-01T00:00:00+09:00")
    expected_end = pd.Timestamp("2021-12-31T00:00:00+09:00")

    assert holiday.tz == expected_start.tz
    assert holiday.start_date == expected_start
    assert holiday.end_date == expected_end


def test_holiday_tz_aware_start_and_naive_end_strings():
    holiday = Holiday(
        "test",
        month=1,
        day=1,
        start_date="2020-01-01T00:00:00+09:00",
        end_date="2021-12-31",
    )
    expected_start = pd.Timestamp("2020-01-01T00:00:00+09:00")
    expected_end = pd.Timestamp("2021-12-31").tz_localize(expected_start.tz)

    assert holiday.tz == expected_start.tz
    assert holiday.start_date == expected_start
    assert holiday.end_date == expected_end


def test_holiday_tz_aware_datetime_bounds():
    start = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
    end = datetime.datetime(2021, 12, 31, tzinfo=datetime.timezone.utc)

    start_only = Holiday("test", month=1, day=1, start_date=start)
    assert start_only.tz == datetime.timezone.utc
    assert start_only.start_date == pd.Timestamp(start)

    end_only = Holiday("test", month=1, day=1, end_date=end)
    assert end_only.tz == datetime.timezone.utc
    assert end_only.end_date == pd.Timestamp(end)
