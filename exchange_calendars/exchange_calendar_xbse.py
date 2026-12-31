from datetime import time
from zoneinfo import ZoneInfo

import pandas as pd
from pandas.tseries.holiday import Holiday

from .common_holidays import (
    christmas,
    epiphany,
    orthodox_good_friday,
    orthodox_easter_monday,
    european_labour_day,
    orthodox_pentecost,
    new_years_day,
    orthodox_easter_observance,
)
from .exchange_calendar import HolidayCalendar, ExchangeCalendar

NewYearsDay = new_years_day()

DayAfterNewYearsDay = Holiday("Day After New Year's Day", month=1, day=2)

# Epiphany and the Synaxis of St. John the Baptist are public holidays under Law
# 52/2023, which came into force in March 2023 (therefore 2024 was the first year
# in which the holidays were observed).
# https://www.rubinian.com/legea-52-2023-completarea-art-139-1-legea-53-2003-codul-muncii
# BVB lists both as non-trading days:
# https://www.bvb.ro/TradingAndStatistics/TradingSessionSchedule
Epiphany = epiphany(start_date="2024")

SynaxisOfStJohnTheBaptist = Holiday(
    "Synaxis of St. John the Baptist", month=1, day=7, start_date="2024"
)

RomanianPrincipalitiesUnificationDay = Holiday(
    "Romanian Principalities Unification Day", month=1, day=24
)

OrthodoxGoodFriday = orthodox_good_friday()

OrthodoxEasterMonday = orthodox_easter_monday()

LabourDay = european_labour_day()


ChildrensDay = Holiday(
    "Children's Day",
    month=6,
    day=1,
)

OrthodoxPentecost = orthodox_pentecost()

DescentOfTheHolySpirit = Holiday(
    "Descent of the Holy Spirit",
    month=1,
    day=1,
    observance=orthodox_easter_observance(50),
)

StMarysDay = Holiday(
    "St. Mary's day",
    month=8,
    day=15,
)

StAndrewsDay = Holiday(
    "St. Andrew's day",
    month=11,
    day=30,
)

NationalDay = Holiday(
    "National Day",
    month=12,
    day=1,
)

ChristmasDay = christmas()

SecondDayOfChristmas = Holiday(
    "Second Day of Christmas",
    month=12,
    day=26,
)

# BVB decides each year whether to trade on 24 and 31 December. Both dates fell on
# a weekend in 2022 and 2023.
# TODO: add the dates of 2027 if BVB announces that there will be no trading.
ChristmasEveNewYearsEveClosures = [
    # https://www.bvb.ro/info/Anunturi/Anunt_program%20de%20tranzactionare%2024%20si%2031%20decembrie.pdf
    pd.Timestamp("2019-12-24"),
    pd.Timestamp("2019-12-31"),
    # https://www.bvb.ro/info/Anunturi/Anunt_Program%20tranzactionare%2024%20si%2031%20decembrie_13112020.pdf
    pd.Timestamp("2020-12-24"),
    pd.Timestamp("2020-12-31"),
    # https://m.bvb.ro/info/Anunturi/Announcement%20Trading%20days2021_29.11.2021.pdf
    pd.Timestamp("2021-12-24"),
    pd.Timestamp("2021-12-31"),
    # The daily figures of BVB's bulletin for December 2024 have no entry for either
    # date (pages 6 and 7).
    # https://www.bvb.ro/info/Rapoarte/Lunare/DECEMBRIE2024.pdf
    pd.Timestamp("2024-12-24"),
    pd.Timestamp("2024-12-31"),
    # https://m.bvb.ro/info/Anunturi/Anunt%20orar%20tranzactionare_05.12.2025.pdf
    pd.Timestamp("2025-12-24"),
    pd.Timestamp("2025-12-31"),
    # https://m.bvb.ro/info/Anunturi/Anunt%20orar%20tranzactionare_07.12.2026.pdf
    pd.Timestamp("2026-12-24"),
    pd.Timestamp("2026-12-31"),
]

# In 2018 BVB ran a shortened schedule on 24 and 31 December that ended at 14:00
# (continuous trading stopped at 13:45). NB the regular close of 17:45 is the end
# of continuous trading, not of the whole schedule.
# https://www.bvb.ro/AboutUs/MediaCenter/PressItem/Bucharest-Stock-Exchange-announces-shorter-trading-schedule-for-December-24th-and-31st/4869
EarlyCloses2018 = pd.DatetimeIndex(["2018-12-24", "2018-12-31"])


class XBSEExchangeCalendar(ExchangeCalendar):
    """
    Exchange calendar for the Bucharest Stock Exchange (XBSE).

    Open Time: 10:00 AM, EET
    Close Time: 5:45 PM, EET

    Regularly-Observed Holidays:
      - New Year's Day
      - Day after New Year's Day
      - Epiphany (from 2024)
      - Synaxis of St. John the Baptist (from 2024)
      - Romanian Principalities Unification Day
      - Orthodox Good Friday
      - Orthodox Easter Monday
      - Labour Day
      - Orthodox Pentecost
      - Descent of the Holy Spirit
      - Children's Day
      - Assumption of Virgin Mary
      - St Andrew's day
      - Christmas
      - Day after Christmas

    Ad hoc Holidays:
      - Christmas Eve and New Year's Eve (2019 to 2026)

    Early Closes (2:00 PM, EET):
      - Christmas Eve and New Year's Eve of 2018
    """

    name = "XBSE"

    tz = ZoneInfo("Europe/Bucharest")

    open_times = ((None, time(10)),)

    close_times = ((None, time(17, 45)),)

    @property
    def regular_holidays(self):
        return HolidayCalendar(
            [
                NewYearsDay,
                DayAfterNewYearsDay,
                Epiphany,
                SynaxisOfStJohnTheBaptist,
                RomanianPrincipalitiesUnificationDay,
                OrthodoxGoodFriday,
                OrthodoxEasterMonday,
                LabourDay,
                OrthodoxPentecost,
                DescentOfTheHolySpirit,
                ChildrensDay,
                StMarysDay,
                StAndrewsDay,
                NationalDay,
                ChristmasDay,
                SecondDayOfChristmas,
            ]
        )

    @property
    def adhoc_holidays(self) -> list[pd.Timestamp]:
        return ChristmasEveNewYearsEveClosures

    @property
    def special_closes_adhoc(self) -> list[tuple[time, pd.DatetimeIndex]]:
        return [(time(14), EarlyCloses2018)]
