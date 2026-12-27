"""The key of a course: short subject, learning group and half-year.

Its written form ``Mat gr6 26-2`` is the name of the course folder in Kursplaner
and the reference other programs store.
"""

from __future__ import annotations

from dataclasses import dataclass

from stammbuch.school_term import SchoolTerm


@dataclass(frozen=True, slots=True)
class CourseKey:
    """Identifies one course.

    The short subject is not checked against the standard list: a key read from
    existing data must stay readable even if the list changes.

    Attributes:
        subject_short: Short subject without blanks, e.g. ``Mat``.
        group_name: Name of the learning group without blanks, e.g. ``gr6``.
        term: The half-year.
    """

    subject_short: str
    group_name: str
    term: SchoolTerm

    def __post_init__(self) -> None:
        """Reject parts that would make the written form ambiguous.

        Raises:
            ValueError: Subject or group is empty or contains blanks.
        """
        for label, part in (("Fachkürzel", self.subject_short), ("Lerngruppe", self.group_name)):
            if not part or part.split() != [part]:
                raise ValueError(f"{label} darf nicht leer sein und keine Leerzeichen enthalten: {part!r}")

    @classmethod
    def parse(cls, text: str) -> CourseKey:
        """Read the written form ``<Fachkürzel> <Lerngruppe> <Halbjahr>``.

        Args:
            text: E.g. ``Mat gr6 26-2``.

        Raises:
            ValueError: The text does not consist of these three parts.
        """
        parts = str(text or "").split()
        if len(parts) != 3:
            raise ValueError(f"Kein Kursschlüssel der Form 'Mat gr6 26-2': {text!r}")
        return cls(parts[0], parts[1], SchoolTerm.parse(parts[2]))

    def __str__(self) -> str:
        """Return the written form, e.g. ``Mat gr6 26-2``."""
        return f"{self.subject_short} {self.group_name} {self.term}"
