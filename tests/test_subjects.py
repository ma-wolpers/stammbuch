"""Course subjects and short forms."""

import pytest

from stammbuch.subjects import (
    normalize_course_subject,
    short_subject_for_course_subject,
    subject_name_for_short,
    subject_short_or_name,
)


def test_standard_subjects_have_short_forms():
    """The three standard subjects map to their official short forms."""
    assert [short_subject_for_course_subject(s) for s in ("Informatik", " Mathematik ", "Darstellendes Spiel")] == [
        "Inf",
        "Mat",
        "DS",
    ]


@pytest.mark.parametrize("value", ["", "Mathe", "mathematik", None])
def test_other_subjects_are_rejected(value):
    """Nothing but the exact standard name is accepted."""
    with pytest.raises(ValueError, match="Kursfach muss exakt"):
        normalize_course_subject(value)


def test_display_label_never_raises():
    """Unknown subjects keep their name, known ones become short."""
    assert subject_short_or_name(" Physik ") == "Physik"
    assert subject_short_or_name("Mathematik") == "Mat"


def test_a_short_form_gives_back_its_subject():
    """The full name comes back from a course key; an unknown short form stays as it is."""
    assert [subject_name_for_short(short) for short in ("Mat", "DS", "Phy")] == ["Mathematik", "Darstellendes Spiel", "Phy"]
