"""Durable S10 paired control runs over trusted, invented S05 deliveries."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sqlite3

from . import journal
from .controls import ControlPlan, Controls, Observation
from .events import Event, InputError
from .evidence import digest, encode
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .journal import RecoveryError, require
from .native_hour import NativeStep
from .sequence import MAX_EVENTS


REVISION = (
    "P23-S10/invented/v1",
    "343f1a0ba6d7b2fafca901af1c6067751e9ae99a",  # frozen references
    "81a2d60aae44471a1a3d24d4ef0209da7be058df895a6abecdcd65ab873cb4f4",  # S09
)


@dataclass(frozen=True, slots=True)
class ControlReplay:
    rows: tuple[Observation | None, ...]
    final: NativeStep | None
    digest: str
    failure: str

    @property
    def cursor(self) -> int:
        return len(self.rows)

    @property
    def sealed(self) -> bool:
        return self.final is not None


class _Replay:
    """Rebuild the state and produce identical bytes on read and on write."""

    def __init__(self, plan, tape):
        self.plan = plan
        self.tape = tape
        self.run = Controls(plan)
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
        # Bind all warmup observations individually. From funding onward
        # include both complete internal histories and both account states.
        state = self.run.fingerprint() if event.receipt_bounds[1] >= self.plan.funded_ms else None
        return ("delivery", event, row, state, self.failure)

    def record(self, writer, stored=None):
        ordinal = len(self.receipts)
        prior = self.receipts[-1] if ordinal else ""
        evidence = encode((ordinal, prior, self._next()))
        tip = sha256(evidence).hexdigest()
        if stored is None:
            verify = self.receipts if self.final is not None else None
            journal.append(writer, ordinal, prior, evidence, tip, verify=verify)
            writer.db.commit()
        else:
            require(evidence == stored, "control-replay-mismatch")
        self.receipts.append(tip)

    def recover(self, writer, stop, expected_tip):
        writer.begin(verify=True)
        last, tip = journal.head(writer.db)
        require(last <= len(self.tape) + 1 and (stop is None or last <= stop)
                and (expected_tip is None or expected_tip == tip), "unexpected-head")
        for stored in journal.read(writer.db, last):
            self.record(writer, stored)
        require(self.receipts[-1] == tip, "changed-head")
        writer.db.rollback()


def replay(plan: ControlPlan, tape: tuple[Event, ...], *, folder: Path, resume: bool = False,
           stop: int | None = None, expected_tip: str | None = None) -> ControlReplay:
    """Stop at a delivery count or omit stop to require finality and settlement.

    A rejected event or failed seal returns a durable failure and the accepted
    prefix only. Incompatible or damaged storage never returns a result.
    """
    require(type(plan) is ControlPlan and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
            and type(resume) is bool and (expected_tip is None or resume and type(expected_tip) is str)
            and (stop is None or type(stop) is int and 0 <= stop <= len(tape)), "invalid-replay")
    try:
        path = _Replay(_snapshot(plan), tuple(map(snapshot_event, tape)))
    except (ValueError, TypeError, AttributeError, ArithmeticError):
        raise RecoveryError("invalid-control-fixture") from None
    try:
        with journal.store(folder, create=not resume) as writer:
            if resume:
                path.recover(writer, stop, expected_tip)
            else:
                path.record(writer)
            end = len(tape) if stop is None else stop
            while len(path.rows) < end and not path.failure:
                path.record(writer)
            if stop is None and not path.failure and path.final is None:
                path.record(writer)
            return ControlReplay(tuple(path.rows), path.final, path.receipts[-1], path.failure)
    except (OSError, sqlite3.Error):
        raise RecoveryError("control-store-failed") from None
