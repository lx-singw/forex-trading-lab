"""S27. One bounded invented path, one funded interval, 42 private accounts."""

from dataclasses import dataclass, replace
from fractions import Fraction

from . import (
    breaker, challenger_review, comlucro, expansion, failure, five_minute, fourth,
    inter_equity, jea_a, jea_b, jea_d, judas, raid, raid_review, reconciliation, silver, turn, turtle,
)
from .balances import Account, CAPITAL, DAY_MS
from .challenger import Plan
from .challengers import POLICIES
from .events import Event, InputError, Quote, Watermark
from .evidence import digest
from .fingerprints import input_digest
from .funding import _snapshot
from .raid_peer import Peer
from .sequence import MAX_EVENTS, Sequencer


CANDIDATES = (
    "CL-A", "CL-B", "CL-C", "JEA-A", "JEA-B", "JEA-C", "JEA-D", "IE-A", "IE-B", "IE-C",
    "TM-A", "TM-B", "TM-C", "TM-D", "TM-E", "ICT-A", "ICT-B", "ICT-C", "ICT-D",
    "ICT-E", "ICT-F", "ICT-G", "ICT-H",
)
MATCHES = ("IE-S", "TM-B50", "TM-E0", "ICT-A0", "ICT-B50-ICT", "ICT-C+1h", "ICT-G-return")
REFERENCES = ("CASH", "C00", *POLICIES)
CORE = (*CANDIDATES, *MATCHES, *REFERENCES)
PROFILES = ("base", "adverse")


def _require(condition, code="invalid-core-input"):
    if not condition:
        raise InputError(code)


def _key(policy, profile):
    _require(type(policy) is str and policy in CORE and type(profile) is str and profile in PROFILES,
             "unknown-core-account")


def account(policy, profile, clock, peer=Peer()):
    """Construct an educator account. Independent of the test fixture registry."""
    _key(policy, profile)
    _require(type(peer) is Peer and (policy == "ICT-H" or peer == Peer()), "misdirected-peer")
    if policy in ("CL-A", "CL-B"):
        return comlucro.Candidate(clock, policy, profile)
    if policy in ("CL-C", "ICT-F"):
        return turn.Candidate(clock, policy, profile)
    if policy == "JEA-A":
        return jea_a.Direct(clock, profile)
    if policy == "JEA-B":
        return jea_b.Confirmed(clock, profile)
    if policy == "JEA-D":
        return jea_d.Swing(clock, profile)
    if policy in ("JEA-C", "ICT-E"):
        return expansion.Candidate(clock, policy, profile)
    if policy.startswith("IE-"):
        return inter_equity.Candidate(clock, policy, profile)
    if policy in ("TM-A", "TM-E", "TM-E0"):
        return fourth.Candidate(clock, policy, profile)
    if policy in ("TM-B", "TM-B50"):
        return breaker.Candidate(clock, policy, profile)
    if policy == "TM-C":
        return failure.Candidate(clock, profile)
    if policy in ("TM-D", "ICT-B", "ICT-B50-ICT"):
        return five_minute.Candidate(clock, policy, profile)
    if policy in ("ICT-A", "ICT-A0", "ICT-H"):
        return raid.Candidate(clock, policy, profile, peer=peer)
    if policy in ("ICT-C", "ICT-C+1h"):
        return silver.Silver(clock, policy, profile)
    if policy == "ICT-D":
        return judas.Candidate(clock, profile)
    if policy in ("ICT-G", "ICT-G-return"):
        return turtle.Candidate(clock, policy, profile)
    raise InputError("expected-educator")


def reference(policy, profile, clock, tape):
    _key(policy, profile)
    _require(policy in REFERENCES and type(clock) is jea_a.Panel)
    if policy in POLICIES:
        plan = Plan(policy=policy, profile=profile, sessions=clock.sessions,
                    known_ms=clock.known_ms, funded_ms=clock.funded_ms,
                    partition=clock.partition, max_gap_ms=clock.max_gap_ms)
        return challenger_review.compare(plan, tape)
    return reconciliation.compare(clock.control(policy, profile), tape)


@dataclass(frozen=True, slots=True)
class Path:
    """Synthetic only. Peer is the independent H cursor for the ICT window."""

    clock: jea_a.Panel
    tape: tuple[Event, ...]
    peer: Peer

    def __post_init__(self):
        _require(type(self.clock) is jea_a.Panel and len(self.clock.sessions) == 23
                 and self.clock.sessions[-2].start_ms < self.clock.funded_ms
                 and type(self.tape) is tuple
                 and 1 <= len(self.tape) <= MAX_EVENTS and type(self.peer) is Peer
                 and self.peer.tape and self.peer.reliable and not self.peer.ties)
        cursor = Sequencer()
        for event in self.tape:
            _require(type(event) in (Quote, Watermark)
                     and event.receipt_bounds[0] >= self.clock.sessions[0].start_ms
                     and cursor.push(event) is not None)
        _require(cursor.final_before_ms == self.clock.partition.end_ms, "missing-panel-proof")


