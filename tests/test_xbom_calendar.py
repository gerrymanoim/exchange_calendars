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
        yield T("2026-12-31")

    @pytest.fixture
    def max_session_hours(self):
        # BSE is open from 9:15 am to 3:30 pm
        yield 6.25

    @pytest.fixture
    def regular_holidays_sample(self):
        yield [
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
        ]

    @pytest.fixture
    def non_holidays_sample(self):
        yield [
            # Special trading session on Saturday, January 20, 2024.
            "2024-01-20",
            # Special trading session on Saturday, February 1, 2025.
            "2025-02-01",
        ]

    @pytest.mark.parametrize(
        ("date", "opening", "closing"),
        [
            ("2023-11-12", "18:15", "19:15"),
            ("2024-11-01", "18:00", "19:00"),
            ("2025-10-21", "13:45", "14:45"),
            ("2026-11-08", "14:20", "15:30"),
        ],
    )
    def test_muhurat_session(
        self, default_calendar, one_minute, date, opening, closing
    ):
        cal = default_calendar
        market_open = T(f"{date} {opening}").tz_localize("Asia/Kolkata")
        market_close = T(f"{date} {closing}").tz_localize("Asia/Kolkata")

        assert cal.is_session(date)
        assert cal.session_open_close(date) == (market_open, market_close)
        assert not cal.is_trading_minute(market_open - one_minute)
        assert cal.is_trading_minute(market_open)
        assert cal.is_trading_minute(market_close - one_minute)
        assert not cal.is_trading_minute(market_close + one_minute)

    @pytest.mark.parametrize("date", ["2023-11-11", "2025-10-22", "2026-11-07"])
    def test_muhurat_neighboring_closures(self, default_calendar, date):
        assert not default_calendar.is_session(date)
