"""Tests for `exchange_calendars.us_holidays`."""

import pandas as pd
from pandas.tseries.holiday import Holiday

from exchange_calendars import us_holidays


def test_battle_of_gettysburg():
    assert us_holidays.BattleOfGettysburg == [
        pd.Timestamp("1863-07-01"),
        pd.Timestamp("1863-07-02"),
        pd.Timestamp("1863-07-03"),
    ]


def test_all_us_holiday_rules_evaluate():
    holidays = [obj for obj in vars(us_holidays).values() if isinstance(obj, Holiday)]
    assert holidays
    for holiday in holidays:
        dates = holiday.dates("1860-01-01", "2025-12-31")
        assert isinstance(dates, pd.DatetimeIndex)