@dataclass(frozen=True, slots=True)
class View:
    policy: str
    clock: jea_a.Panel | silver.Study
    tape: tuple[Event, ...]
    offset: int
    peer: Peer


def view(path, policy):
    """Take an unbroken suffix. Local event n always denotes master event n + offset."""
    _key(policy, "base")
    c = path.clock
    # Explicit smaller synthetic histories. Weekly consumers need whole venue weeks.
    if policy.startswith("ICT-"):
        days = 2
    elif policy in ("JEA-D", "TM-A"):
        days = 20
    elif policy in ("CL-A", "CL-B", "JEA-A", "JEA-B", "TM-E", "TM-E0"):
        days = 23
    else:
        days = 9
    schedule = c.sessions[-days:]
    _require(len(schedule) == days and schedule[0].start_ms < c.funded_ms, "short-panel")
    args = (schedule, c.known_ms, c.funded_ms, c.partition)
    study = policy.startswith("ICT-") or policy in ("TM-A", "TM-E", "TM-E0")
    clock = (silver.Study if study else jea_a.Panel)(*args, max_gap_ms=c.max_gap_ms)
    start = schedule[0].start_ms
    offset = next((i for i, e in enumerate(path.tape) if e.receipt_ms >= start), len(path.tape))
    # Never discard an earlier receipt after local initialization or import a late quote.
    local = []
    for i, e in enumerate(path.tape[offset:], 1):
        if type(e) is Quote:
            _require(e.source_bounds[0] >= start)
        local.append(replace(e, seq=i, order=i))
    return View(policy, clock, tuple(local), offset, path.peer if policy == "ICT-H" else Peer())


@dataclass(frozen=True, slots=True)
class Result:
    policy: str
    profile: str
    master: str
    source: str
    offset: int
    deliveries: int
    entries: tuple[int, ...]
    days: tuple[tuple[int, Fraction], ...]
    state: Account
    trace: str


def _run(v, profile, master):
    """Reconcile one complete lane before exposing its trace."""
    _require(type(v) is View)
    p, c = v.policy, v.clock
    _key(p, profile)
    if p in REFERENCES:
        report = reference(p, profile, c, v.tape)
        rows, state = report.rows, report.state
        extra = (report.pairs, report.final)
    elif p == "ICT-H":
        book = raid_review.run(c, v.tape, p, profile, peer=v.peer)
        _require(book.comparable, "unresolved-peer-proof")
        rows, state, extra = book.rows, book.state, book.outcomes
    else:
        engine = account(p, profile, c, v.peer)
        rows = tuple(engine.push(e) for e in v.tape)
        state = engine.finish()
        extra = ()
    _require(not state.occupied and not state.incidents and state.cash == state.equity
             and state.cash == CAPITAL + state.gross - state.fees - state.carry, "unsettled-core")
    day = c.funded_ms // DAY_MS
    entries, days = [], []
    for i, (e, row) in enumerate(zip(v.tape, rows, strict=True), 1):
        _require(row is not None and row.funded == (e.receipt_bounds[0] >= c.funded_ms),
                 "different-funding-window")
        u = row.update
        _require(u.step.event == e, "changed-delivery")
        if not row.funded:
            _require(not u.state.occupied and u.state.cash == u.state.equity == CAPITAL
                     and not (u.fees or u.gross or u.carry), "funded-warmup")
        if u.entered:
            entries.append(v.offset + i)
        days.extend((b.day - 1, b.reference) for b in u.boundaries if b.day > day)
    last = (c.partition.end_ms - 1) // DAY_MS
    if not days or days[-1][0] < last:
        days.append((last, state.equity))
    _require([d for d, _ in days] == list(range(day, last + 1)) and days[-1][1] == state.cash,
             "missing-panel-day")
    if p in REFERENCES:
        _require(tuple(days) == report.daily_equity)
    result = Result(p, profile, master, input_digest(v.tape), v.offset, len(v.tape),
                    tuple(entries), tuple(days), state, digest((p, profile, c, v.peer, rows, extra)))
    return result, rows


def integrate(path: Path, profile: str, *, reverse: bool = False) -> tuple[Result, ...]:
    """Fail the whole comparison on a single unresolved account. No partial export."""
    _require(type(path) is Path and type(reverse) is bool)
    _key("CASH", profile)
    path = _snapshot(path)
    master = digest(path)
    results = {}
    for p in reversed(CORE) if reverse else CORE:
        source = view(path, p)
        result, _ = _run(source, profile, master)
        _require((result.policy, result.profile, result.master, result.source, result.offset,
                  result.deliveries) == (p, profile, master, input_digest(source.tape),
                                         source.offset, len(source.tape)), "wrong-core-cell")
        results[p] = result
    _require(len(results) == 42 and len({r.trace for r in results.values()}) == 42
             and len({tuple(day for day, _ in r.days) for r in results.values()}) == 1,
             "incomplete-core-panel")
    return tuple(results[p] for p in CORE)
