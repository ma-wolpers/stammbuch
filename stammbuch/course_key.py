"""The key of a course: short subject, learning group and half-year.

Its written form ``Mat gr6 26-2`` is the name of the course folder in Kursplaner
and the reference other programs store.
"""

from __future__ import annotations

from dataclasses import dataclass

from stammbuch.learning_group import group_name_key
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

    def same_course(self, other: CourseKey) -> bool:
        """Tell whether *other* names the same course, the group compared by ``group_name_key``.

        ``==`` compares the group name as text; ``Mat GR6 26-2`` and ``Mat gr6 26-2``
        are still one course, because the group is (folder and note names on Windows
        do not distinguish case either). Subject and half-year must match exactly.

        Args:
            other: The key to compare with, e.g. one a program received when jumping.

        >>> CourseKey.parse("Mat GR6 26-2").same_course(CourseKey.parse("Mat gr6 26-2"))
        True
        >>> CourseKey.parse("Mat gr6 26-2").same_course(CourseKey.parse("Mat gr6 26-1"))
        False
        """
        return (self.subject_short, self.term) == (other.subject_short, other.term) and group_name_key(
            self.group_name
        ) == group_name_key(other.group_name)

    def __str__(self) -> str:
        """Return the written form, e.g. ``Mat gr6 26-2``."""
        return f"{self.subject_short} {self.group_name} {self.term}"
