import datetime

import pandas as pd
import pytest

from exchange_calendars.exchange_calendar_xtae import (
    FridayFrom2026,
    SundayUntil2026,
    XTAEExchangeCalendar,
)
from .test_exchange_calendar import ExchangeCalendarTestBase


class TestXTAECalendar(ExchangeCalendarTestBase):
    @pytest.fixture(scope="class")
    @classmethod
    def calendar_cls(cls):
        yield XTAEExchangeCalendar

    @pytest.fixture
    def max_session_hours(self):
        # Longest session is from 9:59:00 to 17:15:00
        yield 7.25 + (1.0 / 60.0)

    @pytest.fixture
    def regular_holidays_sample(self):
        yield [
            # 2019
            "2019-03-21",  # Purim
            "2019-04-09",  # Election Day
            "2019-04-25",  # Passover II Eve
            "2019-04-26",  # Passover II
            "2019-05-08",  # Memorial Day
            "2019-05-09",  # Independence Day
            "2019-06-09",  # Pentecost (Shavuot)
            "2019-08-11",  # Fast Day
            "2019-09-17",  # Election Day
            "2019-09-29",  # Jewish New Year Eve
            "2019-09-30",  # Jewish New Year I
            "2019-10-01",  # Jewish New Year II
            "2019-10-08",  # Yom Kiuppur Eve
            "2019-10-09",  # Yom Kippur
            "2019-10-13",  # Feast of Tabernacles (Sukkoth) Eve
            "2019-10-14",  # Feast of Tabernacles
            "2019-10-20",  # Rejoicing of the Law (Simchat Tora) Eve
            "2019-10-21",  # Rejoicing of the Law
            # 2026
            "2026-03-03",  # Purim
            "2026-04-01",  # Passover Eve
            "2026-04-02",  # Passover
            "2026-04-07",  # Passover II Eve
            "2026-04-08",  # Passover II
            "2026-04-21",  # Memorial Day
            "2026-04-22",  # Independence Day
            "2026-05-21",  # Pentecost (Shavuot) Eve
            "2026-05-22",  # Pentecost (Shavuot)
            "2026-07-23",  # Fast Day (Tisha B'Av)
            "2026-09-11",  # Jewish New Year Eve
            "2026-09-13",  # Jewish New Year II
            "2026-09-18",  # Yom Kippur Eve (in lieu)
            "2026-09-20",  # Yom Kippur Eve (on a Sunday)
            "2026-09-21",  # Yom Kippur
            "2026-09-25",  # Sukkoth Eve
            "2026-10-02",  # Simchat Tora Eve
        ]

    @pytest.fixture
    def early_closes_sample(self):
        yield [
            # Passover interim days
            # 2019
            "2019-04-21",
            "2019-04-22",
            "2019-04-23",
            "2019-04-24",
            # 2020
            "2020-04-12",  # another Sunday (see 2022 comment...)
            # 2022
            # '2022-04-17' is a Sunday. Including here checks holiday early
            # close takes precedence over sunday early close
            "2022-04-17",
            "2022-04-18",
            "2022-04-19",
            "2022-04-20",
            # 2023
            "2023-04-09",
            "2023-04-10",
            # 2026
            # Passover interim days
            "2026-04-06",
            # Sukkoth interim days
            "2026-09-28",
            "2026-09-29",
            "2026-09-30",
            "2026-10-01",
        ]

    @pytest.fixture
    def early_closes_sample_time(self):
        yield pd.Timedelta(hours=14, minutes=15)

    @pytest.fixture
    def early_closes_weekdays(self):
        return (6,)

    @pytest.fixture
    def early_closes_weekdays_sample(self):
        # From January 5 2026, Fridays will close early at 14:00
        yield [
            "2026-01-09",  # first Friday with early close after change in 2026
            "2026-01-16",  # second Friday with early close after change in 2026
        ]

    @pytest.fixture
    def early_closes_weekdays_sample_time(self):
        yield pd.Timedelta(hours=13, minutes=50)

    @pytest.fixture
    def non_early_closes_sample(self):
        yield [
            # check standard week
            # 2022-08-21 is a regular early close sunday
            # check all other days have regular closes
            "2022-08-17",
            "2022-08-18",
            "2022-08-22",
            "2022-08-23",
        ]

    @pytest.fixture
    def non_early_closes_sample_time(self):
        yield pd.Timedelta(hours=17, minutes=15)

    def test_day(self, default_calendar):
        """Verify `day` reflects `special_weekmasks` outside the calendar's range.

        Until 2026-01-04 the exchange was open from Sunday to Thursday. From
        2026-01-05 the exchange is open from Monday to Friday.
        """
        cal = default_calendar
        day = cal.day

        # dates before the calendar's first session
        thu, fri, sun = map(pd.Timestamp, ("1980-01-03", "1980-01-04", "1980-01-06"))
        assert thu < cal.first_session
        assert day.is_on_offset(sun)
        assert not day.is_on_offset(fri)
        assert thu + day == sun
        assert sun - day == thu

        # dates after the calendar's last session
        thu, fri, sun = map(pd.Timestamp, ("2100-01-07", "2100-01-08", "2100-01-10"))
        assert thu > cal.last_session
        assert day.is_on_offset(fri)
        assert not day.is_on_offset(sun)
        assert thu + day == fri
        assert fri + day == pd.Timestamp("2100-01-11")


