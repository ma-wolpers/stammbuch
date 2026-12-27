"""The key of a course and its written form."""

import pytest

from stammbuch.course_key import CourseKey
from stammbuch.school_term import SchoolTerm


@pytest.mark.parametrize("text", ["Mat gr6 26-2", "DS lila-5 27-1", "Inf 11.1 26-2"])
def test_written_form_round_trips(text):
    """Reading and writing are inverse."""
    assert str(CourseKey.parse(text)) == text


def test_keys_compare_by_value():
    """The same course read twice is one dictionary key."""
    assert {CourseKey.parse("Mat gr6 26-2"): 1}[CourseKey("Mat", "gr6", SchoolTerm(2026, 2))] == 1


@pytest.mark.parametrize("text", ["", "Mat 26-2", "Mat gr6", "Mat gr 6 26-2", "Mat gr6 26-2-ALT"])
def test_other_texts_are_rejected(text):
    """A similar text is never guessed to be a course."""
    with pytest.raises(ValueError):
        CourseKey.parse(text)


@pytest.mark.parametrize(("subject", "group"), [("", "gr6"), ("Mat", ""), ("Mat", "gr 6"), ("Mat ", "gr6")])
def test_parts_without_blanks(subject, group):
    """Blanks inside a part would make the written form ambiguous."""
    with pytest.raises(ValueError):
        CourseKey(subject, group, SchoolTerm(2026, 2))
