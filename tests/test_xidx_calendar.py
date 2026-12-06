import pytest
import pandas as pd

from exchange_calendars.exchange_calendar_xidx import XIDXExchangeCalendar
from .test_exchange_calendar import ExchangeCalendarTestBase


class TestXIDXCalendar(ExchangeCalendarTestBase):
    @pytest.fixture(scope="class")
    @classmethod
    def calendar_cls(cls):
        yield XIDXExchangeCalendar

    @pytest.fixture
    def max_session_hours(self):
        yield 6 + (5 / 6)

    @pytest.fixture
    def adhoc_holidays_sample(self):
        yield [
            # Independence Day joint holiday (IDX Peng-00149/BEI.POP/08-2025).
            "2025-08-18",
            # 2027 (IDX Peng-00169/BEI.POP/09-2026).
            "2027-01-05",  # Isra Mikraj of Prophet Muhammad SAW
            "2027-02-05",  # Commemoration of Chinese New Year 2578 Kongzili
            "2027-03-08",  # Hindu Saka New Year 1949
            "2027-03-09",  # Commemoration of Eid ul-Fitr 1448 Hijriyah
            "2027-03-10",  # Eid ul-Fitr 1448 Hijriyah
            "2027-03-11",  # Eid ul-Fitr 1448 Hijriyah
            "2027-03-12",  # Commemoration of Eid ul-Fitr 1448 Hijriyah
            "2027-03-15",  # Commemoration of Eid ul-Fitr 1448 Hijriyah
            "2027-03-25",  # Commemoration of Good Friday
            "2027-05-17",  # Eid al-Adha 1448 Hijriyah
            "2027-05-18",  # Commemoration of Eid al-Adha 1448 Hijriyah
            "2027-05-19",  # Commemoration of Vesak Day 2571 BE
            "2027-05-20",  # Vesak Day 2571 BE
        ]

    # Calendar-specific tests

    def test_trading_days(self, default_calendar):
        cal = default_calendar
        # Data obtained from https://www.idx.co.id/en-us/news/trading-holiday/
        expected_trading_days = {
            # year: (trading days in year, [trading days in each month])
            2016: (246, [20, 20, 21, 21, 20, 22, 16, 22, 21, 21, 22, 20]),
            2017: (238, [21, 19, 22, 17, 20, 15, 21, 22, 19, 22, 22, 18]),
            # NOTE: The website says only 21 trading days for July 2018.
            2018: (240, [22, 19, 21, 21, 20, 13, 22, 21, 19, 23, 21, 18]),
            2019: (245, [22, 19, 20, 19, 21, 15, 23, 22, 21, 23, 21, 19]),
            2020: (242, [22, 20, 21, 21, 16, 21, 22, 18, 22, 19, 21, 19]),
            2021: (247, [20, 19, 22, 21, 17, 21, 21, 20, 22, 20, 22, 22]),
            2022: (250, [21, 18, 22, 20, 18, 21, 21, 22, 22, 21, 22, 22]),
            2023: (239, [21, 20, 21, 14, 21, 17, 20, 22, 20, 22, 22, 19]),
            2024: (237, [22, 18, 18, 16, 18, 18, 23, 22, 20, 23, 20, 19]),
            2025: (236, [19, 20, 19, 16, 17, 18, 23, 20, 21, 23, 20, 20]),
            2026: (239, [20, 18, 17, 21, 16, 20, 23, 19, 22, 22, 21, 20]),
        }
        for year, (total_days, monthly_days) in expected_trading_days.items():
            assert sum(monthly_days) == total_days  # Sanity check

            sessions = cal.sessions[cal.sessions.year == year]
            assert total_days == len(sessions), year

    @pytest.mark.parametrize(
        "year, holidays",
        [
            (
                2026,
                [
                    "2026-01-01",  # New Year 2026
                    "2026-01-16",  # Isra Mikraj of Prophet Muhammad SAW
                    "2026-02-16",  # Commemoration of Chinese New Year 2577 Kongzili
                    "2026-02-17",  # Chinese New Year 2577 Kongzili
                    "2026-03-18",  # Commemoration of Hindu Saka New Year 1948
                    "2026-03-19",  # Hindu Saka New Year 1948
                    "2026-03-20",  # Commemoration of Eid ul-Fitr 1447 Hijriyah
                    "2026-03-23",  # Commemoration of Eid ul-Fitr 1447 Hijriyah
                    "2026-03-24",  # Commemoration of Eid ul-Fitr 1447 Hijriyah
                    "2026-04-03",  # Good Friday
                    "2026-05-01",  # Labor Day
                    "2026-05-14",  # Ascension Day Of Jesus Christ
                    "2026-05-15",  # Commemoration of Ascension Day
                    "2026-05-27",  # Eid al-Adha 1447 Hijriyah
                    "2026-05-28",  # Commemoration of Eid al-Adha 1447 Hijriyah
                    "2026-06-01",  # Pancasila Day
                    "2026-06-16",  # Islamic New Year 1448 Hijriyah
                    "2026-08-17",  # Independence Day of Indonesia
                    "2026-08-25",  # Birth of Prophet Muhammad
                    "2026-12-24",  # Commemoration Of Christmas Day
                    "2026-12-25",  # Christmas Day
                    "2026-12-31",  # Trading Holiday
                ],
            ),
            (
                2019,
                [
                    "2019-01-01",  # New Year 2019
                    "2019-02-05",  # Chinese New Year 2570 Kongzili
                    "2019-03-07",  # Hindu Saka New Year 1941
                    "2019-04-03",  # Isra Mikraj of Prophet Muhammad SAW
                    "2019-04-17",  # Indonesia General Election 2019
                    "2019-04-19",  # Good Friday
                    "2019-05-01",  # Labor Day
                    "2019-05-30",  # Ascension Day Of Jesus Christ
                    "2019-06-03",  # Commemoration of Eid ul-Fitr 1440 Hijriyah
                    "2019-06-04",  # Commemoration of Eid ul-Fitr 1440 Hijriyah
                    "2019-06-05",  # Eid ul-Fitr 1440 Hijriyah
                    "2019-06-06",  # Eid ul-Fitr 1440 Hijriyah
                    "2019-06-07",  # Commemoration of Eid ul-Fitr 1440 Hijriyah
                    "2019-12-24",  # Commemoration Of Christmas Day
                    "2019-12-25",  # Christmas Day
                    "2019-12-31",  # Trading Holiday
                ],
            ),
            (
                2018,
                [
                    "2018-01-01",  # New Year 2018
                    "2018-02-16",  # Chinese New Year 2569 Kongzili
                    "2018-03-17",  # Hindu Saka New Year 1940.
                    "2018-03-30",  # Good Friday
                    "2018-04-14",  # Isra Mikraj of Prophet Muhammad SAW
                    "2018-05-01",  # Labor Day
                    "2018-05-10",  # Ascension Day Of Jesus Christ
                    "2018-05-29",  # Vesak Day 2562
                    "2018-06-01",  # Pancasila Day
                    "2018-06-11",  # Commemoration of Eid ul-Fitr 1439 Hijriyah
                    "2018-06-12",  # Commemoration of Eid ul-Fitr 1439 Hijriyah
                    "2018-06-13",  # Commemoration of Eid ul-Fitr 1439 Hijriyah
                    "2018-06-14",  # Commemoration of Eid ul-Fitr 1439 Hijriyah
                    "2018-06-15",  # Eid ul-Fitr 1440 Hijriyah
                    "2018-06-18",  # Commemoration of Eid ul-Fitr 1439 Hijriyah
                    "2018-06-19",  # Commemoration of Eid ul-Fitr 1439 Hijriyah
                    "2018-08-17",  # Independence Day of Indonesia
                    "2018-08-22",  # Eid al-Adha 1439 Hijriyah
                    "2018-09-11",  # Islamic New Year 1442 Hijriyah
                    "2018-11-20",  # Birth of Prophet Muhammad
                    "2018-12-24",  # Commemoration Of Christmas Day
                    "2018-12-25",  # Christmas Day
                    "2018-12-31",  # Trading Holiday
                ],
            ),
        ],
    )
    def test_holidays_in_year(self, default_calendar, year, holidays):
        cal = default_calendar
        days = pd.date_range(start=f"{year}-01-01", end=f"{year}-12-31", freq="B")
        days = days.strftime("%Y-%m-%d")

        for holiday in holidays:
            # Sanity check
            assert holiday in days or pd.Timestamp(holiday).weekday() in (5, 6)

        for day in days:
            if day in holidays:
                assert not cal.is_session(day)
            else:
                assert cal.is_session(day)
