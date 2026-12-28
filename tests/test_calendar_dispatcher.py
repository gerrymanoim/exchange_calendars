"""
Tests for ExchangeCalendarDispatcher.
"""

from unittest import TestCase
import re

import pandas as pd
import pytest

from exchange_calendars import ExchangeCalendar
from exchange_calendars.always_open import AlwaysOpenCalendar
from exchange_calendars.calendar_utils import ExchangeCalendarDispatcher
from exchange_calendars.exchange_calendar_iepa import IEPAExchangeCalendar
from exchange_calendars.errors import (
    CalendarNameCollision,
    CyclicCalendarAlias,
    InvalidCalendarName,
)


class CalendarDispatcherTestCase(TestCase):
    @classmethod
    def setup_class(cls):
        cls.dispatcher_kwargs = {
            "calendars": {},
            "calendar_factories": {"IEPA": IEPAExchangeCalendar},
            "aliases": {
                "IEPA_ALIAS": "IEPA",
                "IEPA_ALIAS_ALIAS": "IEPA_ALIAS",
            },
        }

    def setup_method(self, method):  # noqa: ARG002
        self.dispatcher = ExchangeCalendarDispatcher(
            # Make copies here so that tests that mutate the dispatcher dicts
            # are isolated from one another.
            **{k: v.copy() for k, v in self.dispatcher_kwargs.items()}
        )

    def teardown_method(self, method):  # noqa: ARG002
        self.dispatcher = None

    @classmethod
    def teardown_class(cls):
        cls.dispatcher_kwargs = None

    def test_follow_alias_chain(self):
        self.assertIs(
            self.dispatcher.get_calendar("IEPA_ALIAS"),
            self.dispatcher.get_calendar("IEPA"),
        )
        self.assertIs(
            self.dispatcher.get_calendar("IEPA_ALIAS_ALIAS"),
            self.dispatcher.get_calendar("IEPA"),
        )

    def test_add_new_aliases(self):
        with self.assertRaises(InvalidCalendarName):
            self.dispatcher.get_calendar("NOT_IEPA")

        self.dispatcher.register_calendar_alias("NOT_IEPA", "IEPA")

        self.assertIs(
            self.dispatcher.get_calendar("NOT_IEPA"),
            self.dispatcher.get_calendar("IEPA"),
        )

        self.dispatcher.register_calendar_alias(
            "IEPA_ALIAS_ALIAS_ALIAS", "IEPA_ALIAS_ALIAS"
        )
        self.assertIs(
            self.dispatcher.get_calendar("IEPA_ALIAS_ALIAS_ALIAS"),
            self.dispatcher.get_calendar("IEPA"),
        )

    def test_remove_aliases(self):
        self.dispatcher.deregister_calendar("IEPA_ALIAS_ALIAS")
        with self.assertRaises(InvalidCalendarName):
            self.dispatcher.get_calendar("IEPA_ALIAS_ALIAS")

    def test_reject_alias_that_already_exists(self):
        with self.assertRaises(CalendarNameCollision):
            self.dispatcher.register_calendar_alias("IEPA", "NOT_IEPA")

        with self.assertRaises(CalendarNameCollision):
            self.dispatcher.register_calendar_alias("IEPA_ALIAS", "NOT_IEPA")

    def test_allow_alias_override_with_force(self):
        self.dispatcher.register_calendar_type("OTHER", AlwaysOpenCalendar)
        self.dispatcher.register_calendar_alias("IEPA", "OTHER", force=True)
        self.assertIs(
            self.dispatcher.get_calendar("IEPA"),
            self.dispatcher.get_calendar("OTHER"),
        )
        self.assertDictEqual(
            self.dispatcher.names_to_aliases(),
            {"OTHER": ["IEPA"]},
        )

    def test_reject_cyclic_aliases(self):
        add_alias = self.dispatcher.register_calendar_alias

        add_alias("C", "IEPA")
        add_alias("B", "C")
        add_alias("A", "B")

        with self.assertRaises(CyclicCalendarAlias) as e:
            add_alias("C", "A", force=True)

        expected = "Cycle in calendar aliases: ['C' -> 'A' -> 'B' -> 'C']"
        self.assertEqual(str(e.exception), expected)
        # Rejecting a cycle with force=True must not corrupt existing entries.
        self.assertEqual(self.dispatcher.resolve_alias("C"), "IEPA")
        self.assertEqual(self.dispatcher.resolve_alias("A"), "IEPA")

        # Self-alias and alias-to-dependent-alias must also raise without
        # mutating existing registrations.
        with self.assertRaises(CyclicCalendarAlias):
            add_alias("IEPA", "IEPA", force=True)
        with self.assertRaises(CyclicCalendarAlias):
            add_alias("IEPA", "IEPA_ALIAS", force=True)
        self.assertEqual(self.dispatcher.resolve_alias("IEPA_ALIAS"), "IEPA")
        self.assertEqual(self.dispatcher.resolve_alias("IEPA_ALIAS_ALIAS"), "IEPA")

    def test_reject_alias_to_unregistered_calendar(self):
        with self.assertRaises(InvalidCalendarName):
            self.dispatcher.register_calendar_alias("FOO", "NONEXISTENT")

        self.assertFalse(self.dispatcher.has_calendar("FOO"))
        self.assertDictEqual(
            self.dispatcher.names_to_aliases(),
            {"IEPA": ["IEPA_ALIAS", "IEPA_ALIAS_ALIAS"]},
        )

        # Failed force=True must not deregister the existing calendar or its
        # aliases.
        with self.assertRaises(InvalidCalendarName):
            self.dispatcher.register_calendar_alias("IEPA", "NONEXISTENT", force=True)

        self.assertTrue(self.dispatcher.has_calendar("IEPA"))
        self.assertDictEqual(
            self.dispatcher.names_to_aliases(),
            {"IEPA": ["IEPA_ALIAS", "IEPA_ALIAS_ALIAS"]},
        )

        # Reject aliasing a pre-existing dangling alias.
        dangling_dispatcher = ExchangeCalendarDispatcher(
            calendars={},
            calendar_factories={"IEPA": IEPAExchangeCalendar},
            aliases={"DANGLING": "MISSING"},
        )
        with self.assertRaises(InvalidCalendarName):
            dangling_dispatcher.register_calendar_alias("FOO", "DANGLING")
        self.assertFalse(dangling_dispatcher.has_calendar("FOO"))

    def test_deregister_calendar_cleans_up_aliases(self):
        self.dispatcher.register_calendar_alias("IEPA_ALIAS_3", "IEPA_ALIAS_ALIAS")
        self.dispatcher.register_calendar_type("OTHER", AlwaysOpenCalendar)
        self.dispatcher.register_calendar_alias("OTHER_ALIAS", "OTHER")

        self.dispatcher.deregister_calendar("IEPA")

        for name in ("IEPA", "IEPA_ALIAS", "IEPA_ALIAS_ALIAS", "IEPA_ALIAS_3"):
            self.assertFalse(self.dispatcher.has_calendar(name))

        self.assertDictEqual(
            self.dispatcher.names_to_aliases(),
            {"OTHER": ["OTHER_ALIAS"]},
        )
        self.assertDictEqual(
            self.dispatcher.aliases_to_names(),
            {"OTHER_ALIAS": "OTHER"},
        )
        self.assertEqual(
            self.dispatcher.get_calendar_names(),
            ["OTHER", "OTHER_ALIAS"],
        )

        # Also verify deregistering a concrete calendar instance cleans up its
        # aliases.
        other_instance = AlwaysOpenCalendar()
        self.dispatcher.register_calendar("INST", other_instance)
        self.dispatcher.register_calendar_alias("INST_ALIAS", "INST")
        self.dispatcher.register_calendar_alias("INST_ALIAS_2", "INST_ALIAS")
        self.dispatcher.deregister_calendar("INST")
        for name in ("INST", "INST_ALIAS", "INST_ALIAS_2"):
            self.assertFalse(self.dispatcher.has_calendar(name))
        self.assertDictEqual(
            self.dispatcher.names_to_aliases(),
            {"OTHER": ["OTHER_ALIAS"]},
        )

    def test_deregister_intermediate_alias_cleans_up_transitive_aliases(self):
        self.dispatcher.register_calendar_alias("IEPA_ALIAS_3", "IEPA_ALIAS_ALIAS")
        self.dispatcher.register_calendar_alias("IEPA_SIBLING", "IEPA")

        self.dispatcher.deregister_calendar("IEPA_ALIAS")

        for name in ("IEPA_ALIAS", "IEPA_ALIAS_ALIAS", "IEPA_ALIAS_3"):
            self.assertFalse(self.dispatcher.has_calendar(name))

        self.assertTrue(self.dispatcher.has_calendar("IEPA"))
        self.assertTrue(self.dispatcher.has_calendar("IEPA_SIBLING"))
        self.assertDictEqual(
            self.dispatcher.names_to_aliases(),
            {"IEPA": ["IEPA_SIBLING"]},
        )
        self.assertDictEqual(
            self.dispatcher.aliases_to_names(),
            {"IEPA_SIBLING": "IEPA"},
        )

    def test_get_calendar_names(self):
        self.assertEqual(
            sorted(self.dispatcher.get_calendar_names()),
            ["IEPA", "IEPA_ALIAS", "IEPA_ALIAS_ALIAS"],
        )
        self.assertEqual(
            self.dispatcher.get_calendar_names(include_aliases=False),
            ["IEPA"],
        )

    def test_aliases_to_names(self):
        self.assertDictEqual(
            self.dispatcher.aliases_to_names(),
            {
                "IEPA_ALIAS": "IEPA",
                "IEPA_ALIAS_ALIAS": "IEPA",
            },
        )

    def test_names_to_aliases(self):
        self.assertDictEqual(
            self.dispatcher.names_to_aliases(),
            {"IEPA": ["IEPA_ALIAS", "IEPA_ALIAS_ALIAS"]},
        )

    def test_get_calendar(self):
        cal = self.dispatcher.get_calendar("IEPA")
        self.assertIsInstance(cal, ExchangeCalendar)

    def test_get_calendar_kwargs(self):
        start = pd.Timestamp("2020-01-02")
        end = pd.Timestamp("2020-01-31")
        cal = self.dispatcher.get_calendar("IEPA", start=start, end=end)
        self.assertEqual(cal.first_session, start)
        self.assertEqual(cal.last_session, end)

        self.dispatcher.register_calendar("iepa_instance", cal)
        error_msg = (
            f"Receieved calendar arguments although iepa_instance is registered"
            f" as a specific instance of class {cal.__class__}, not as a"
            f" calendar factory."
        )
        with pytest.raises(ValueError, match=re.escape(error_msg)):
            # Can only pass kwargs to registered factories (not calendar instances)
            self.dispatcher.get_calendar("iepa_instance", start=start)

        with pytest.raises(ValueError, match=re.escape(error_msg)):
            # Can only pass kwargs to registered factories (not calendar instances)
            self.dispatcher.get_calendar("iepa_instance", side="right")

    def test_get_calendar_cache(self):
        start = pd.Timestamp("2020-01-02")
        end = pd.Timestamp("2020-01-31")
        cal = self.dispatcher.get_calendar("IEPA", start=start, end=end, side="right")
        cal2 = self.dispatcher.get_calendar("IEPA", start=start, end=end, side="right")
        self.assertIs(cal, cal2)
        start += pd.DateOffset(days=1)
        cal3 = self.dispatcher.get_calendar("IEPA", start=start, end=end, side="right")
        self.assertIsNot(cal, cal3)
        cal4 = self.dispatcher.get_calendar("IEPA", start=start, end=end, side="right")
        self.assertIs(cal3, cal4)
        cal5 = self.dispatcher.get_calendar("IEPA", start=start, end=end, side="left")
        self.assertIsNot(cal4, cal5)
