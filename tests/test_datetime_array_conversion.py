import warnings

import numpy as np
import pandas as pd
import pandas.testing as tm
import pytest

from exchange_calendars.exchange_calendar_xhkg import XHKGExchangeCalendar
from exchange_calendars.exchange_calendar_xnys import XNYSExchangeCalendar


@pytest.mark.parametrize("calendar_type", [XNYSExchangeCalendar, XHKGExchangeCalendar])
def test_timezone_aware_calendar_arrays(calendar_type):
    warning_type = getattr(pd.errors, "Pandas4Warning", FutureWarning)
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "error",
            message="Series.values returning an ndarray.*",
            category=warning_type,
        )
        calendar = calendar_type(start="2024-01-02", end="2024-01-05")
        for column, nanos in (
            ("open", calendar.opens_nanos),
            ("break_start", calendar.break_starts_nanos),
            ("break_end", calendar.break_ends_nanos),
            ("close", calendar.closes_nanos),
        ):
            expected = np.array(
                [value.value for value in calendar.schedule[column]], dtype=np.int64
            )
            np.testing.assert_array_equal(nanos, expected)
        minutes = calendar.minutes
        np.testing.assert_array_equal(
            calendar.minutes_nanos,
            np.array([minute.value for minute in minutes], dtype=np.int64),
        )
        tm.assert_index_equal(
            calendar.minutes_to_sessions(calendar.first_minutes), calendar.sessions
        )
