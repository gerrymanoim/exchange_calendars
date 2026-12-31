#
# Copyright 2018 Quantopian, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from datetime import time
from zoneinfo import ZoneInfo

from pandas import Timestamp
from pandas.tseries.holiday import EasterMonday, GoodFriday, Holiday

from .common_holidays import (
    ascension_day,
    boxing_day,
    christmas,
    christmas_eve,
    european_labour_day,
    new_years_day,
    new_years_eve,
    whit_monday,
)
from .exchange_calendar import HolidayCalendar, ExchangeCalendar

# Regular Holidays
# ----------------
NewYearsDay = new_years_day()

# Berchtold's Day was a trading day in 2002 only.
# https://mondovisione.com/media-and-resources/news/change-in-swx-trading-hours-and-trading-calendar-effective-25-june-2001-2011124/
# Share prices show no trading on 2 January from 2003.
BerchtoldsDayUntil2001 = Holiday(
    "Berchtold's Day",
    month=1,
    day=2,
    end_date="2001-12-31",
)

BerchtoldsDayFrom2003 = Holiday(
    "Berchtold's Day",
    month=1,
    day=2,
    start_date="2003-01-01",
)

EuropeanLabourDay = european_labour_day()

# Ascension Day and Whit Monday were trading days in 2002 only.
# https://mondovisione.com/media-and-resources/news/change-in-swx-trading-hours-and-trading-calendar-effective-25-june-2001-2011124/
# https://www.eurex.com/resource/blob/279848/d2bb9462417d945975fe38c7c6e7db4c/data/cf0552004e.pdf.pdf
AscensionDayUntil2001 = ascension_day(end_date="2001-12-31")

AscensionDayFrom2003 = ascension_day(start_date="2003-01-01")

WhitMondayUntil2001 = whit_monday(end_date="2001-12-31")

WhitMondayFrom2003 = whit_monday(start_date="2003-01-01")

# Swiss National Day was a trading day from 2001 through 2005.
# https://mondovisione.com/media-and-resources/news/change-in-swx-trading-hours-and-trading-calendar-effective-25-june-2001-2011124/
# http://web.archive.org/web/20060324041803/http://www.swx.com/trading/information/calendar/2006/grid_en.html
SwissNationalDayUntil2000 = Holiday(
    "Swiss National Day",
    month=8,
    day=1,
    end_date="2000-12-31",
)

SwissNationalDayFrom2006 = Holiday(
    "Swiss National Day",
    month=8,
    day=1,
    start_date="2006-01-01",
)

# Share prices show that Christmas Eve and New Year's Eve were trading days in 1996
# and 1997. The years before 1996 have not been verified.
ChristmasEveUntil1995 = christmas_eve(end_date="1995-12-31")

ChristmasEveFrom1998 = christmas_eve(start_date="1998-01-01")

Christmas = christmas()

BoxingDay = boxing_day()

NewYearsEveUntil1995 = new_years_eve(end_date="1995-12-31")

NewYearsEveFrom1998 = new_years_eve(start_date="1998-01-01")


class XSWXExchangeCalendar(ExchangeCalendar):
    """
    Exchange calendar for the Swiss Exchange (XSWX)

    Open Time: 8:00 AM, CET, CEST in summer
    Close Time: 5:30 PM, CET, CEST in summer

    Regularly-Observed Holidays:
    - New Year's Day
    - Berchtold's Day (not observed in 2002)
    - Good Friday
    - Easter Monday
    - Labour Day
    - Ascension Day (not observed in 2002)
    - Whit Monday (not observed in 2002)
    - Swiss National Day (not observed 2001 through 2005)
    - Christmas Eve (not observed in 1996 and 1997)
    - Christmas Day
    - Boxing Day
    - New Year's Eve (not observed in 1996 and 1997)
    """

    name = "XSWX"

    tz = ZoneInfo("Europe/Zurich")

    open_times = ((None, time(9, 0)),)

    close_times = ((None, time(17, 30)),)

    @property
    def regular_holidays(self):
        return HolidayCalendar(
            [
                NewYearsDay,
                BerchtoldsDayUntil2001,
                BerchtoldsDayFrom2003,
                EasterMonday,
                GoodFriday,
                EuropeanLabourDay,
                AscensionDayUntil2001,
                AscensionDayFrom2003,
                WhitMondayUntil2001,
                WhitMondayFrom2003,
                SwissNationalDayUntil2000,
                SwissNationalDayFrom2006,
                ChristmasEveUntil1995,
                ChristmasEveFrom1998,
                Christmas,
                BoxingDay,
                NewYearsEveUntil1995,
                NewYearsEveFrom1998,
            ]
        )

    @property
    def adhoc_holidays(self):
        return [
            # The exchange closed on 3 January 2000 for the year 2000 changeover.
            # http://web.archive.org/web/20050225143657/http://www.swx.com:80/swx_messages/1999/swx7299_calendar.pdf
            Timestamp("2000-01-03")
        ]
