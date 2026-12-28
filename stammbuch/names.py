"""Normalized words of person names, so that spelling variants compare equal."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable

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


NAME_MASK = "[Name]"
"""What :func:`mask_names` puts in place of a name."""
_WORD = re.compile(r"[^\W\d_]+")
_GENITIVE = "s"


def mask_names(text: str, names: Iterable[str]) -> tuple[str, tuple[str, ...]]:
    """Replace every word of *text* that is part of a known name.

    Spelling variants match as in :func:`name_words` (``Mueller`` and ``Müller``), also
    with a genitive s. Single letters are never treated as names. A word that is both a
    name and an ordinary word is replaced too, so show the hits to the user.

    Args:
        text: Free text such as a comment or a column title.
        names: Full names, first names or nicknames of the persons.

    Returns:
        The text with :data:`NAME_MASK` and the replaced words in order of appearance.
    """
    known = {word for name in names for word in name_words(name) if len(word) > 1}
    hits: list[str] = []

    def masked(match: re.Match[str]) -> str:
        """Return the mask for a known name, otherwise the word itself."""
        word = "".join(name_words(match.group()))
        if word in known or (word.endswith(_GENITIVE) and word[: -len(_GENITIVE)] in known):
            hits.append(match.group())
            return NAME_MASK
        return match.group()

    return _WORD.sub(masked, unicodedata.normalize("NFC", text)), tuple(hits)
