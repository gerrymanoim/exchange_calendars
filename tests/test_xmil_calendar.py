import pandas as pd
import pytest

from exchange_calendars.exchange_calendar_xmil import XMILExchangeCalendar
from .test_exchange_calendar import ExchangeCalendarTestBase


class TestXMILCalendar(ExchangeCalendarTestBase):
    @pytest.fixture(scope="class")
    @classmethod
    def calendar_cls(cls):
        yield XMILExchangeCalendar

    @pytest.fixture
    def max_session_hours(self):
        # The XMIL is open from 9:00 am to 5:30 pm.
        yield 8.5

    @pytest.fixture
    def regular_holidays_sample(self):
        yield [
            # 2018
            "2018-01-01",  # New Year's Day
            "2018-03-30",  # Good Friday
            "2018-04-02",  # Easter Monday
            "2018-05-01",  # Labor Day
            "2018-08-15",  # Ferragosto
            "2018-12-24",  # Christmas Eve
            "2018-12-25",  # Christmas Day
            "2018-12-26",  # Boxing Day
            "2018-12-31",  # New Year's Eve
            # 2026: final observance of Christmas Eve and New Year's Eve as
            # regular holidays.
            "2026-12-24",
            "2026-12-31",
        ]

    @pytest.fixture
    def non_holidays_sample(self):
        yield [
            # Holidays that fall on a weekend and are not made up. Ensure surrounding
            # days are not holidays.
            # In 2017 New Year's Day fell on a Sunday, so the Friday before and
            # the Monday after should both be open.
            "2016-12-30",
            "2017-01-02",
            # In 2015 Ferragosto fell on a Saturday, so the Friday before and
            # the Monday after should both be open.
            "2015-08-14",
            "2015-08-17",
            # In 2010 Labour Day fell on a Saturday, so the market should be
            # open on both the prior Friday and the following Monday.
            "2010-04-30",
            "2010-05-03",
            # Christmas also fell on a Saturday, meaning Boxing Day fell on a
            # Sunday. The market should be closed on Christmas Eve (Friday) but
            # still be open on both the prior Thursday and the next Monday.
            "2010-12-23",
            "2010-12-27",
            # From 2027, Christmas Eve and New Year's Eve are half trading days
            # rather than full holidays.
            "2027-12-24",
            "2027-12-31",
        ]

    @pytest.fixture
    def early_closes_sample(self):
        # From 2027, weekday Christmas Eve and New Year's Eve close early.
        yield ["2027-12-24", "2027-12-31"]

    @pytest.fixture
    def early_closes_sample_time(self):
        # Early close is 2:05 PM CET.
        yield pd.Timedelta(hours=14, minutes=5)

    @pytest.fixture
    def non_early_closes_sample(self):
        yield ["2027-12-23", "2027-12-30"]

    @pytest.fixture
    def non_early_closes_sample_time(self):
        yield pd.Timedelta(hours=17, minutes=30)

    def test_weekend_year_end_eves_from_2027(self, calendar_cls):
        # In 2028, Christmas Eve and New Year's Eve fall on Sundays. The
        # preceding Fridays should be regular full sessions, not early closes.
        cal = calendar_cls(start="2028-12-01", end="2028-12-31")
        assert cal.early_closes.empty
        assert cal.is_session("2028-12-22")
        assert cal.is_session("2028-12-29")
