"""The smallest point step: the points of a task go only in these steps.

User decision 2026-12-30: a teacher gives no less than e.g. half a point, other teachers
may choose otherwise. So the step belongs to the user, not to an exam: every program
stores the raw value in its own settings under `POINT_STEP_KEY` and reads it with
`point_step_of`. The Korrektor rejects typed points off the step and does not read check
boxes whose share does not fit; Blattwerk warns while the exam is written.

The full points of a task always count as fitting (`fits_task`): an exam whose task is
worth 2,25 P stays fully scorable with a step of 0,5, only parts of it do not fit.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

POINT_STEP_KEY = "point_step"
"""Settings key of the raw value (a text like ``"0.5"``; missing or ``None`` = default)."""
POINT_STEPS = (Decimal("0.1"), Decimal("0.25"), Decimal("0.5"), Decimal("1"))
"""The steps offered, smallest first."""
DEFAULT_POINT_STEP = Decimal("0.5")
"""The step without a stored value (user decision 2026-12-30)."""
_EXACT = Decimal("0.0001")
"""Points are compared at this precision, so float input like 1.5000000001 still fits."""


def point_step_of(raw: object) -> Decimal:
    """Return the step a stored raw value names; ``None`` means `DEFAULT_POINT_STEP`.

    Accepts the step as text with comma or dot (``"0,5"``, ``"0.5"``), as number or as
    `Decimal`, but only one of `POINT_STEPS`.

    Raises:
        ValueError: anything else - never silently the default, the user chose a step.

    Example:
        >>> point_step_of("0,25"), point_step_of(None)
        (Decimal('0.25'), Decimal('0.5'))
    """
    if raw is None:
        return DEFAULT_POINT_STEP
    try:
        value = Decimal(str(raw).strip().replace(",", "."))
    except InvalidOperation:
        value = None
    for step in POINT_STEPS:
        if value == step:
            return step
    raise ValueError(f"Der kleinste Punkteschritt ist nicht lesbar: {raw!r}.")


def step_text(step: Decimal) -> str:
    """Return the step as the programs show it: ``"0,5"``, ``"0,25"``, ``"1"``."""
    return format(step.normalize(), "f").replace(".", ",")


def fits_step(points: Decimal | float, step: Decimal) -> bool:
    """Return whether ``points`` is a whole multiple of ``step`` (at a precision of 0,0001).

    Example:
        >>> fits_step(1.5, Decimal("0.5")), fits_step(Decimal("0.75"), Decimal("0.5"))
        (True, False)
    """
    exact = Decimal(str(points)).quantize(_EXACT)
    return exact % step == 0


def fits_task(points: Decimal | float, step: Decimal, max_points: Decimal | float) -> bool:
    """Return whether ``points`` may be given for a task worth ``max_points``: on the step, or the full points."""
    return fits_step(points, step) or Decimal(str(points)).quantize(_EXACT) == Decimal(str(max_points)).quantize(_EXACT)
