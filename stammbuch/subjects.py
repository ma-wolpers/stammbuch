"""Course subjects and their official short forms (single source for all programs)."""

from __future__ import annotations

COURSE_SUBJECT_TO_SHORT: dict[str, str] = {
    "Informatik": "Inf",
    "Mathematik": "Mat",
    "Darstellendes Spiel": "DS",
}


def normalize_course_subject(value: str) -> str:
    """Return the trimmed subject if it is one of the standard subjects.

    Args:
        value: Subject name, e.g. ``"Mathematik"``.

    Raises:
        ValueError: The name is not exactly one of the standard subjects.
    """
    normalized = str(value or "").strip()
    if normalized in COURSE_SUBJECT_TO_SHORT:
        return normalized
    allowed = ", ".join(COURSE_SUBJECT_TO_SHORT)
    raise ValueError(f"Kursfach muss exakt einem Standardwert entsprechen ({allowed}).")


def short_subject_for_course_subject(course_subject: str) -> str:
    """Return the short form of a standard subject.

    Args:
        course_subject: Subject name, e.g. ``"Mathematik"`` (gives ``"Mat"``).

    Raises:
        ValueError: The name is not exactly one of the standard subjects.
    """
    return COURSE_SUBJECT_TO_SHORT[normalize_course_subject(course_subject)]


def subject_name_for_short(short: str) -> str:
    """Return the full name of a short subject or, if it is unknown, the short form itself.

    Args:
        short: Short form from a course key, e.g. ``"Mat"`` (gives ``"Mathematik"``).
    """
    return next((name for name, known in COURSE_SUBJECT_TO_SHORT.items() if known == short), short)


def subject_short_or_name(subject: str) -> str:
    """Return the short form or, for an unknown subject, the trimmed name itself.

    Never raises: meant for display labels whose subject comes from user data
    (e.g. a folder name) and need not follow the standard yet.

    Args:
        subject: Subject name, e.g. ``"Mathematik"``.
    """
    normalized = str(subject or "").strip()
    return COURSE_SUBJECT_TO_SHORT.get(normalized, normalized)
