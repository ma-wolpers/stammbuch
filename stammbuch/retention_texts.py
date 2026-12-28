"""What the programs say about deletion periods, so that all of them say it alike.

Only sentences that follow from a `RetentionStatus`. What a program deletes and what
stays is its own business.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, timedelta

from stammbuch.retention import RetentionState, RetentionStatus

_DATE = "%d.%m.%Y"
_SUGGESTED_DEFERRAL = timedelta(days=90)
_STATE_TEXTS = {
    RetentionState.DUE: "fällig seit {}",
    RetentionState.ANNOUNCED: "wird fällig am {}",
    RetentionState.DEFERRED: "zurückgestellt bis {}",
}
"""Texts of the states worth showing, most urgent first."""
_ORDER = tuple(_STATE_TEXTS)


def is_shown(status: RetentionStatus) -> bool:
    """Return whether the user should see the item; a period that is still running is no news."""
    return status.state in _STATE_TEXTS


def urgency(status: RetentionStatus) -> tuple[int, date]:
    """Return the sort key of a shown item: due before announced before put off, then by day.

    Args:
        status: Status for which :func:`is_shown` holds.
    """
    return _ORDER.index(status.state), status.due_on


def state_text(status: RetentionStatus) -> str:
    """Return e.g. ``fällig seit 11.09.2027``.

    Args:
        status: Status for which :func:`is_shown` holds.
    """
    return _STATE_TEXTS[status.state].format(status.due_on.strftime(_DATE))


def suggested_deferral(status: RetentionStatus, today: date) -> date:
    """Return the day proposed for a postponement.

    Args:
        status: Current status of the item.
        today: Day of the decision.
    """
    return max(today, status.due_on) + _SUGGESTED_DEFERRAL


def hint(statuses: Iterable[RetentionStatus]) -> str:
    """Return the line above a program's list; empty while nothing is due or announced.

    It names the menu entry ``Datei → Löschfristen``, which every program has there.

    Args:
        statuses: Status of every item.
    """
    states = [status.state for status in statuses]
    due, announced = states.count(RetentionState.DUE), states.count(RetentionState.ANNOUNCED)
    parts = [text for count, text in ((due, f"{due} fällig"), (announced, f"{announced} bald fällig")) if count]
    return f"Personenbezogene Daten: {', '.join(parts)}. Entscheiden unter Datei → Löschfristen." if parts else ""


def nothing_due(statuses: Iterable[RetentionStatus]) -> str:
    """Return the message when there is nothing to decide; it names the next day.

    Args:
        statuses: Status of every item.
    """
    days = [status.due_on for status in statuses]
    following = f" Nächster Termin: {min(days).strftime(_DATE)}." if days else ""
    return f"Löschfristen: Zurzeit ist nichts zu löschen.{following}"
