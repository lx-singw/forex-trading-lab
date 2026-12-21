"""S13. Rebuild B and D from the original quotes and proofs on each reopen."""

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import sqlite3

from . import journal
from .balances import Account
from .control_replay import _Replay
from .events import Event, InputError
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .jea_a import Panel
from .jea_b import Confirmed, Receipt as Confirmation
from .jea_d import Swing, Receipt as Weekly
from .journal import RecoveryError, require
from .sequence import MAX_EVENTS


REVISION = ("P23-S13/invented/v1", "P23-G0.1",
            "1fb4b4a9172e5121ffffcba75c216480cf7e7b2f794bf8bd86c439d598a764c0")


@dataclass(frozen=True, slots=True)
class Snapshot:
    rows: tuple[Confirmation | Weekly | None, ...]
    state: Account
    sealed: bool
    tip: str
    failure: str


def _transition(row):
    if row is None:
        return False
    context = (row.origins or row.visits) if isinstance(row, Confirmation) else row.reviews
    execution = row.execution
    return bool(row.events or (row.funded and context) or execution.fills
                or execution.prior != execution.active or row.update.carry)


class _Path(_Replay):
    """Use the S10 writer and prefix verifier. Never load a persisted object."""

    def __init__(self, panel, policy, profile, holidays, tape):
        self.plan = panel, policy, profile, holidays
        self.run = (Confirmed(panel, profile) if policy == "JEA-B"
                    else Swing(panel, profile, holidays=holidays))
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
        # Every event and result enters the chain. Include the full private
        # history on decisions, changes to exposure, financing and failure.
        state = self.run.fingerprint() if self.failure or _transition(row) else None
        return ("delivery", event, row, state, self.failure)


def replay(panel: Panel, tape: tuple[Event, ...], policy: str, profile: str, *,
           folder: Path, holidays: tuple[date, ...] = (), stop: int | None = None,
           expected_tip: str | None = None) -> Snapshot:
    """Stop after a delivery count. Require the caller's retained tip to resume."""
    require(type(panel) is Panel and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
            and type(policy) is str and policy in ("JEA-B", "JEA-D")
            and type(profile) is str and profile in ("base", "adverse")
            and type(holidays) is tuple and (policy == "JEA-D" or not holidays)
            and (stop is None or type(stop) is int and 0 <= stop <= len(tape))
            and (expected_tip is None or type(expected_tip) is str and len(expected_tip) == 64),
            "invalid-jea-replay")
    try:
        path = _Path(_snapshot(panel), policy, profile, holidays, tuple(map(snapshot_event, tape)))
    except (ValueError, TypeError, AttributeError, ArithmeticError):
        raise RecoveryError("invalid-jea-fixture") from None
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
        raise RecoveryError("jea-store-failed") from None
