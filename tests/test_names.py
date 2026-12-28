"""Name comparison: union of the former rules of Kartograph and Korrektor (invented names)."""

import unicodedata

import pytest

from stammbuch.names import mask_names, name_words


@pytest.mark.parametrize(
    ("text", "words"),
    [
        ("Anna-Lena Müller_123", ("anna", "lena", "mueller")),
        ("Anna Lena Mueller", ("anna", "lena", "mueller")),
        ("José Núñez", ("jose", "nunez")),
        ("Jörg Groß", ("joerg", "gross")),
        ("Núñez, José", ("jose", "nunez")),
        ("Müller; Anna", ("mueller", "anna")),
        ("a, b, c", ("a", "b", "c")),
        ("", ()),
        ("123", ()),
    ],
)
def test_normalized_words(text, words):
    """Spelling variants give the same words."""
    assert name_words(text) == words


def test_decomposed_umlauts_equal_composed_ones():
    """Names from macOS archives carry decomposed umlauts."""
    assert name_words(unicodedata.normalize("NFD", "Jörg Müller")) == name_words("Jörg Müller")


@pytest.mark.parametrize(
    ("text", "expected", "hits"),
    [
        ("Annas Rechnung, wie bei MUELLER", "[Name] Rechnung, wie bei [Name]", ("Annas", "MUELLER")),
        ("Anna-Lena fehlt", "[Name]-[Name] fehlt", ("Anna", "Lena")),
        ("Mu\u0308ller", "[Name]", ("Müller",)),
        ("Ananas und Müllerin", "Ananas und Müllerin", ()),
        ("Teil B: 3 Punkte", "Teil B: 3 Punkte", ()),
    ],
)
def test_mask_names(text, expected, hits):
    """Whole words only, any spelling; the hits are reported for a check by eye."""
    assert mask_names(text, ["Anna-Lena Müller", "B Zander"]) == (expected, hits)
