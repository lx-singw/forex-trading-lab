"""Replay the six S11 paths through the S09 journal and S10 prefix verifier."""

from dataclasses import dataclass
from pathlib import Path
import sqlite3

from . import journal
from .balances import Account
from .control_replay import _Replay
from .controls import Controls, Observation
from .events import Event, InputError
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .jea_a import Direct, Panel, Receipt
from .journal import RecoveryError, require
from .native_hour import NativeStep
from .pilot import CELLS
from .sequence import MAX_EVENTS


REVISION = ("P23-S11/invented/v1", "P23-G0.1",
            "f6cee5e521447f4a27587d56ddcd7078a9a9e93e0a58c39427656ea0e5eda2f6")


@dataclass(frozen=True, slots=True)
class Checkpoint:
    rows: tuple[Receipt | Observation | None, ...]
    state: Account
    final: NativeStep | Account | None
    tip: str
    failure: str


class _Path(_Replay):
    """Reuse S10 record, commit and complete prefix verification verbatim.

    Bind every delivery and receipt. Also bind private state when exposure
    changes, at first contact, and on seal or failure. Never load objects.
    """

    def __init__(self, panel, policy, profile, tape):
        self.plan = (panel, policy, profile)
        self.run = (Direct(panel, profile) if policy == "JEA-A"
                    else Controls(panel.control(policy, profile)))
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
        execution = row.execution if row else None
        changed = execution and (execution.prior != execution.active or execution.fills
                                 or execution.before.held != execution.update.state.held)
        contact = isinstance(row, Receipt) and (row.origins or row.visits)
        state = self.run.fingerprint() if changed or contact or self.failure else None
        return ("delivery", event, row, state, self.failure)


def replay(panel: Panel, tape: tuple[Event, ...], policy: str, profile: str, *,
           folder: Path, stop: int | None = None, expected_tip: str | None = None) -> Checkpoint:
    """Create a fresh run or reopen at a caller-held receipt. Stop counts deliveries."""
    require(type(panel) is Panel and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
            and (policy, profile) in CELLS
            and (stop is None or type(stop) is int and 0 <= stop <= len(tape))
            and (expected_tip is None or type(expected_tip) is str and len(expected_tip) == 64),
            "invalid-pilot-replay")
    try:
        path = _Path(_snapshot(panel), policy, profile, tuple(map(snapshot_event, tape)))
    except (ValueError, TypeError, AttributeError, ArithmeticError):
        raise RecoveryError("invalid-pilot-fixture") from None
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
            return Checkpoint(tuple(path.rows), path.run.state, path.final,
                              path.receipts[-1], path.failure)
    except (OSError, sqlite3.Error):
        raise RecoveryError("pilot-store-failed") from None
