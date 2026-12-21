"""Recompute every Silver Bullet decision when reopening a synthetic journal."""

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
from .silver import POLICIES, Receipt, Silver, Study


REVISION = ("P23-S12/invented/v1", "P23-G0.1",
            "46d75e2c09a2151e5dc7e9f890c7d1124c75fc14ad5ef7a275cb526292ad6428")


@dataclass(frozen=True, slots=True)
class Snapshot:
    rows: tuple[Receipt | None, ...]
    state: Account
    sealed: bool
    tip: str
    failure: str


class _Path(_Replay):
    """S10's record writer and byte verifier, with ICT-specific evidence."""

    def __init__(self, study, policy, profile, tape):
        self.plan = study, policy, profile
        self.tape = tape
        self.run = Silver(study, policy, profile)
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
        transition = row and (row.plans or row.touches or row.attempts or row.execution.fills
                              or row.execution.prior != row.execution.active)
        state = self.run.fingerprint() if transition or self.failure else None
        return ("delivery", event, row, state, self.failure)


def replay(study: Study, tape: tuple[Event, ...], policy: str, profile: str, *,
           folder: Path, stop: int | None = None, expected_tip: str | None = None) -> Snapshot:
    """Stop at an input count. Reopen only against the caller's independent receipt."""
    require(type(study) is Study and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
            and policy in POLICIES and profile in ("base", "adverse")
            and (stop is None or type(stop) is int and 0 <= stop <= len(tape))
            and (expected_tip is None or type(expected_tip) is str and len(expected_tip) == 64),
            "invalid-silver-replay")
    try:
        path = _Path(_snapshot(study), policy, profile, tuple(map(snapshot_event, tape)))
    except (ValueError, TypeError, AttributeError, ArithmeticError):
        raise RecoveryError("invalid-silver-fixture") from None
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
        raise RecoveryError("silver-store-failed") from None
