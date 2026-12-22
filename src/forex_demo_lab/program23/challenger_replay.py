"""S25 uses the verified S10 journal format with a distinct plan and revision."""

from pathlib import Path
import sqlite3

from . import journal
from .challenger import Challenger, Plan
from .control_replay import ControlReplay, _Replay as PairedReplay
from .events import Event
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .journal import RecoveryError, require
from .sequence import MAX_EVENTS


REVISION = (
    "P23-S25/invented/v1",
    "343f1a0ba6d7b2fafca901af1c6067751e9ae99a",
    "e3885e7e6eb16426f67894594e810f9e1b98594af809168a3cb24a7f5b5800c0",  # S24
)


class _Replay(PairedReplay):
    def __init__(self, plan, tape):
        self.plan = plan
        self.tape = tape
        self.run = Challenger(plan)
        self.rows = []
        self.receipts = []
        self.final = None
        self.failure = ""

    def _next(self):
        if not self.receipts:
            return ("start", REVISION, self.plan, len(self.tape), digest(self.tape),
                    self.run.fingerprint())
        return super()._next()


def replay(plan: Plan, tape: tuple[Event, ...], *, folder: Path, resume: bool = False,
           stop: int | None = None, expected_tip: str | None = None) -> ControlReplay:
    """Stop at a delivery count or omit stop to require finality and settlement.

    A rejected event or failed seal returns a durable failure and the accepted
    prefix only. Incompatible or damaged storage never returns a result.
    """
    require(type(plan) is Plan and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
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
