"""Postponements and past runs: JSON form, clean-up after a run, damaged files."""

from datetime import date

import pytest

from stammbuch.retention import Deferral
from stammbuch.retention_ledger import RetentionLedger, RetentionRun

DEFERRAL = Deferral(date(2027, 12, 1), "Nachprüfung")
RUN = RetentionRun(date(2027, 9, 12), "Kartograph", 2)


def test_roundtrip():
    """Nothing gets lost between two starts."""
    ledger = RetentionLedger({"a": DEFERRAL}, (RUN,))
    assert RetentionLedger.from_dict(ledger.to_dict()) == ledger
    assert RetentionLedger.from_dict({}) == RetentionLedger()


def test_a_run_forgets_the_reasons_of_deleted_items():
    """A reason may mention persons, so it goes with the item."""
    ledger = RetentionLedger().with_deferrals({"a": DEFERRAL, "b": DEFERRAL}).with_run(RUN, ["a"])
    assert set(ledger.deferrals) == {"b"} and ledger.runs == (RUN,)


@pytest.mark.parametrize("raw", [{"deferrals": {"a": {"until": "bald", "reason": "x"}}}, {"deferrals": []}, {"runs": [{}]}])
def test_damaged_content_is_reported(raw):
    """An unreadable postponement must not turn into „due“."""
    with pytest.raises(ValueError):
        RetentionLedger.from_dict(raw)


def test_runs_of_one_day_are_counted_together():
    """The record says how much went on a day, not in how many steps."""
    ledger = RetentionLedger().with_run(RUN, []).with_run(RUN, [])
    assert [run.count for run in ledger.runs] == [4]
    later = RetentionRun(date(2028, 9, 12), "Kartograph", 1)
    assert ledger.with_run(later, []).runs[1:] == (later,)
