"""Name and grade level of a learning group."""

import pytest

from stammbuch.course_key import CourseKey
from stammbuch.learning_group import group_name_key, normalize_group_name, parse_grade_level
from stammbuch.school_term import SchoolTerm


def test_blanks_become_hyphens():
    """A stored name has no blanks and therefore always fits into a course key."""
    name = normalize_group_name("  lila   5 ")
    assert name == "lila-5"
    assert str(CourseKey("Mat", name, SchoolTerm(2026, 2))) == "Mat lila-5 26-2"


@pytest.mark.parametrize("text", ["", "   ", "7/8", "a\\b"])
def test_unusable_names_are_rejected(text):
    """Empty names and path separators are not allowed."""
    with pytest.raises(ValueError, match="Lerngruppe"):
        normalize_group_name(text)


def test_case_does_not_make_a_new_group():
    """``GR6`` and ``gr6`` would be the same folder on Windows."""
    assert group_name_key("GR6") == group_name_key("gr6")


def test_grade_levels():
    """Whole numbers from 1 to 13, nothing else."""
    assert [parse_grade_level(text) for text in ("1", " 13 ")] == [1, 13]
    for text in ("0", "14", "", "10.5", "-3", "²"):
        with pytest.raises(ValueError, match="Stufe"):
            parse_grade_level(text)
