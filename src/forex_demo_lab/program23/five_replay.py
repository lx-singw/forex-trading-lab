"""S15. Rebuild a single Mayne or ICT account from its complete invented tape."""

from dataclasses import dataclass
from pathlib import Path
import sqlite3

from . import journal
from .balances import Account
from .control_replay import _Replay
from .events import Event, InputError
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .five_minute import Candidate, Receipt
from .funding import _snapshot
from .jea_a import Panel
from .journal import RecoveryError, require
from .sequence import MAX_EVENTS
from .silver import Study


REVISION = ("P23-S15/invented/v1", "P23-G0.1",
            "e08d23a160f8fce9fccc6fc7254e84ad759ead1c57404bc3f5976dd98140ba37")


@dataclass(frozen=True, slots=True)
class Snapshot:
    rows: tuple[Receipt | None, ...]
    state: Account
    sealed: bool
    tip: str
    failure: str


class _Path(_Replay):
    """Use S10's byte verifier, including all warmup and duplicate deliveries."""

    def __init__(self, panel, policy, profile, tape):
        self.plan = panel, policy, profile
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
        # Include pre-order decisions too. A published M or frozen retracement
        # can constrain future execution before anything changes on the book.
        changed = row and (row.events or row.execution.fills or row.update.carry
                           or row.execution.prior != row.execution.active)
        state = self.run.fingerprint() if changed or self.failure else None
        return ("delivery", event, row, state, self.failure)


def replay(panel: Panel | Study, tape: tuple[Event, ...], policy: str, profile: str, *,
           folder: Path, stop: int | None = None, expected_tip: str | None = None) -> Snapshot:
    """Stop after a delivery count. Reopen with the externally retained tip."""
    require(type(policy) is str and (
                type(panel) is Panel and policy == "TM-D"
                or type(panel) is Study and policy in ("ICT-B", "ICT-B50-ICT"))
            and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
            and type(profile) is str and profile in ("base", "adverse")
            and (stop is None or type(stop) is int and 0 <= stop <= len(tape))
            and (expected_tip is None or type(expected_tip) is str and len(expected_tip) == 64),
            "invalid-five-replay")
    try:
        path = _Path(_snapshot(panel), policy, profile, tuple(map(snapshot_event, tape)))
    except (ValueError, TypeError, AttributeError, ArithmeticError):
        raise RecoveryError("invalid-five-fixture") from None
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
        raise RecoveryError("five-store-failed") from None
