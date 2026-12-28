"""School half-year and school year (single source for their arithmetic).

A half-year is written ``JJ-H`` with the calendar year in which it begins:
``26-2`` runs from summer 2026 to winter 2027, ``27-1`` from February to summer
2027. Both belong to school year 2026/27, although their year numbers differ.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta

_TERM = re.compile(r"(\d{2})-([12])")
_TERM_IN_TEXT = re.compile(r"\b(\d{2}-[12])\b")
_DAY_AND_MONTH = re.compile(r"(\d{1,2})\.(\d{1,2})\.?")
_CENTURY = 2000
_WINTER_TERM_LAST_MONTH = 1
"""The half-year that began in summer ends with January."""


@dataclass(frozen=True, slots=True)
class SchoolYearEnd:
    """Calendar day on which every school year ends (default 31 July).

    Attributes:
        month: Month of the last day.
        day: Day of the last day.
    """

    month: int = 7
    day: int = 31

    def __post_init__(self) -> None:
        """Reject days that do not exist in every year.

        Raises:
            ValueError: Month and day are no valid date in a common year.
        """
        date(2001, self.month, self.day)

    @classmethod
    def parse(cls, text: str) -> SchoolYearEnd:
        """Read day and month such as ``31.07.``; the last point may be missing.

        Args:
            text: The written form.

        Raises:
            ValueError: The text is no day that exists in every year.
        """
        match = _DAY_AND_MONTH.fullmatch(str(text or "").strip())
        try:
            if match is not None:
                return cls(int(match.group(2)), int(match.group(1)))
        except ValueError:
            pass
        raise ValueError("Das Ende des Schuljahrs muss ein Tag wie '31.07.' sein.")

    def __str__(self) -> str:
        """Return the written form, e.g. ``31.07.``."""
        return f"{self.day:02d}.{self.month:02d}."


DEFAULT_YEAR_END = SchoolYearEnd()


@dataclass(frozen=True, slots=True, order=True)
class SchoolYear:
    """A school year, identified by the calendar year in which it begins.

    Attributes:
        start_year: ``2026`` for 2026/27.
    """

    start_year: int

    @classmethod
    def containing(cls, day: date, year_end: SchoolYearEnd = DEFAULT_YEAR_END) -> SchoolYear:
        """Return the school year a calendar day belongs to.

        Args:
            day: Any day; the last day itself still belongs to the ending year.
            year_end: Last day of the school year.
        """
        ended = day > date(day.year, year_end.month, year_end.day)
        return cls(day.year if ended else day.year - 1)

    def last_day(self, year_end: SchoolYearEnd = DEFAULT_YEAR_END) -> date:
        """Return the last day of this school year.

        Args:
            year_end: Last day as month and day.
        """
        return date(self.start_year + 1, year_end.month, year_end.day)

    def first_day(self, year_end: SchoolYearEnd = DEFAULT_YEAR_END) -> date:
        """Return the first day, the day after the previous school year ended.

        Args:
            year_end: Last day as month and day.
        """
        return SchoolYear(self.start_year - 1).last_day(year_end) + timedelta(days=1)

    def __str__(self) -> str:
        """Return the written form, e.g. ``2026/27``."""
        return f"{self.start_year}/{(self.start_year + 1) % 100:02d}"


@dataclass(frozen=True, slots=True)
class SchoolTerm:
    """A school half-year.

    Attributes:
        year: Calendar year in which the half-year begins (``2026`` for ``26-2``).
        half: ``1`` for February to summer, ``2`` for summer to winter.
    """

    year: int
    half: int

    def __post_init__(self) -> None:
        """Reject values the written form ``JJ-H`` cannot hold.

        Raises:
            ValueError: ``half`` is not 1 or 2, or the year is outside 2000-2099.
        """
        if self.half not in (1, 2) or not _CENTURY <= self.year < _CENTURY + 100:
            raise ValueError(f"Kein gültiges Halbjahr: {self.year}, {self.half}.")

    @classmethod
    def parse(cls, text: str) -> SchoolTerm:
        """Read exactly one half-year such as ``26-2``; surrounding blanks are allowed.

        Args:
            text: The written form.

        Raises:
            ValueError: The text is anything else.
        """
        match = _TERM.fullmatch(str(text or "").strip())
        if match is None:
            raise ValueError("Halbjahr muss im Format '26-1' oder '26-2' vorliegen.")
        return cls(_CENTURY + int(match.group(1)), int(match.group(2)))

    @classmethod
    def find_in(cls, text: str) -> SchoolTerm | None:
        """Return the first half-year written as a word in *text*, else ``None``.

        Args:
            text: E.g. a course folder name such as ``Mat gr6 26-2``.
        """
        match = _TERM_IN_TEXT.search(str(text or ""))
        return cls.parse(match.group(1)) if match else None

    @classmethod
    def containing(cls, day: date) -> SchoolTerm:
        """Return the half-year of a day by month: February to July, else August to January.

        An estimate for when no holiday calendar is available; January belongs to
        the half-year that began in the previous calendar year.

        Args:
            day: Any calendar day.
        """
        if day.month <= _WINTER_TERM_LAST_MONTH:
            return cls(day.year - 1, 2)
        return cls(day.year, 1 if day.month <= DEFAULT_YEAR_END.month else 2)

    @property
    def school_year(self) -> SchoolYear:
        """School year this half-year belongs to (``26-2`` and ``27-1``: 2026/27)."""
        return SchoolYear(self.year if self.half == 2 else self.year - 1)

    @property
    def school_half(self) -> int:
        """Position within the school year: ``1`` for ``26-2``, ``2`` for ``27-1``.

        The number in the written form counts within the calendar year, so the
        two are always opposite. Texts for people use this one.
        """
        return 1 if self.half == 2 else 2

    def shifted(self, steps: int) -> SchoolTerm:
        """Return the half-year *steps* later (negative: earlier); ``26-2`` plus one is ``27-1``.

        Args:
            steps: Number of half-years.

        Raises:
            ValueError: The result lies outside 2000-2099.
        """
        year, half = divmod(self.year * 2 + self.half - 1 + steps, 2)
        return SchoolTerm(year, half + 1)

    def __str__(self) -> str:
        """Return the written form, e.g. ``26-2``."""
        return f"{self.year % 100:02d}-{self.half}"
