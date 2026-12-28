import datetime

import pandas as pd

from exchange_calendars.pandas_extensions.holiday import (
    AbstractHolidayCalendar,
    Holiday,
)

from .test_utils import assert_index_equal


def test_subclass_start_and_end_date_bounds():
    class BoundedHolidayCalendar(AbstractHolidayCalendar):
        start_date = pd.Timestamp("2020-01-01")
        end_date = pd.Timestamp("2021-12-31")
        rules = [Holiday("New Year's Day", month=1, day=1)]

    cal = BoundedHolidayCalendar()
    expected = pd.DatetimeIndex(["2020-01-01", "2021-01-01"])

    result = cal.holidays()
    assert_index_equal(result, expected, check_freq=False)
    assert cal._cache is not None  # noqa: SLF001
    assert cal._cache[0] == pd.Timestamp("2020-01-01")  # noqa: SLF001
    assert cal._cache[1] == pd.Timestamp("2021-12-31")  # noqa: SLF001

    named = cal.holidays(return_name=True)
    pd.testing.assert_series_equal(
        named,
        pd.Series(["New Year's Day", "New Year's Day"], index=expected, dtype=object),
        check_freq=False,
    )


def test_subclass_single_bound_override():
    class StartOnlyCalendar(AbstractHolidayCalendar):
        start_date = datetime.datetime(2020, 1, 1)
        rules = [Holiday("New Year's Day", month=1, day=1)]

    start_cal = StartOnlyCalendar()
    start_holidays = start_cal.holidays()
    assert start_holidays[0] == pd.Timestamp("2020-01-01")
    assert start_holidays[-1] == pd.Timestamp("2200-01-01")

    class EndOnlyCalendar(AbstractHolidayCalendar):
        end_date = datetime.datetime(1972, 12, 31)
        rules = [Holiday("New Year's Day", month=1, day=1)]

    end_cal = EndOnlyCalendar()
    assert_index_equal(
        end_cal.holidays(),
        pd.DatetimeIndex(["1970-01-01", "1971-01-01", "1972-01-01"]),
        check_freq=False,
    )


def test_instance_start_and_end_date_override():
    class DefaultHolidayCalendar(AbstractHolidayCalendar):
        rules = [Holiday("New Year's Day", month=1, day=1)]

    cal = DefaultHolidayCalendar()
    cal.start_date = pd.Timestamp("2022-01-01")
    cal.end_date = pd.Timestamp("2023-12-31")

    assert_index_equal(
        cal.holidays(),
        pd.DatetimeIndex(["2022-01-01", "2023-01-01"]),
        check_freq=False,
    )


def test_explicit_start_and_end_override_subclass_bounds():
    class BoundedHolidayCalendar(AbstractHolidayCalendar):
        start_date = pd.Timestamp("2020-01-01")
        end_date = pd.Timestamp("2021-12-31")
        rules = [Holiday("New Year's Day", month=1, day=1)]

    cal = BoundedHolidayCalendar()
    assert_index_equal(
        cal.holidays(),
        pd.DatetimeIndex(["2020-01-01", "2021-01-01"]),
        check_freq=False,
    )
    assert_index_equal(
        cal.holidays(start="2019-01-01", end="2022-12-31"),
        pd.DatetimeIndex(["2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01"]),
        check_freq=False,
    )
    assert_index_equal(
        cal.holidays(start="2020-01-01", end="2020-12-31"),
        pd.DatetimeIndex(["2020-01-01"]),
        check_freq=False,
    )


def test_default_bounds_unchanged_when_not_overridden():
    class DefaultHolidayCalendar(AbstractHolidayCalendar):
        rules = [Holiday("New Year's Day", month=1, day=1)]

    cal = DefaultHolidayCalendar()
    holidays = cal.holidays()
    assert holidays[0] == pd.Timestamp("1970-01-01")
    assert holidays[-1] == pd.Timestamp("2200-01-01")
    assert len(holidays) == 231