class TestXTAECalendarEarlyCloseSundaysBefore2026(ExchangeCalendarTestBase):
    @pytest.fixture(scope="class")
    @classmethod
    def calendar_cls(cls):
        yield XTAEExchangeCalendar

    @pytest.fixture
    def max_session_hours(self):
        # Longest session is from 9:59:00 to 17:15:00
        yield 7.25 + (1.0 / 60.0)

    @pytest.fixture
    def early_closes_weekdays_sample(self):
        # Before January 5 2026, Sundays will close early at 15:40
        yield [
            "2022-08-21",  # a sunday of a standard week
            "2026-01-04",  # last sunday with early close before change in 2026
        ]

    @pytest.fixture
    def early_closes_weekdays_sample_time(self):
        yield pd.Timedelta(hours=15, minutes=40)


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("2025-12-20", "2026-01-20"),
        (datetime.date(2025, 12, 20), datetime.date(2026, 1, 20)),
        (datetime.datetime(2025, 12, 20), datetime.datetime(2026, 1, 20)),
        (pd.Timestamp("2025-12-20"), "2026-01-20"),
        ("2025-12-20", pd.Timestamp("2026-01-20")),
    ],
)
def test_xtae_special_close_holiday_calendars_coerce_start_end(start, end):
    expected_sundays = pd.date_range("2025-12-20", "2026-01-05", freq="W-SUN")
    expected_fridays = pd.date_range("2026-01-05", "2026-01-20", freq="W-FRI")

    pd.testing.assert_index_equal(
        SundayUntil2026().holidays(start, end), expected_sundays
    )
    pd.testing.assert_index_equal(
        FridayFrom2026().holidays(start, end), expected_fridays
    )


def test_xtae_special_close_holiday_calendars_none_bounds():
    expected_sundays_from_dec = pd.date_range("2025-12-20", "2026-01-05", freq="W-SUN")
    pd.testing.assert_index_equal(
        SundayUntil2026().holidays(start="2025-12-20", end=None),
        expected_sundays_from_dec,
    )
    pd.testing.assert_index_equal(
        SundayUntil2026().holidays(start=None, end="1970-01-15"),
        pd.date_range("1970-01-01", "1970-01-15", freq="W-SUN"),
    )

    expected_fridays_until_jan = pd.date_range("2026-01-05", "2026-01-20", freq="W-FRI")
    pd.testing.assert_index_equal(
        FridayFrom2026().holidays(start=None, end="2026-01-20"),
        expected_fridays_until_jan,
    )
    pd.testing.assert_index_equal(
        FridayFrom2026().holidays(start=datetime.date(2200, 12, 20), end=None),
        pd.date_range("2200-12-20", "2200-12-31", freq="W-FRI"),
    )


def test_xtae_special_close_holiday_calendars_empty_ranges():
    empty = pd.DatetimeIndex([])
    pd.testing.assert_index_equal(
        SundayUntil2026().holidays("2026-01-06", "2026-06-01"), empty
    )
    pd.testing.assert_index_equal(
        SundayUntil2026().holidays(
            datetime.date(2025, 6, 1), datetime.date(2025, 1, 1)
        ),
        empty,
    )
    pd.testing.assert_index_equal(
        FridayFrom2026().holidays("2025-01-01", "2026-01-04"), empty
    )
    pd.testing.assert_index_equal(
        FridayFrom2026().holidays(
            datetime.date(2026, 6, 1), datetime.date(2026, 1, 10)
        ),
        empty,
    )


@pytest.mark.parametrize("calendar_cls", [SundayUntil2026, FridayFrom2026])
@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("2025-01-01T00:00:00Z", "2026-06-01T00:00:00Z"),
        (pd.Timestamp("2025-01-01", tz="UTC"), pd.Timestamp("2026-06-01", tz="UTC")),
        (pd.Timestamp("2025-01-01", tz="UTC"), "2026-06-01"),
        ("2025-01-01", pd.Timestamp("2026-06-01", tz="UTC")),
    ],
)
def test_xtae_special_close_holiday_calendars_reject_tz_aware(calendar_cls, start, end):
    with pytest.raises(TypeError):
        calendar_cls().holidays(start, end)
