"""Half-year and school year arithmetic."""

from datetime import date

import pytest

from stammbuch.school_term import SchoolTerm, SchoolYear, SchoolYearEnd


def test_both_half_years_belong_to_the_same_school_year():
    """``26-2`` (summer to winter) and ``27-1`` (February to summer) are both 2026/27."""
    assert str(SchoolTerm.parse("26-2").school_year) == "2026/27"
    assert str(SchoolTerm.parse("27-1").school_year) == "2026/27"


def test_school_half_counts_within_the_school_year():
    """The half-year from summer to winter is the first one of the school year."""
    assert [SchoolTerm.parse(text).school_half for text in ("26-2", "27-1")] == [1, 2]


def test_written_form_round_trips():
    """Reading and writing are inverse, also with a leading zero and at the century's end."""
    for text in ("26-1", "26-2", "05-2", "99-2"):
        assert str(SchoolTerm.parse(text)) == text
    assert str(SchoolTerm.parse("99-2").school_year) == "2099/00"


@pytest.mark.parametrize("text", ["", "26-3", "2026-1", "26-2 ALT", "26/2", None])
def test_other_texts_are_no_half_year(text):
    """``parse`` accepts nothing but the exact form."""
    with pytest.raises(ValueError):
        SchoolTerm.parse(text)


def test_find_in_text():
    """The half-year is found as a word of its own, not inside a date."""
    assert str(SchoolTerm.find_in("Mat gr6 26-2")) == "26-2"
    assert SchoolTerm.find_in("Mat gr6 2026-10-01") is None


@pytest.mark.parametrize(
    ("day", "term"),
    [
        (date(2027, 1, 31), "26-2"),
        (date(2027, 2, 1), "27-1"),
        (date(2027, 7, 31), "27-1"),
        (date(2027, 8, 1), "27-2"),
        (date(2027, 12, 31), "27-2"),
    ],
)
def test_half_year_of_a_day(day, term):
    """January still belongs to the half-year that began in the previous year."""
    assert str(SchoolTerm.containing(day)) == term


def test_school_year_borders():
    """The last day belongs to the ending year, the next day to the new one."""
    assert SchoolYear.containing(date(2027, 7, 31)) == SchoolYear(2026)
    assert SchoolYear.containing(date(2027, 8, 1)) == SchoolYear(2027)
    assert SchoolYear(2026).first_day() == date(2026, 8, 1)
    assert SchoolYear(2026).last_day(SchoolYearEnd(6, 30)) == date(2027, 6, 30)


def test_year_end_must_exist_in_every_year():
    """29 February cannot end a school year."""
    with pytest.raises(ValueError):
        SchoolYearEnd(2, 29)


@pytest.mark.parametrize(("steps", "term"), [(-2, "25-2"), (-1, "26-1"), (0, "26-2"), (1, "27-1"), (2, "27-2")])
def test_neighbouring_half_years(steps, term):
    """Counting crosses the turn of the year in both directions."""
    assert str(SchoolTerm.parse("26-2").shifted(steps)) == term
