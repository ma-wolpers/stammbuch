"""Normalized words of person names, so that spelling variants compare equal."""

from __future__ import annotations

import re
import unicodedata

# Before accents are removed, so that "Müller" and "Mueller" become equal.
_TRANSLITERATION = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})
_SEPARATORS = re.compile(r"[\s\-_.,;]+")


def name_words(text: str) -> tuple[str, ...]:
    """Split a name into normalized words, first name first.

    Lower case, ä/ö/ü/ß written out, other accents removed; blanks, hyphens,
    underscores and punctuation separate words; pure numbers (export ids) are
    dropped. With exactly one comma, ``Nachname, Vorname`` is turned around.

    Args:
        text: Name of a person, a hand-in folder or a CSV row.

    Examples:
        ``"Anna-Lena Müller_123"`` gives ``("anna", "lena", "mueller")``;
        ``"Núñez, José"`` gives ``("jose", "nunez")``.
    """
    if text.count(",") == 1:
        last, first = text.split(",")
        text = f"{first} {last}"
    # Compose first: a decomposed "u" + diaeresis must be transliterated like "ü".
    lowered = unicodedata.normalize("NFC", text).casefold().translate(_TRANSLITERATION)
    plain = "".join(c for c in unicodedata.normalize("NFKD", lowered) if not unicodedata.combining(c))
    return tuple(word for word in _SEPARATORS.split(plain) if word and not word.isdigit())
