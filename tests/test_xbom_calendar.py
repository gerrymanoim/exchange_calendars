import pytest

from exchange_calendars.exchange_calendar_xbom import XBOMExchangeCalendar
from .test_exchange_calendar import ExchangeCalendarTestBase
from .test_utils import T


class TestXBOMCalendar(ExchangeCalendarTestBase):
    @pytest.fixture(scope="class")
    @classmethod
    def calendar_cls(cls):
        yield XBOMExchangeCalendar

    @pytest.fixture
    def start_bound(self):
        yield T("1997-01-01")

    @pytest.fixture
    def end_bound(self):
        yield T("2027-12-31")

    @pytest.fixture
    def max_session_hours(self):
        # BSE is open from 9:15 am to 3:30 pm
        yield 6.25

    @pytest.fixture
    def regular_holidays_sample(self):
        yield [
            "1998-01-26",
            "1998-01-30",
            "1998-02-25",
            "1998-03-13",
            "1998-05-01",
            "1998-05-07",
            "1998-05-11",
            "1998-08-26",
            "1998-10-01",
            "1998-10-02",
            "1998-10-21",
            "1998-10-22",
            "1998-11-04",
            "2013-11-15",
            "2017-01-26",
            "2017-02-24",
            "2017-03-13",
            "2017-04-04",
            "2017-04-14",
            "2017-05-01",
            "2017-06-26",
            "2017-08-15",
            "2017-08-25",
            "2017-10-02",
            "2017-10-20",
            "2017-12-25",
            "2024-01-22",
            "2025-05-01",
            "2027-01-26",
            "2027-10-29",
        ]

    @pytest.fixture
    def non_holidays_sample(self):
        yield [
            # BSE traded on New Year's Day in each of these years.
            "1999-01-01",
            "2001-01-01",
            "2004-01-01",
            "2013-11-14",
            # Special weekend trading sessions
            "2015-02-28",
            "2020-02-01",
            "2024-01-20",
            "2025-02-01",
            "2026-02-01",
        ]
