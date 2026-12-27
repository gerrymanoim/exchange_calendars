from datetime import date

import pandas as pd
import pytest

from exchange_calendars.exchange_calendar_xkrx import XKRXExchangeCalendar
from exchange_calendars.pandas_extensions.korean_holiday import KoreanLunarHoliday
from exchange_calendars.xkrx_holidays import BuddhasBirthday, Chuseok, Seollal
from .test_exchange_calendar import ExchangeCalendarTestBase
from .test_utils import T


class TestXKRXCalendar(ExchangeCalendarTestBase):
    @pytest.fixture(scope="class")
    @classmethod
    def calendar_cls(cls):
        yield XKRXExchangeCalendar

    @pytest.fixture
    def start_bound(self):
        yield T("1956-01-01")

    @pytest.fixture
    def end_bound(self):
        yield T("2050-12-31")

    @pytest.fixture
    def max_session_hours(self):
        # Korea exchange is open from 9am to 3:30pm
        yield 6.5

    @pytest.fixture
    def regular_holidays_sample(self):
        yield [
            # 2017
            "2017-01-27",
            "2017-01-30",
            "2017-03-01",
            "2017-05-01",
            "2017-05-03",
            "2017-05-05",
            "2017-05-09",
            "2017-06-06",
            "2017-08-15",
            "2017-10-02",
            "2017-10-03",
            "2017-10-04",
            "2017-10-05",
            "2017-10-06",
            "2017-10-09",
            "2017-12-25",
            "2017-12-29",
            "2010-06-06",  # Memorial Day on Sunday
            #
            # Chuseok holidays falling on a weekend and subsequently made up.
            "2014-09-10",  # falls on Sunday, made up following Wednesday
            "2015-09-29",  # falls on Saturday, made up following Tuesday
            "2017-10-06",
            "2013-10-09",  # Hangeul_day, observance commenced this year
            #
            # Revised alternate holiday rule
            # Since 2021-08-04, the alternative holiday rule, which previously
            # applied to Children's Day only, now also applies to the followings:
            #  - Independence Movement Day (03-01)
            #  - National Liberation Day (08-15)
            #  - Korean National Foundation Day (10-03)
            #  - Hangul Proclamation Day (10-09)
            # National Liberation Day on Sunday
            # so the next monday becomes alternative holiday
            "2021-08-16",
            # Korean National Foundation Day on Sunday
            # so the next monday becomes alternative holiday
            "2021-10-04",
            # Hangul Proclamation Day on Saturday
            # so the next monday becomes alternative holiday
            "2021-10-11",
            # korean thanks giving day on sunday
            # so the next monday becomes alternative holiday
            "2022-09-12",
            # Hangul Proclamation Day on Saturday
            # so the next monday becomes alternative holiday
            "2022-10-10",
            # Buddha's birthday was on 27th May (Saturday),
            # so the next monday becomes alternative holiday
            "2023-05-29",
            "2026-05-01",  # Labor Day public holiday from 2026.
        ]

    @pytest.fixture
    def non_holidays_sample(self):
        yield [
            # Holidays that fall on a weekend and are not made up. Ensure surrounding
            # days are not holidays.
            # National Foundation Day on a Saturday, so check
            # Friday and Monday surrounding it
            "2015-10-02",
            "2015-10-05",
            # Christmas Day on a Saturday
            # Same as Foundation Day idea
            "2010-12-24",
            "2010-12-27",
            "2012-10-09",  # Hangeul_day, last year before observance commenced.
        ]

    @pytest.fixture
    def adhoc_holidays_sample(self):
        yield [
            # Temporary Public Holiday (Added to create a 6-day long holiday period)
            "2025-01-27",
            "2026-06-03",  # Local election day.
        ]

    # TODO: Issue #94
    def test_late_opens(self, default_calendar, late_opens):  # noqa: ARG002
        # overrides base to mark as xfail
        msg = "Calendar has late opens although `late_opens` is empty. Issue #94"
        pytest.xfail(msg)

    # Calendar-specific tests

    def test_historical_regular_holidays_fall_into_precomputed_holidays(
        self,
        default_calendar,
    ):
        cal = default_calendar
        precomputed = pd.DatetimeIndex(cal.adhoc_holidays)
        # precomputed holidays should not include weekends (saturday, sunday)
        assert (precomputed.day_of_week < 5).all()

        regular = cal.regular_holidays.holidays(
            precomputed.min(),
            pd.Timestamp("2021-08-15"),
            return_name=True,
        )

        # filter non weekend generated holidays
        non_weekend_regular = regular[regular.index.day_of_week < 5]

        # regular holidays should generally fall into one of the precomputed holidays
        # except the future holidays that are not precomputed yet
        bv = non_weekend_regular.index.isin(precomputed)
        assert bv.all(), f"missing holidays = \n{non_weekend_regular[~bv]}"

    def test_feb_29_2022_in_lunar_calendar(self, default_calendar):
        # This test asserts that the following does not throw an exception.
        default_calendar.regular_holidays.holidays(date(2022, 3, 31), date(2022, 3, 31))

    @pytest.mark.parametrize(
        ("holiday", "expected"),
        [
            (Seollal, pd.Timestamp("2024-02-10")),
            (BuddhasBirthday, pd.Timestamp("2024-05-15")),
            (Chuseok, pd.Timestamp("2024-09-17")),
        ],
    )
    def test_lunar_holiday_on_end_date_is_included(
        self, default_calendar, holiday, expected
    ):
        year_start = pd.Timestamp("2024-01-01")

        # Multi-day query ending on the holiday.
        assert expected in holiday.dates(year_start, expected)
        assert expected in default_calendar.regular_holidays.holidays(
            year_start, expected
        )

        # Single-day query on the holiday itself.
        assert list(holiday.dates(expected, expected)) == [expected]
        assert expected in default_calendar.regular_holidays.holidays(
            expected, expected
        )

    def test_lunar_holiday_max_solar_end_date_boundary(self):
        # Solar 2050-12-31 corresponds to lunar 2050-11-18, the max supported date.
        max_solar = KoreanLunarHoliday._max_solar_end_date  # noqa: SLF001
        after_max = max_solar + pd.Timedelta(days=1)
        holiday_on_max = KoreanLunarHoliday("Lunar Max Day", month=11, day=18)

        # Clamping when start_date equals _max_solar_end_date preserves max_solar.
        dates = holiday_on_max._reference_dates(max_solar, after_max)  # noqa: SLF001
        assert list(dates) == [max_solar]

        # Single-day query on _max_solar_end_date includes max_solar.
        dates = holiday_on_max._reference_dates(max_solar, max_solar)  # noqa: SLF001
        assert list(dates) == [max_solar]

        # Ranges starting after _max_solar_end_date still raise ValueError.
        with pytest.raises(ValueError, match="Cannot support date range after"):
            holiday_on_max._reference_dates(  # noqa: SLF001
                after_max, after_max + pd.Timedelta(days=1)
            )

        # Strict mode still raises ValueError when end_date exceeds _max_solar_end_date.
        with pytest.raises(ValueError, match="Cannot support date range after"):
            holiday_on_max._reference_dates(  # noqa: SLF001
                max_solar, after_max, strict=True
            )
