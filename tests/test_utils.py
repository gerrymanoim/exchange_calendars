import inspect

import pandas as pd
from pandas.testing import assert_index_equal as _pd_assert_index_equal


def T(x):  # noqa: N802
    return pd.Timestamp(x)


# pandas added `check_freq` to `assert_index_equal` in pandas 3.1.
# NOTE When the minimum supported version of pandas bumps to 3.1, this module's
# `assert_index_equal` can be removed and `assert_index_equal` imported from
# `pandas.testing` in its place.
_ASSERT_INDEX_EQUAL_HAS_CHECK_FREQ = (
    "check_freq" in inspect.signature(_pd_assert_index_equal).parameters
)


def assert_index_equal(left: pd.Index, right: pd.Index, **kwargs) -> None:
    """Assert `left` and `right` indices are equal.

    This function passes its arguments to `pandas.testing.assert_index_equal`. With
    pandas < 3.1 that function has no `check_freq` parameter, so this function drops
    any `check_freq` that it receives. pandas < 3.1 never checks the `freq` attributes
    of `left` and `right` (hence `check_freq=True` has no effect with pandas < 3.1).
    """
    if not _ASSERT_INDEX_EQUAL_HAS_CHECK_FREQ:
        kwargs.pop("check_freq", None)
    _pd_assert_index_equal(left, right, **kwargs)
