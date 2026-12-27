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

from pandas.tseries.holiday import EasterMonday, GoodFriday, Holiday

from .common_holidays import (
    boxing_day,
    christmas,
    christmas_eve,
    european_labour_day,
    new_years_day,
    new_years_eve,
)
from .exchange_calendar import WEEKDAYS, ExchangeCalendar, HolidayCalendar

NewYearsDay = new_years_day()

LabourDay = european_labour_day()

Ferragosto = Holiday("Ferragosto", month=8, day=15)

# Christmas Eve and New Year's Eve were full holidays through 2026. From 2027,
# both days are half trading days if they fall on weekdays. On half trading
# days, continuous trading ends at 13:55, the closing auction ends at 14:00,
# and trading-at-last ends at 14:05 CET. Trading After Hours is closed.
# Sources:
#   - https://www.borsaitaliana.it/borsaitaliana/calendario-e-orari-di-negoziazione/calendario-borsa-orari-di-negoziazione.en.htm
#   - https://www.borsaitaliana.it/borsaitaliana/calendario-e-orari-di-negoziazione/tradingcalendar2027.en.pdf
#   - https://www.borsaitaliana.it/borsaitaliana/regolamenti/avvisi/64942-2026-istr.pdf
#   - https://live.euronext.com/en/resources/trading-hours-holidays
ChristmasEveBefore2027 = christmas_eve(end_date="2027")
ChristmasEveInOrAfter2027 = christmas_eve(
    start_date="2027",
    days_of_week=WEEKDAYS,
)
Christmas = christmas()
BoxingDay = boxing_day()

NewYearsEveBefore2027 = new_years_eve(end_date="2027")
NewYearsEveInOrAfter2027 = new_years_eve(
    start_date="2027",
    days_of_week=WEEKDAYS,
)


class XMILExchangeCalendar(ExchangeCalendar):
    """
    Calendar for the Borsa Italiana in Milan, Italy.

    Open Time: 9:00 AM, CET (Central European Time)
    Close Time: 5:30 PM, CET (Central European Time)

    Regularly-Observed Holidays:
      - New Year's Day
      - Good Friday
      - Easter Monday
      - Labour Day
      - Ferragosto
      - Christmas Day
      - Boxing Day

    Holidays No Longer Observed:
      - Christmas Eve (until 2026, inclusive)
      - New Year's Eve (until 2026, inclusive)

    Early Closes:
      - Christmas Eve (from 2027)
      - New Year's Eve (from 2027)
    """

    # This time matches the other Euronext cash calendars (XPAR, XAMS, XBRU, XLIS)
    # and is the end of trading-at-last on half trading days per Italian Exchange
    # Notice n. 64942 (18 December 2026), Art. IA.4.3.1.
    regular_early_close = time(14, 5)

    name = "XMIL"

    # Rome is the same timezone as Milan.
    tz = ZoneInfo("Europe/Rome")

    open_times = ((None, time(9)),)

    close_times = ((None, time(17, 30)),)

    @property
    def regular_holidays(self):
        return HolidayCalendar(
            [
                NewYearsDay,
                GoodFriday,
                EasterMonday,
                LabourDay,
                Ferragosto,
                ChristmasEveBefore2027,
                Christmas,
                BoxingDay,
                NewYearsEveBefore2027,
            ]
        )

    @property
    def special_closes(self):
        return [
            (
                self.regular_early_close,
                HolidayCalendar([ChristmasEveInOrAfter2027, NewYearsEveInOrAfter2027]),
            ),
        ]
