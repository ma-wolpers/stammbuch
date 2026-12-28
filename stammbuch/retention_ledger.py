"""What a program remembers about deletion periods: postponements and past runs.

Pure data with a JSON form; reading and writing the file is up to the program. A past
run records only day, program and number: no names, no courses, no reasons.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from datetime import date

from stammbuch.retention import Deferral


@dataclass(frozen=True, slots=True)
class RetentionRun:
    """One completed deletion.

    Attributes:
        day: Day of the run.
        program: Program that deleted.
        count: Number of items deleted.
    """

    day: date
    program: str
    count: int


@dataclass(frozen=True, slots=True)
class RetentionLedger:
    """Postponements by item key and the list of past runs.

    Attributes:
        deferrals: Postponement per item; the key belongs to the program.
        runs: Past runs, oldest first.
    """

    deferrals: Mapping[str, Deferral] = field(default_factory=dict)
    runs: tuple[RetentionRun, ...] = ()

    def with_deferrals(self, added: Mapping[str, Deferral]) -> RetentionLedger:
        """Return a copy with *added*; an earlier postponement of the same item is replaced.

        Args:
            added: Postponement per item key.
        """
        return replace(self, deferrals={**self.deferrals, **added})

    def with_run(self, run: RetentionRun, keys: Iterable[str]) -> RetentionLedger:
        """Return a copy after a run: its items lose their postponement and so its reason.

        Runs of one program on one day are counted together.

        Args:
            run: The completed run.
            keys: Items it deleted.
        """
        gone = set(keys)
        kept = {key: deferral for key, deferral in self.deferrals.items() if key not in gone}
        runs = self.runs
        if runs and (runs[-1].day, runs[-1].program) == (run.day, run.program):
            runs, run = runs[:-1], replace(run, count=runs[-1].count + run.count)
        return RetentionLedger(kept, (*runs, run))

    def to_dict(self) -> dict[str, object]:
        """Return the JSON form."""
        return {
            "deferrals": {
                key: {"until": item.until.isoformat(), "reason": item.reason} for key, item in self.deferrals.items()
            },
            "runs": [{"day": run.day.isoformat(), "program": run.program, "count": run.count} for run in self.runs],
        }

    @classmethod
    def from_dict(cls, raw: Mapping[str, object]) -> RetentionLedger:
        """Read the JSON form.

        Args:
            raw: Parsed content of the program's file.

        Raises:
            ValueError: The content is damaged. A lost postponement would offer data for
                deletion that is still needed, so nothing is repaired here.
        """
        try:
            deferrals = {
                str(key): Deferral(date.fromisoformat(item["until"]), item["reason"])
                for key, item in raw.get("deferrals", {}).items()
            }
            runs = tuple(
                RetentionRun(date.fromisoformat(item["day"]), str(item["program"]), int(item["count"]))
                for item in raw.get("runs", [])
            )
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise ValueError("Die Liste der Löschfristen ist beschädigt.") from error
        return cls(deferrals, runs)
