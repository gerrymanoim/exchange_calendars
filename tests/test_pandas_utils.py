"""Tests for utils.pandas_utils module."""

import pandas as pd
import pytest

from exchange_calendars.calendar_helpers import UTC
from exchange_calendars.utils.pandas_utils import longest_run

from .test_utils import assert_index_equal


@pytest.mark.parametrize(
    "ser",
    [
        pd.Series([], dtype=bool),
        pd.Series([], index=pd.Index([], dtype="int64", name="idx"), dtype=bool),
        pd.Series([], index=pd.DatetimeIndex([], tz=UTC, name="sessions"), dtype=bool),
    ],
)
def test_longest_run_empty(ser: pd.Series) -> None:
    result = longest_run(ser)
    assert result.empty
    assert_index_equal(result, ser.index[:0])


@pytest.mark.parametrize(
    "ser",
    [
        pd.Series([False], index=[0]),
        pd.Series([False, False, False], index=pd.Index([10, 20, 30], name="idx")),
        pd.Series(
            [False, False, False],
            index=pd.date_range("2024-01-01", periods=3, tz=UTC, name="sessions"),
        ),
        pd.Series([False, pd.NA], index=[1, 2], dtype="boolean"),
    ],
)
def test_longest_run_all_false(ser: pd.Series) -> None:
    result = longest_run(ser)
    assert result.empty
    assert_index_equal(result, ser.index[:0])


@pytest.mark.parametrize(
    ("values", "expected_slice"),
    [
        ([True], slice(0, 1)),
        ([False, True, False], slice(1, 2)),
        ([True, True, True], slice(0, 3)),
        ([True, True, False, True], slice(0, 2)),
        ([True, False, True, True, True, False, True, True], slice(2, 5)),
        ([False, True, False, True, True], slice(3, 5)),
    ],
)
def test_longest_run_with_trues(values: list[bool], expected_slice: slice) -> None:
    idx = pd.date_range("2024-01-01", periods=len(values), tz=UTC, name="sessions")
    ser = pd.Series(values, index=idx)
    result = longest_run(ser)
    assert_index_equal(result, idx[expected_slice], check_freq=False)
