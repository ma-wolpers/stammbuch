"""Deletion periods: border days, postponement, longer keeping of final examinations."""

from datetime import date

import pytest

from stammbuch.retention import Deferral, Remainder, RetentionPolicy, RetentionState
from stammbuch.school_term import SchoolTerm, SchoolYear, SchoolYearEnd

POLICY = RetentionPolicy()
YEAR = SchoolYear(2026)


def test_both_half_years_are_due_together():
    """31 July 2027 plus six weeks, for ``26-2`` as for ``27-1``."""
    due = {POLICY.due_on(SchoolTerm.parse(term).school_year) for term in ("26-2", "27-1")}
    assert due == {date(2027, 9, 11)}


@pytest.mark.parametrize(
    ("today", "state"),
    [
        (date(2027, 8, 27), RetentionState.RUNNING),
        (date(2027, 8, 28), RetentionState.ANNOUNCED),
        (date(2027, 9, 10), RetentionState.ANNOUNCED),
        (date(2027, 9, 11), RetentionState.DUE),
        (date(2030, 1, 1), RetentionState.DUE),
    ],
)
def test_border_days(today, state):
    """The announcement starts 14 days before the due day."""
    assert POLICY.status(YEAR, today).state is state


@pytest.mark.parametrize(
    ("today", "state"),
    [
        (date(2027, 8, 27), RetentionState.RUNNING),
        (date(2027, 8, 28), RetentionState.DEFERRED),
        (date(2027, 11, 30), RetentionState.DEFERRED),
        (date(2027, 12, 1), RetentionState.DUE),
    ],
)
def test_postponement(today, state):
    """Postponed data becomes due again on the chosen day."""
    status = POLICY.status(YEAR, today, deferral=Deferral(date(2027, 12, 1), "Einspruch"))
    assert (status.state, status.due_on) == (state, date(2027, 12, 1))


def test_postponement_never_shortens_the_period():
    """A day before the regular due day changes nothing."""
    early = Deferral(date(2027, 9, 1), "Test")
    assert POLICY.status(YEAR, date(2027, 9, 5), deferral=early) == POLICY.status(YEAR, date(2027, 9, 5))


def test_postponement_needs_a_reason():
    """Without a reason the postponement is rejected."""
    with pytest.raises(ValueError, match="Grund"):
        Deferral(date(2027, 12, 1), "  ")


def test_final_examinations_are_kept_two_years_longer():
    """``hold_years`` moves the end of the school year, the grace period stays."""
    assert POLICY.due_on(YEAR, hold_years=2) == date(2029, 9, 11)


def test_settings_move_the_due_day():
    """Year end and grace period are adjustable, negative periods are not."""
    assert RetentionPolicy(SchoolYearEnd(6, 30), grace_days=0).due_on(YEAR) == date(2027, 6, 30)
    with pytest.raises(ValueError):
        RetentionPolicy(grace_days=-1)
    with pytest.raises(ValueError):
        POLICY.due_on(YEAR, hold_years=-1)


def test_settings_roundtrip_and_defaults():
    """Missing and ``None`` values mean the default; dialog values may be text."""
    assert RetentionPolicy.from_settings({}) == RetentionPolicy.from_settings({"retention_grace_weeks": None}) == POLICY
    policy = RetentionPolicy(SchoolYearEnd(8, 15), 21, 7, Remainder.NOTHING)
    assert RetentionPolicy.from_settings(policy.to_settings()) == policy
    assert RetentionPolicy.from_settings({"retention_grace_weeks": "3"}).grace_days == 21


@pytest.mark.parametrize(
    "raw",
    [
        {"retention_year_end": "31.02."},
        {"retention_year_end": "Sommer"},
        {"retention_grace_weeks": "bald"},
        {"retention_grace_weeks": -1},
        {"retention_remainder": "etwas"},
    ],
)
def test_unusable_settings_are_never_replaced_silently(raw):
    """A period the user did not choose must not apply unnoticed."""
    with pytest.raises(ValueError):
        RetentionPolicy.from_settings(raw)


@pytest.mark.parametrize(
    ("until", "reason", "text"),
    [
        (date(2027, 9, 11), "Nachprüfung", "Zukunft"),
        (date(2072, 9, 12), "Nachprüfung", "ein Jahr"),
        (date(2027, 12, 1), " ", "Grund"),
    ],
)
def test_new_postponement_is_checked(until, reason, text):
    """Today, a mistyped year and a missing reason are refused."""
    with pytest.raises(ValueError, match=text):
        Deferral.decided_on(date(2027, 9, 11), until, reason)
    assert Deferral.decided_on(date(2027, 9, 11), date(2028, 9, 11), "x").until == date(2028, 9, 11)
