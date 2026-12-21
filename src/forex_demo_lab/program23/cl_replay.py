"""P23-S14. Reconstruct the selected ComLucro book from raw synthetic events."""

from dataclasses import dataclass
from pathlib import Path
import sqlite3

from . import journal
from .balances import Account
from .comlucro import Candidate, Receipt
from .control_replay import _Replay
from .events import Event, InputError
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .jea_a import Panel
from .journal import RecoveryError, require
from .sequence import MAX_EVENTS


REVISION = ("P23-S14/invented/v1", "P23-G0.1",
            "eb1c4f86e92a97aa1174e04d0b5273f11ba8dc4f0bf44b80e03b8a1802a69cf8")


@dataclass(frozen=True, slots=True)
class Snapshot:
    rows: tuple[Receipt | None, ...]
    state: Account
    sealed: bool
    tip: str
    failure: str


class _Path(_Replay):
    """Use S10 byte verification on every reopen. Persist evidence only."""

    def __init__(self, panel, policy, profile, tape):
        self.plan = panel, policy, profile
        self.run = Candidate(*self.plan)
        self.tape = tape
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
        # Partial profit leaves the same ticket active. Fingerprint every
        # fill explicitly, including both legs settling on a single quote.
        changed = row and (row.events or row.execution.fills or row.update.carry
                           or row.execution.prior != row.execution.active)
        state = self.run.fingerprint() if changed or self.failure else None
        return ("delivery", event, row, state, self.failure)


def replay(panel: Panel, tape: tuple[Event, ...], policy: str, profile: str, *,
           folder: Path, stop: int | None = None, expected_tip: str | None = None) -> Snapshot:
    """Stop after a delivery count. Reopen with the externally retained tip."""
    require(type(panel) is Panel and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
            and type(policy) is str and policy in ("CL-A", "CL-B")
            and type(profile) is str and profile in ("base", "adverse")
            and (stop is None or type(stop) is int and 0 <= stop <= len(tape))
            and (expected_tip is None or type(expected_tip) is str and len(expected_tip) == 64),
            "invalid-cl-replay")
    try:
        path = _Path(_snapshot(panel), policy, profile, tuple(map(snapshot_event, tape)))
    except (ValueError, TypeError, AttributeError, ArithmeticError):
        raise RecoveryError("invalid-cl-fixture") from None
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
        raise RecoveryError("cl-store-failed") from None
