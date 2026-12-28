"""Sentences about deletion periods: order, dates, the line above a list."""

from datetime import date

from stammbuch.retention import RetentionState, RetentionStatus
from stammbuch.retention_texts import hint, is_shown, nothing_due, state_text, suggested_deferral, urgency

DUE = RetentionStatus(RetentionState.DUE, date(2027, 9, 11))
ANNOUNCED = RetentionStatus(RetentionState.ANNOUNCED, date(2027, 9, 11))
DEFERRED = RetentionStatus(RetentionState.DEFERRED, date(2027, 12, 1))
RUNNING = RetentionStatus(RetentionState.RUNNING, date(2028, 9, 11))


def test_shown_items_in_order_of_urgency():
    """Due first; a running period does not appear."""
    shown = sorted(filter(is_shown, [DEFERRED, RUNNING, ANNOUNCED, DUE]), key=urgency)
    assert [state_text(status) for status in shown] == [
        "fällig seit 11.09.2027", "wird fällig am 11.09.2027", "zurückgestellt bis 01.12.2027",
    ]


def test_hint_counts_only_what_needs_attention():
    """Put off and running items stay silent."""
    assert hint([DUE, DUE, ANNOUNCED, DEFERRED, RUNNING]).startswith("Personenbezogene Daten: 2 fällig, 1 bald fällig.")
    assert hint([DEFERRED, RUNNING]) == ""


def test_nothing_due_names_the_next_day():
    """The earliest one, or none at all."""
    assert nothing_due([RUNNING, DEFERRED]).endswith("Nächster Termin: 01.12.2027.")
    assert "Termin" not in nothing_due([])


def test_suggested_deferral_counts_from_the_later_day():
    """An announced item is not put off to a day before it is due."""
    assert suggested_deferral(DUE, date(2027, 10, 1)) == date(2027, 12, 30)
    assert suggested_deferral(ANNOUNCED, date(2027, 9, 1)) == date(2027, 12, 10)
