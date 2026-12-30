"""How ticked check boxes of a task turn into points: the scoring keys and the one formula.

Blattwerk writes the key into the exam (`scoring=` at a check box block) and warns when a
share does not fit the user's point step; the Korrektor reads the boxes from the scans and
scores them. Both need the same share, so it lives here (user decision 2026-12-30; before,
the formula was the Korrektor's alone). Spellings and labels stay Blattwerk's, reading the
boxes stays the Korrektor's.

Formula (user decision 2026-12-30): one share = the points of the (sub)task ÷ the number
of its correct boxes.

* `PER_BOX` ("je richtiges Kreuz"): every ticked correct box gives one share.
* `PER_BOX_PENALTY` ("je richtiges Kreuz, ein falsches zieht ab", the default): as
  `PER_BOX`, and every ticked wrong box takes one share off; never below 0.
* `ALL_OR_NOTHING` ("alles oder nichts"): the full points if exactly the correct boxes
  are ticked, else 0.

Results are rounded to 0,01 (half up), the precision of the Korrektor's score file. With
a share that fits the point step (`share_fits`) no rounding happens.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from stammbuch.point_step import fits_task

ALL_OR_NOTHING = "all_or_nothing"
PER_BOX = "per_box"
PER_BOX_PENALTY = "per_box_penalty"
SCORINGS = (ALL_OR_NOTHING, PER_BOX, PER_BOX_PENALTY)
DEFAULT_SCORING = PER_BOX_PENALTY
"""The scoring without a ``scoring=`` (user decision 2026-12-24)."""
_HUNDREDTH = Decimal("0.01")


def box_share(scoring: str, max_points: Decimal, correct_boxes: int) -> Decimal | None:
    """Return what one box is worth: the points ÷ the correct boxes.

    ``None`` for `ALL_OR_NOTHING` (it gives only full points or none) and without a correct
    box (nothing to score by). The share is exact, not rounded.

    Raises:
        ValueError: ``scoring`` is none of `SCORINGS`.
    """
    _check(scoring)
    if scoring == ALL_OR_NOTHING or correct_boxes <= 0:
        return None
    return max_points / correct_boxes


def share_fits(scoring: str, max_points: Decimal, correct_boxes: int, step: Decimal) -> bool:
    """Return whether every result the scoring can give fits the point step.

    That holds when the share fits (every result is a multiple of it, capped at the full
    points, which always fit) or when there is no share. Example: 2 P on 3 correct boxes
    gives 0,67 P per box - off a step of 0,5; 3 P on 3 boxes fits.
    """
    share = box_share(scoring, max_points, correct_boxes)
    return share is None or fits_task(share, step, max_points)


def checkbox_points(scoring: str, max_points: Decimal, correct_boxes: int, right: int, wrong: int) -> Decimal | None:
    """Return the points of one (sub)task (formula in the module docstring).

    Args:
        scoring: One of `SCORINGS`.
        max_points: The task's points.
        correct_boxes: How many of its boxes are correct.
        right: How many correct boxes are ticked.
        wrong: How many wrong boxes are ticked.

    Returns:
        The points, rounded to 0,01; ``None`` without a correct box (nothing to score by).

    Raises:
        ValueError: ``scoring`` is none of `SCORINGS`.

    Example:
        >>> checkbox_points(PER_BOX_PENALTY, Decimal(2), 4, right=3, wrong=1)
        Decimal('1.00')
    """
    _check(scoring)
    if correct_boxes <= 0:
        return None
    if scoring == ALL_OR_NOTHING:
        return max_points if right == correct_boxes and wrong == 0 else Decimal(0)
    taken = wrong if scoring == PER_BOX_PENALTY else 0
    raw = max_points * (right - taken) / correct_boxes
    return min(max(raw, Decimal(0)), max_points).quantize(_HUNDREDTH, rounding=ROUND_HALF_UP)


def _check(scoring: str) -> None:
    """Raise `ValueError` for an unknown scoring key."""
    if scoring not in SCORINGS:
        raise ValueError(f"Unbekannte Ankreuz-Wertung: {scoring!r}.")
