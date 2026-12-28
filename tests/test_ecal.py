"""Tests for the ecal CLI module."""

import pytest

import exchange_calendars as xcals
from exchange_calendars import ecal, errors


def test_render_month_sunday_start_has_no_blank_line():
    cal = xcals.get_calendar("XNYS", start="2026-01-15", end="2026-03-15")
    rendered = ecal._render_month(cal, 2026, 2, print_year=True)  # noqa: SLF001

    assert rendered == (
        "       February 2026\n"
        " Su  Mo  Tu  We  Th  Fr  Sa\n"
        "[ 1]  2   3   4   5   6 [ 7]\n"
        "[ 8]  9  10  11  12  13 [14]\n"
        "[15][16] 17  18  19  20 [21]\n"
        "[22] 23  24  25  26  27 [28]\n"
    )


def test_render_month_non_sunday_start():
    cal = xcals.get_calendar("XNYS", start="2025-12-15", end="2026-02-15")
    rendered = ecal._render_month(cal, 2026, 1, print_year=True)  # noqa: SLF001
    lines = rendered.splitlines()

    assert lines[0] == "        January 2026"
    assert lines[1] == " Su  Mo  Tu  We  Th  Fr  Sa"
    assert lines[2] == "                [ 1]  2 [ 3]"


def test_main_full_year_aligns_sunday_starting_months(capsys):
    ecal.main(["ecal", "XNYS", "2026"])
    lines = capsys.readouterr().out.splitlines()

    assert lines[1].strip().startswith("January")
    assert lines[2] == (
        " Su  Mo  Tu  We  Th  Fr  Sa"
        "     Su  Mo  Tu  We  Th  Fr  Sa"
        "     Su  Mo  Tu  We  Th  Fr  Sa"
    )
    assert lines[3] == (
        "                [ 1]  2 [ 3]"
        "   [ 1]  2   3   4   5   6 [ 7]"
        "   [ 1]  2   3   4   5   6 [ 7]"
    )


@pytest.mark.parametrize("bad_month", ["0", "13", "-1", "99"])
def test_parse_args_rejects_out_of_range_month(bad_month, capsys):
    with pytest.raises(SystemExit) as exc_info:
        ecal.parse_args(["ecal", "XNYS", bad_month, "2026"])

    assert exc_info.value.code == -1
    stderr = capsys.readouterr().err
    assert "MONTH" in stderr
    assert bad_month in stderr


@pytest.mark.parametrize("month", [1, 12])
def test_parse_args_accepts_boundary_months(month):
    cal, year, parsed_month = ecal.parse_args(["ecal", "XNYS", str(month), "2026"])

    assert cal.name == "XNYS"
    assert year == 2026
    assert parsed_month == month


def test_main_historical_year_outside_default_bounds(capsys):
    ecal.main(["ecal", "XNYS", "2000"])
    out = capsys.readouterr().out

    assert "2000" in out
    assert "January" in out
    assert "December" in out


def test_main_historical_month_and_alias(capsys):
    ecal.main(["ecal", "NYSE", "1", "2000"])
    lines = capsys.readouterr().out.splitlines()

    assert lines[0] == "        January 2000"
    assert lines[2] == "                        [ 1]"
    assert lines[3] == "[ 2]  3   4   5   6   7 [ 8]"


def test_main_future_year_outside_default_bounds(capsys):
    ecal.main(["ecal", "XNYS", "2035"])
    out = capsys.readouterr().out

    assert "2035" in out
    assert "January" in out
    assert "December" in out


def test_main_calendar_at_bound_min_with_leading_non_sessions(capsys):
    # XTKS bound_min is 1997-01-01. Its first session is 1997-01-06.
    ecal.main(["ecal", "XTKS", "1", "1997"])
    lines = capsys.readouterr().out.splitlines()

    assert lines[0] == "        January 1997"
    assert lines[2] == "            [ 1][ 2][ 3][ 4]"
    assert lines[3] == "[ 5]  6   7   8   9  10 [11]"


def test_main_calendar_at_bound_max_with_trailing_non_sessions(capsys):
    # XKRX bound_max is 2050-12-31. Its last session is 2050-12-29.
    ecal.main(["ecal", "XKRX", "12", "2050"])
    lines = capsys.readouterr().out.splitlines()

    assert lines[0] == "       December 2050"
    assert lines[-2].endswith(" 29 [30][31]")


def test_main_calendar_month_within_mid_month_bound_min(capsys):
    # XDFM bound_min is 2022-01-03.
    ecal.main(["ecal", "XDFM", "2", "2022"])
    lines = capsys.readouterr().out.splitlines()

    assert lines[0] == "       February 2022"


@pytest.mark.parametrize(
    "argv",
    [
        ["ecal", "XTKS", "1990"],
        ["ecal", "XBOM", "2030"],
        ["ecal", "XDFM", "2022"],
    ],
)
def test_parse_args_errors_outside_calendar_bounds(argv, capsys):
    with pytest.raises(SystemExit) as exc_info:
        ecal.parse_args(argv)

    assert exc_info.value.code == -1
    assert capsys.readouterr().err.strip()


def test_parse_args_supports_registered_calendar_instance():
    cal_instance = xcals.get_calendar("XNYS", start="2026-01-15", end="2026-03-15")
    name = "TEST_ECAL_REGISTERED_INSTANCE"
    xcals.register_calendar(name, cal_instance)
    try:
        cal, year, month = ecal.parse_args(["ecal", name, "2", "2026"])
        assert cal is cal_instance
        assert year == 2026
        assert month == 2
    finally:
        xcals.deregister_calendar(name)


def test_render_month_raises_oob_for_uncovered_calendar():
    cal = xcals.get_calendar("XNYS", start="2026-01-01", end="2026-12-31")
    with pytest.raises(errors.DateOutOfBounds):
        ecal._render_month(cal, 2000, 1, print_year=True)  # noqa: SLF001
