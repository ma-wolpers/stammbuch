"""The smallest point step and the check box scoring formula (user decisions 2026-12-30)."""

from decimal import Decimal

import pytest

from stammbuch.checkbox_scoring import ALL_OR_NOTHING, PER_BOX, PER_BOX_PENALTY, box_share, checkbox_points, share_fits
from stammbuch.point_step import DEFAULT_POINT_STEP, POINT_STEPS, fits_step, fits_task, point_step_of, step_text

HALF = Decimal("0.5")


@pytest.mark.parametrize("raw", ["0,5", "0.5", 0.5, Decimal("0.50"), " 0,5 "])
def test_a_stored_step_is_read_in_every_spelling(raw):
    assert point_step_of(raw) == HALF


def test_no_stored_step_means_the_default():
    assert point_step_of(None) == DEFAULT_POINT_STEP == HALF


@pytest.mark.parametrize("raw", ["0,3", "halb", "", 0, "-0,5"])
def test_an_unusable_step_is_an_error_never_the_default(raw):
    with pytest.raises(ValueError):
        point_step_of(raw)


def test_the_steps_read_as_the_programs_show_them():
    assert [step_text(step) for step in POINT_STEPS] == ["0,1", "0,25", "0,5", "1"]
    assert [point_step_of(step_text(step)) for step in POINT_STEPS] == list(POINT_STEPS)


@pytest.mark.parametrize(("points", "fits"), [(0, True), (1.5, True), (2, True), (0.75, False), (0.67, False), (1.5000000001, True)])
def test_points_fit_a_step_of_one_half(points, fits):
    assert fits_step(points, HALF) is fits


def test_full_points_always_fit_the_task():
    assert fits_task(Decimal("2.25"), HALF, Decimal("2.25"))
    assert not fits_task(Decimal("1.25"), HALF, Decimal("2.25"))


def test_the_share_is_the_points_over_the_correct_boxes():
    assert box_share(PER_BOX, Decimal(3), 3) == 1
    assert box_share(PER_BOX_PENALTY, Decimal(2), 4) == HALF
    assert box_share(ALL_OR_NOTHING, Decimal(2), 4) is None
    assert box_share(PER_BOX, Decimal(2), 0) is None


@pytest.mark.parametrize(
    ("scoring", "max_points", "correct", "fits"),
    [
        (PER_BOX, 2, 3, False),  # 0,67 P per box
        (PER_BOX, 3, 3, True),
        (PER_BOX_PENALTY, 2, 4, True),
        (PER_BOX, 2, 1, True),  # one box: its share is the full points
        (ALL_OR_NOTHING, 2, 3, True),  # only full points or none
        (PER_BOX, Decimal("2.25"), 3, False),
    ],
)
def test_a_share_fits_the_step_or_not(scoring, max_points, correct, fits):
    assert share_fits(scoring, Decimal(max_points), correct, HALF) is fits


@pytest.mark.parametrize(
    ("scoring", "right", "wrong", "points"),
    [
        (PER_BOX, 2, 1, "1.00"),
        (PER_BOX_PENALTY, 2, 1, "0.50"),
        (PER_BOX_PENALTY, 1, 3, "0.00"),  # never below 0
        (PER_BOX_PENALTY, 4, 0, "2.00"),
        (ALL_OR_NOTHING, 4, 0, "2"),
        (ALL_OR_NOTHING, 4, 1, "0"),
        (ALL_OR_NOTHING, 3, 0, "0"),
    ],
)
def test_the_formula(scoring, right, wrong, points):
    assert checkbox_points(scoring, Decimal(2), 4, right, wrong) == Decimal(points)


def test_points_round_to_a_hundredth_and_need_a_correct_box():
    assert checkbox_points(PER_BOX, Decimal(2), 3, 1, 0) == Decimal("0.67")
    assert checkbox_points(PER_BOX, Decimal(2), 0, 0, 1) is None


def test_an_unknown_scoring_is_an_error():
    with pytest.raises(ValueError):
        checkbox_points("halb", Decimal(2), 3, 1, 0)
    with pytest.raises(ValueError):
        box_share("halb", Decimal(2), 3)
