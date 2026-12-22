"""S23. Audit market geometry, separate accounts and the three far-edge roles."""

from dataclasses import dataclass, replace
from datetime import date
from fractions import Fraction

from . import fourth_review, ict_box, judas_review, pilot
from .balances import Account, ZERO
from .events import Event, InputError, Quote
from .expansion import Candidate, Path, Receipt
from .fingerprints import input_digest
from .funding import _snapshot
from .intents import Fill, Signal
from .jea_a import Panel
from .prices import Terms
from .sequence import MAX_EVENTS
from .silver import Study
from .sizing import Size, costs


@dataclass(frozen=True, slots=True)
class Geometry:
    """Prices at the sole eligible quote, including an unfilled room rejection."""

    entry: int
    stop: int
    target: int

    @property
    def distance(self):
        return abs(self.entry - self.stop)

    @property
    def reward(self):
        sign = 1 if self.entry > self.stop else -1
        return (self.target - self.entry) * sign

    @property
    def surplus(self):
        return self.reward - 2 * self.distance


@dataclass(frozen=True, slots=True)
class Outcome:
    path: Path
    reason: str = ""
    signal: Signal | None = None
    ready_ms: int | None = None
    decision: Event | None = None
    geometry: Geometry | None = None
    entry: Quote | None = None
    exit: Quote | None = None
    terms: Terms | None = None
    size: Size | None = None
    fills: tuple[Fill, ...] = ()
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO

    @property
    def net(self):
        return self.gross - self.fees - self.carry


@dataclass(frozen=True, slots=True)
class Book:
    panel: Panel | Study
    policy: str
    profile: str
    opening_lag_ms: int | None
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[pilot.Day, ...]
    outcomes: tuple[Outcome, ...]


def _geometry(o, profile):
    if not o.entry and o.reason != "room":
        return o
    q, s = o.decision, o.signal
    if (type(q) is not Quote or not q.ready_after(o.ready_ms)
            or q.receipt_bounds[1] >= s.expires_ms):
        raise InputError("mistimed-expansion-price")
    offset = 0 if s.sign == 1 else q.ask - q.bid
    pay = q.ask if s.sign == 1 else q.bid
    g = Geometry(pay + s.sign * costs(profile).slip,
                 s.anchor - s.sign + offset, s.target + offset)
    if o.entry:
        p = o.terms.plan
        if g.surplus < 0 or g != Geometry(p.entry, p.stop, o.terms.target):
            raise InputError("wrong-expansion-price")
    elif g.surplus >= 0:
        raise InputError("wrong-expansion-room")
    return replace(o, geometry=g)


def _outcomes(panel, profile, rows, final):
    plans = {}
    for row in rows:
        if not row:
            continue
        r, offers = row.execution, []
        for path in row.events:
            n = path.number
            if n in plans and plans[n].path.terminal:
                raise InputError("repeated-expansion")
            signal = path.proposal()
            reason = path.reason
            if signal:
                proof = path.m if isinstance(path, ict_box.Path) else path.c
                if (not path.terminal or proof.order != row.update.step.order
                        or signal.origin != n or signal.watch_ms != proof.end_ms):
                    raise InputError("wrong-expansion-proof")
                offers.append(signal)
                if r.selected != n:
                    reason = "occupied" if r.before.occupied else "priority"
            plans[n] = Outcome(path, reason, signal)
        if tuple(offers) != r.signals:
            raise InputError("different-expansion-offer")
        n = r.prior.signal.origin if r.prior else r.selected
        if n is not None:
            plans[n] = fourth_review._charge(plans[n], row)

    if type(panel) is Study:
        expected = {s.day.toordinal() for s in panel.sessions}
        expected.update(d.toordinal() for d in panel.holidays)
        if plans.keys() != expected or any(o.carry for o in plans.values()):
            raise InputError("incomplete-expansion-calendar")
    if len({o.path.key for o in plans.values()}) != len(plans):
        raise InputError("duplicate-expansion-key")
    for o in plans.values():
        if (not o.path.terminal or not o.reason or bool(o.entry) != bool(o.exit)
                or not o.entry and (o.gross or o.fees or o.carry or o.fills)):
            raise InputError("incomplete-expansion-account")
    for flow in ("gross", "fees", "carry"):
        if sum(getattr(o, flow) for o in plans.values()) != getattr(final, flow):
            raise InputError("unreconciled-expansion")
    return tuple(_geometry(plans[n], profile) for n in sorted(plans))


def run(panel: Panel | Study, tape: tuple[Event, ...], policy: str, profile: str, *,
        opening_lag_ms: int | None = 0) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-expansion-tape")
    source = input_digest(tape)
    cell = Candidate(panel, policy, profile, opening_lag_ms=opening_lag_ms)
    rows = tuple(cell.push(e) for e in tape)
    final = cell.finish()
    return Book(_snapshot(panel), policy, profile, opening_lag_ms, source, rows, final,
                pilot._days(panel, profile, rows, final), _outcomes(panel, profile, rows, final))


@dataclass(frozen=True, slots=True)
class Match:
    day: date
    expansion: Outcome
    judas: judas_review.Outcome
    london: fourth_review.Outcome

    @property
    def funded(self):
        return tuple(name for name, o in (("ICT-E", self.expansion), ("ICT-D", self.judas),
                                          ("TM-E", self.london)) if o.entry)

    @property
    def far_edges(self):
        """Each policy defines its own box, direction and local session."""
        e, d, t = self.expansion.path, self.judas.path, self.london.path
        return (e.far if e.box and e.plan.side else None,
                (d.high if d.sign == 1 else d.low) if d.box and d.plan.side else None,
                t.target if t.box and t.side else None)


@dataclass(frozen=True, slots=True)
class Comparison:
    expansion: Book
    judas: judas_review.Book
    london: fourth_review.Book
    matches: tuple[Match, ...]
    e_minus_judas: tuple[Fraction, ...]
    e_minus_london: tuple[Fraction, ...]


def contrast(ny: Study, tape: tuple[Event, ...], uk: Study, extended: tuple[Event, ...],
             profile: str, *, box_lag_ms: int | None = 0,
             midnight_lag_ms: int | None = 0) -> Comparison:
    """S19 checks every funded quote and watermark before simulating either clock."""
    pair = judas_review.contrast(ny, tape, uk, extended, profile,
                                 opening_lag_ms=midnight_lag_ms)
    e = run(ny, tape, "ICT-E", profile, opening_lag_ms=box_lag_ms)
    matches = []
    for o, m in zip(e.outcomes, pair.matches, strict=True):
        if m.day != o.path.plan.day or o.path.plan != m.judas.path.plan:
            raise InputError("different-expansion-reference")
        matches.append(Match(m.day, o, m.judas, m.london))
    judas = pilot.difference(e, pair.judas)
    london = tuple(a + b for a, b in zip(judas, pair.daily_difference, strict=True))
    if (sum(judas) != sum(m.expansion.net - m.judas.net for m in matches)
            or sum(london) != sum(m.expansion.net - m.london.net for m in matches)):
        raise InputError("unreconciled-edge-comparison")
    return Comparison(e, pair.judas, pair.london, tuple(matches), judas, london)
