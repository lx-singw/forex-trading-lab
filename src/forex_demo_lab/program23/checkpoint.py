"""P23-S09. Event-sourced recovery for one bounded invented S08 account cell."""

from contextlib import contextmanager
from dataclasses import KW_ONLY, dataclass
from datetime import date
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sqlite3

from . import journal
from .civil import Session
from .cutoffs import Partition
from .events import Clock, Event, InputError, Quote, Watermark
from .evidence import digest, encode
from .funding import _snapshot
from .intents import Result, Signal
from .journal import RecoveryError, require
from .sequence import MAX_EVENTS
from .simulation import Simulator
from .sizing import costs


# Format/rules revision, G0 and S08 release manifests. The release checker
# also verifies the complete dependency chain before running any fixture.
REVISION = (
    "P23-S09/invented/v1",
    "3a46a472d9681ff1a609df963869994fd949160777806d5d7a52ab9be92f9f97",
    "e3a3e646689287670ffed951713c39835b945e84acdeb1c22366a01e28c7df54",
)


@dataclass(frozen=True, slots=True)
class Plan:
    policy: str
    profile: str
    _: KW_ONLY
    sessions: tuple[Session, ...]
    frames: tuple[str, ...]
    known_ms: int
    partition: Partition
    holidays: tuple[date, ...] = ()
    max_gap_ms: int | None = None

    def build(self) -> Simulator:
        return Simulator(self.policy, self.profile, sessions=self.sessions, frames=self.frames,
                         known_ms=self.known_ms, partition=self.partition, holidays=self.holidays,
                         max_gap_ms=self.max_gap_ms)


@dataclass(frozen=True, slots=True)
class Delivery:
    event: Event
    _: KW_ONLY
    signals: tuple[Signal, ...] = ()
    price_veto: bool = False
    invalidated: bool = False
    free: int | Fraction | None = None
    covered: bool = True

    def __post_init__(self):
        require(type(self.event) in (Quote, Clock, Watermark) and type(self.signals) is tuple
                and all(type(s) is Signal for s in self.signals)
                and all(type(b) is bool for b in (self.price_veto, self.invalidated, self.covered))
                and (self.free is None or type(self.free) in (int, Fraction)), "invalid-delivery")

    def apply(self, sim: Simulator) -> Result | None:
        return sim.push(self.event, signals=self.signals, price_veto=self.price_veto,
                        invalidated=self.invalidated, free=self.free, covered=self.covered)


def _sync(db):
    # One synchronous SQLite commit covers the delivery and the new head.
    db.commit()


def _verify_transition(sim, row, before, prior, profile):
    if row is None:
        require((before, prior) == (sim.state, sim.active), "redelivery-effect")
        return
    after = sim.state
    update = row.update
    require((row.before, row.prior, update.state, row.active) == (before, prior, after, sim.active)
            and row.publication.step.event == update.step.event, "divergent-state")
    require(after.occupied == (row.active is not None)
            and not (after.waiting and after.commitment)
            and before.held + update.entered - sum(update.exited) == after.held
            and after.gross - before.gross == update.gross
            and after.fees - before.fees == update.fees
            and after.carry - before.carry == update.carry == sum(b.carry for b in update.boundaries)
            and before.cash + update.gross - update.fees - update.carry == after.cash,
            "unreconciled-book")
    # Reconcile both public execution channels with the independently posted
    # quantities. A cash-correct book cannot excuse a missing or repriced exit.
    trades = tuple(a for a in row.actions if a in ("entry", "first", "target", "stop", "clock"))
    opening = int(bool(update.entered))
    exits = row.fills[opening:]
    require(trades == tuple(f.kind for f in row.fills)
            and trades.count("entry") == opening
            and tuple(f.steps for f in exits) == update.exited
            and update.fees == costs(profile).commission * sum(f.steps for f in row.fills) / 200,
            "unreconciled-fills")
    position = before.commitment or after.commitment
    plan = position.plan if position else None
    require(plan is not None or not row.fills, "missing-commitment")
    require(update.gross == sum(Fraction(plan.sign * (f.price - plan.entry) * f.steps, 100)
                                for f in exits), "unreconciled-gross")
    if update.entered:
        require(row.fills[0].kind == "entry" and row.fills[0].steps == update.entered
                and update.protected == plan.stop and row.fills[0].price == plan.entry
                and row.actions.count("protect") == 1
                and row.actions.index("protect") == row.actions.index("entry") + 1,
                "missing-entry-protection")
    else:
        require("protect" not in row.actions and update.protected is None, "unexpected-protection")
    if after.held:
        require(row.active.terms and after.stop == row.active.terms.plan.stop
                and (not update.entered or after.stop == update.protected),
                "missing-residual-protection")


