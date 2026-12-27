"""Rules for the name and grade level of a learning group.

The name appears in course keys, folder names and as the name of an Obsidian
note, so every program must write it the same way.
"""

from __future__ import annotations

_FORBIDDEN = "\\/"
_LOWEST_GRADE, _HIGHEST_GRADE = 1, 13


def normalize_group_name(text: str) -> str:
    """Return the name as it is stored: trimmed, blanks become single hyphens.

    Args:
        text: Raw input, e.g. ``"lila 5"`` (gives ``"lila-5"``).

    Raises:
        ValueError: The name is empty or contains a slash or backslash.
    """
    clean = "-".join(str(text or "").split())
    if not clean:
        raise ValueError("Lerngruppe darf nicht leer sein.")
    if any(char in clean for char in _FORBIDDEN):
        raise ValueError("Lerngruppe darf keine / oder \\ enthalten.")
    return clean


def group_name_key(name: str) -> str:
    """Return the key under which two names count as the same group.

    Upper and lower case are not distinguished, because folder and note names on
    Windows are not either.

    Args:
        name: A normalized name.
    """
    return name.casefold()


def parse_grade_level(text: str) -> int:
    """Read a grade level from 1 to 13.

    Args:
        text: Raw input, e.g. ``"11"``.

    Raises:
        ValueError: The text is no whole number from 1 to 13.
    """
    value = str(text or "").strip()
    if not (value.isascii() and value.isdigit()) or not _LOWEST_GRADE <= int(value) <= _HIGHEST_GRADE:
        raise ValueError(f"Stufe muss eine Zahl zwischen {_LOWEST_GRADE} und {_HIGHEST_GRADE} sein.")
    return int(value)
