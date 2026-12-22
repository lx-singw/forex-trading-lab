"""S18. Recover one synthetic F4 account with its frozen weekly or London range."""

from dataclasses import dataclass
from pathlib import Path
import sqlite3

from . import journal
from .balances import Account
from .control_replay import _Replay
from .events import Event, InputError
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .journal import RecoveryError, require
from .sequence import MAX_EVENTS
from .silver import Study
from .fourth import POLICIES, Candidate, Receipt


REVISION = ("P23-S18/invented/v1", "P23-G0.1",
            "d9d75de34679b30177e0a5c7fc68c2ced0c4012bdc5b551b0df62b25c05352fa")


@dataclass(frozen=True, slots=True)
class Snapshot:
    rows: tuple[Receipt | None, ...]
    state: Account
    sealed: bool
    tip: str
    failure: str


class _Path(_Replay):
    """Use the S10 writer and verifier to bind each delivery to the same tape."""

    def __init__(self, study, policy, profile, tape):
        self.plan = study, policy, profile
        self.tape = tape
        self.run = Candidate(*self.plan)
        self.rows = []
        self.receipts = []
        self.final = None
        self.failure = ""

    def _next(self):
        if not self.receipts:
            return ("start", REVISION, self.plan, len(self.tape), digest(self.tape),
                    self.run.fingerprint())
        require(not self.failure and self.final is None, "past-terminal")
        index = len(self.rows)
        event = self.tape[index] if index < len(self.tape) else None
        try:
            if event is None:
                self.final = self.run.finish()
                return ("seal", self.final, self.run.fingerprint())
            row = self.run.push(event)
        except (InputError, RecoveryError) as exc:
            self.failure = str(exc)
            return ("fault", event, self.failure, self.run.fingerprint())
        self.rows.append(row)
        if self.run.halted:
            self.failure = "unresolved-settlement"
        # A reclaim can leave E flat. Preserve it even when only E0 could act.
        changed = row and (row.execution.fills or row.update.carry
                           or row.execution.prior != row.execution.active
                           or any(not p.reason for p in row.events))
        state = self.run.fingerprint() if changed or self.failure else None
        return ("delivery", event, row, state, self.failure)


def replay(study: Study, tape: tuple[Event, ...], policy: str, profile: str, *,
           folder: Path, stop: int | None = None, expected_tip: str | None = None) -> Snapshot:
    """Stop after a delivery count. Supply the independent prior tip to reopen."""
    require(type(study) is Study and type(policy) is str and policy in POLICIES
            and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
            and type(profile) is str and profile in ("base", "adverse")
            and (stop is None or type(stop) is int and 0 <= stop <= len(tape))
            and (expected_tip is None or type(expected_tip) is str and len(expected_tip) == 64),
            "invalid-f4-replay")
    try:
        path = _Path(_snapshot(study), policy, profile, tuple(map(snapshot_event, tape)))
    except (ValueError, TypeError, AttributeError, ArithmeticError):
        raise RecoveryError("invalid-f4-fixture") from None
    try:
        with journal.store(folder, create=expected_tip is None) as writer:
            if expected_tip is None:
                path.record(writer)
            else:
                path.recover(writer, stop, expected_tip)
            end = len(tape) if stop is None else stop
            while len(path.rows) < end and not path.failure:
                path.record(writer)
            if stop is None and not path.failure and path.final is None:
                path.record(writer)
            return Snapshot(tuple(path.rows), path.run.state, path.final is not None,
                            path.receipts[-1], path.failure)
    except (OSError, sqlite3.Error):
        raise RecoveryError("f4-store-failed") from None