class Checkpoint:
    """Use create/resume as context managers. All observed values are detached.

    The caller retains a trusted plan and immutable fixture tape. Recovery
    reconstructs the simulator strictly from its committed prefix. A digest of
    the full source is a storage binding only, never a simulator observation.
    """

    @classmethod
    def create(cls, folder: Path, plan: Plan, tape: tuple[Delivery, ...]):
        return cls._open(folder, plan, tape, create=True)

    @classmethod
    def resume(cls, folder: Path, plan: Plan, tape: tuple[Delivery, ...], *,
               expected_tip: str | None = None):
        return cls._open(folder, plan, tape, create=False, expected_tip=expected_tip)

    @classmethod
    @contextmanager
    def _open(cls, folder, plan, tape, *, create, expected_tip=None):
        try:
            require(type(plan) is Plan and type(tape) is tuple and 1 <= len(tape) <= MAX_EVENTS
                    and all(type(d) is Delivery for d in tape), "invalid-fixture")
            plan.build()  # validate the supplied structure before recursive copying
            handle = cls(_snapshot(plan), _snapshot(tape))
        except (ValueError, AttributeError, TypeError, ArithmeticError):
            raise RecoveryError("invalid-fixture") from None
        with journal.store(folder, create=create) as writer:
            handle._writer = writer
            try:
                if create:
                    handle._commit(handle._header)
                else:
                    handle._recover(expected_tip)
            except (OSError, sqlite3.Error, InputError):
                raise RecoveryError("unreadable-checkpoint") from None
            try:
                yield handle
            finally:
                handle._writer = None

    def __init__(self, plan, tape):
        self._sim = plan.build()
        self._profile = plan.profile
        self._tape = tape
        self._rows = []
        self._state, self._active = self._sim.state, self._sim.active
        self._writer = None
        self._receipts = []
        self._failure = None
        self._sealed = False
        self._tip = ""
        self._ordinal = 0
        self._state_id = digest(self._sim)
        self._header = ("start", REVISION, plan, len(tape), digest(tape), self._state_id)

    @property
    def cursor(self):
        return len(self._rows)

    @property
    def state(self):
        return _snapshot(self._state)

    @property
    def active(self):
        return _snapshot(self._active)

    @property
    def results(self):
        return _snapshot(tuple(self._rows))

    @property
    def digest(self):
        return self._tip

    @property
    def halted(self):
        return self._failure is not None or self._sim.halted

    @property
    def failure(self):
        return self._failure

    @property
    def sealed(self):
        return self._sealed

    def _next(self):
        """Produce one prospective transaction. A rejected delivery is terminal."""
        require(not self.halted and not self.sealed, "past-terminal")
        require(digest(self._sim) == self._state_id, "changed-state")
        item = self._tape[self.cursor] if self.cursor < len(self._tape) else None
        try:
            if item is None:
                self._sim.require_complete()
                return ("seal", self._state_id, digest(self._sim))
            row = item.apply(self._sim)
            _verify_transition(self._sim, row, self._state, self._active, self._profile)
            return ("delivery", self._state_id, item, row, digest(self._sim))
        except InputError as exc:
            # Keep the last verified account even if a component halted
            # halfway through this delivery. No subsequent event is admitted.
            return ("fault", self._state_id, item, exc.code)
        except RecoveryError as exc:
            return ("fault", self._state_id, item, str(exc))

    def _publish(self, record, tip):
        kind = record[0]
        if kind == "delivery":
            self._rows.append(record[3])
            self._state_id = record[-1]
            self._state, self._active = self._sim.state, self._sim.active
        elif kind == "fault":
            self._failure = record[-1]
        elif kind == "seal":
            self._sealed = True
            self._state_id = record[-1]
        self._tip = tip
        self._receipts.append(tip)
        self._ordinal += 1

    def _commit(self, record):
        data = encode((self._ordinal, self._tip, record))
        tip = sha256(data).hexdigest()
        verify = self._receipts if record[0] == "seal" else None
        journal.append(self._writer, self._ordinal, self._tip, data, tip, verify=verify)
        _sync(self._writer.db)
        self._publish(record, tip)

    def _recover(self, expected_tip):
        self._writer.begin(verify=True)
        db = self._writer.db
        last, tip = journal.head(db)
        require(last <= len(self._tape) + 1 and (expected_tip is None or tip == expected_tip),
                "unexpected-head")
        for stored in journal.read(db, last):
            record = self._header if not self._ordinal else self._next()
            require(stored == encode((self._ordinal, self._tip, record)), "replay-mismatch")
            self._publish(record, sha256(stored).hexdigest())
        require(self._tip == tip, "changed-head")
        db.rollback()  # Release the read snapshot and reserved writer lock.

    def _step(self):
        require(self._writer is not None and not self.halted and not self.sealed, "inactive-checkpoint")
        try:
            self._commit(self._next())
        except (OSError, sqlite3.Error, RecoveryError, InputError):
            # A commit may have succeeded even if acknowledgement failed.
            # Discard this handle. Only a fresh verified resume can decide.
            self._failure = "commit-failed"
            raise RecoveryError(self._failure) from None
        if self._failure:
            raise RecoveryError(self._failure)

    def advance(self, count: int):
        require(type(count) is int and count > 0, "invalid-chunk")
        for _ in range(min(count, len(self._tape) - self.cursor)):
            self._step()

    def seal(self):
        require(self.cursor == len(self._tape), "undelivered-input")
        if not self.sealed:
            self._step()
