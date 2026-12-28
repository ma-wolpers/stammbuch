"""When personal data of a school year is due for deletion (storage limitation).

The rule only says *when*. Announcing, confirming and deleting is up to the
programs; nothing here may be read as permission to delete without asking.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum

from stammbuch.school_term import DEFAULT_YEAR_END, SchoolYear, SchoolYearEnd

YEAR_END_KEY = "retention_year_end"
GRACE_WEEKS_KEY = "retention_grace_weeks"
NOTICE_DAYS_KEY = "retention_notice_days"
REMAINDER_KEY = "retention_remainder"
_DAYS_PER_WEEK = 7
MAX_DEFERRAL_DAYS = 366
"""Longest postponement; also catches a mistyped year."""


class Remainder(Enum):
    """What may be left after deletion."""

    SCRAMBLED = "verwuerfelt"
    """Marks and records without names, seats and references to persons."""
    NOTHING = "nichts"
    """Nothing at all."""


class RetentionState(Enum):
    """Where the data of a school year stands on a given day."""

    RUNNING = "laeuft"
    ANNOUNCED = "angekuendigt"
    DUE = "faellig"
    DEFERRED = "zurueckgestellt"


@dataclass(frozen=True, slots=True)
class Deferral:
    """A deliberate postponement by the user.

    Attributes:
        until: First day on which the data counts as due again.
        reason: Why it is still needed; must not be blank.
    """

    until: date
    reason: str

    def __post_init__(self) -> None:
        """Reject a postponement without a reason.

        Raises:
            ValueError: ``reason`` is blank.
        """
        if not self.reason.strip():
            raise ValueError("Zum Zurückstellen gehört ein Grund.")

    @classmethod
    def decided_on(cls, today: date, until: date, reason: str) -> Deferral:
        """Return a new postponement, checked against the day of the decision.

        Stored postponements are read with the constructor instead; they may lie in the past.

        Args:
            today: Day of the decision.
            until: First day on which the data counts as due again.
            reason: Why it is still needed.

        Raises:
            ValueError: No reason, not in the future or further away than
                :data:`MAX_DEFERRAL_DAYS`; the text is meant for the user.
        """
        if until <= today:
            raise ValueError("Das Datum muss in der Zukunft liegen.")
        if (until - today).days > MAX_DEFERRAL_DAYS:
            raise ValueError("Höchstens ein Jahr zurückstellen, danach neu entscheiden.")
        return cls(until, reason)


@dataclass(frozen=True, slots=True)
class RetentionStatus:
    """Result of the rule for one school year.

    Attributes:
        state: State on the day asked for.
        due_on: First day on which the data is due, postponement included.
    """

    state: RetentionState
    due_on: date


@dataclass(frozen=True, slots=True)
class RetentionPolicy:
    """The user's settings for deletion periods.

    Attributes:
        year_end: Last day of every school year.
        grace_days: Days between the end of the school year and the due day.
        notice_days: Days before the due day on which the announcement starts.
        remainder: What is left after deletion.
    """

    year_end: SchoolYearEnd = DEFAULT_YEAR_END
    grace_days: int = 42
    notice_days: int = 14
    remainder: Remainder = Remainder.SCRAMBLED

    def __post_init__(self) -> None:
        """Reject negative periods.

        Raises:
            ValueError: ``grace_days`` or ``notice_days`` is negative.
        """
        if self.grace_days < 0 or self.notice_days < 0:
            raise ValueError("Fristen dürfen nicht negativ sein.")

    @classmethod
    def from_settings(cls, raw: Mapping[str, object]) -> RetentionPolicy:
        """Read the policy from stored settings; a missing or ``None`` value means the default.

        An unusable value is an error, never silently the default: the user would
        believe in a period that does not apply.

        Args:
            raw: Values under the keys of this module.

        Raises:
            ValueError: A value is unusable; the text is meant for the user.
        """
        values = {**cls().to_settings(), **{key: value for key, value in raw.items() if value is not None}}
        try:
            weeks, notice = int(values[GRACE_WEEKS_KEY]), int(values[NOTICE_DAYS_KEY])
            remainder = Remainder(values[REMAINDER_KEY])
        except (TypeError, ValueError):
            raise ValueError("Die Einstellungen zu den Löschfristen sind nicht lesbar.") from None
        return cls(SchoolYearEnd.parse(str(values[YEAR_END_KEY])), weeks * _DAYS_PER_WEEK, notice, remainder)

    def to_settings(self) -> dict[str, object]:
        """Return the policy as raw settings (whole weeks, written end of the school year)."""
        return {
            YEAR_END_KEY: str(self.year_end),
            GRACE_WEEKS_KEY: self.grace_days // _DAYS_PER_WEEK,
            NOTICE_DAYS_KEY: self.notice_days,
            REMAINDER_KEY: self.remainder.value,
        }

    def due_on(self, school_year: SchoolYear, *, hold_years: int = 0) -> date:
        """Return the first day on which data of *school_year* is due, without postponement.

        Args:
            school_year: School year the data belongs to.
            hold_years: Extra years to keep, e.g. 2 for final examinations.

        Raises:
            ValueError: ``hold_years`` is negative.
        """
        if hold_years < 0:
            raise ValueError("Aufbewahrungsjahre dürfen nicht negativ sein.")
        last_day = SchoolYear(school_year.start_year + hold_years).last_day(self.year_end)
        return last_day + timedelta(days=self.grace_days)

    def status(
        self, school_year: SchoolYear, today: date, *, deferral: Deferral | None = None, hold_years: int = 0
    ) -> RetentionStatus:
        """Return the state of *school_year* on *today*.

        A postponement only moves the due day back, never forward, and only shows
        once the announcement would have started.

        Args:
            school_year: School year the data belongs to.
            today: The day to judge; passed in so that the rule stays testable.
            deferral: Postponement chosen by the user, if any.
            hold_years: Extra years to keep, e.g. 2 for final examinations.
        """
        regular = self.due_on(school_year, hold_years=hold_years)
        due = max(regular, deferral.until) if deferral else regular
        if today >= due:
            state = RetentionState.DUE
        elif today < regular - timedelta(days=self.notice_days):
            state = RetentionState.RUNNING
        elif due > regular:
            state = RetentionState.DEFERRED
        else:
            state = RetentionState.ANNOUNCED
        return RetentionStatus(state, due)
