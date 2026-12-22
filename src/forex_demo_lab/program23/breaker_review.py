"""S22. Join all H4 origins before comparing independent B, B50 and D ledgers."""

from dataclasses import dataclass, replace
from fractions import Fraction

from . import five_review, pilot
from .balances import Account, ZERO
from .breaker import Candidate, Receipt
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .funding import _snapshot
from .intents import Fill, Signal
from .jea_a import Panel
from .mayne_breaker import Breaker, POLICIES
from .mayne_map import Origin
from .prices import Terms
from .sequence import MAX_EVENTS
from .sizing import Size


@dataclass(frozen=True, slots=True)
class Outcome:
    chart: Origin | Breaker
    reason: str
    signal: Signal | None
    before: Account
    ready_ms: int | None = None
    activation: Quote | None = None
    terms: Terms | None = None
    size: Size | None = None
    entry: Quote | None = None
    exit: Quote | None = None
    fills: tuple[Fill, ...] = ()
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO

    @property
    def net(self):
        return self.gross - self.fees - self.carry

    @property
    def room(self):
        if self.terms:
            return abs(self.terms.target - self.terms.plan.entry)
        return None


@dataclass(frozen=True, slots=True)
class Book:
    panel: Panel
    policy: str
    profile: str
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[pilot.Day, ...]
    outcomes: tuple[Outcome, ...]


def _origin(item):
    return item if isinstance(item, Origin) else item.origin


def _charge(o, row):
    r, u = row.execution, row.update
    q = u.step.event
    if r.vetoes:
        o = replace(o, reason=r.vetoes[0])
    if r.selected is not None and r.active:
        o = replace(o, ready_ms=r.active.ready_ms)
    if u.state.reserved and not r.before.reserved:
        if not q.ready_after(o.ready_ms) or q.receipt_bounds[1] >= o.signal.expires_ms:
            raise InputError("mistimed-breaker")
        o = replace(o, activation=q, terms=r.active.terms, size=u.state.commitment.size)
    if u.entered:
        if (not o.activation or q.order <= o.activation.order
                or q.receipt_bounds[1] >= o.signal.expires_ms):
            raise InputError("premature-breaker-fill")
        o = replace(o, entry=q)
    if u.exited:
        o = replace(o, exit=q, reason=r.fills[-1].kind)
    if r.fills or u.carry:
        o = replace(o, fills=o.fills + r.fills, gross=o.gross + u.gross,
                    fees=o.fees + u.fees, carry=o.carry + u.carry)
    return o


def _outcomes(rows, policy, final):
    seen, decisions = {}, {}
    for row in rows:
        if not row:
            continue
        r, offers = row.execution, []
        for item in row.events:
            origin = _origin(item)
            n = origin.number
            if n in decisions or seen.setdefault(n, origin.key) != origin.key:
                raise InputError("repeated-breaker")
            if isinstance(item, Origin):
                if item.reason:
                    decisions[n] = Outcome(item, item.reason, None, r.before)
                continue
            if not item.terminal:
                continue
            signal, reason = item.proposal(policy), item.rejection(policy)
            if signal:
                if item.m.order != row.update.step.order or signal.watch_ms != item.m.end_ms:
                    raise InputError("wrong-breaker-publication")
                offers.append(signal)
                if r.selected != n:
                    reason = "occupied" if r.before.occupied else "priority"
            decisions[n] = Outcome(item, reason, signal, r.before)
        if tuple(offers) != r.signals:
            raise InputError("different-breaker-offer")
        n = r.prior.signal.origin if r.prior else r.selected
        if n is not None:
            decisions[n] = _charge(decisions[n], row)
    if seen.keys() != decisions.keys() or len(set(seen.values())) != len(seen):
        raise InputError("incomplete-breaker-origins")
    for o in decisions.values():
        if (not o.reason or bool(o.entry) != bool(o.exit)
                or not o.entry and (o.fills or o.gross or o.fees or o.carry)):
            raise InputError("incomplete-breaker-account")
    for flow in ("gross", "fees", "carry"):
        if sum(getattr(o, flow) for o in decisions.values()) != getattr(final, flow):
            raise InputError("unreconciled-breaker")
    return tuple(decisions[n] for n in seen)


def run(panel: Panel, tape: tuple[Event, ...], policy: str, profile: str) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-breaker-tape")
    source = input_digest(tape)
    cell = Candidate(panel, policy, profile)
    rows = tuple(cell.push(e) for e in tape)
    final = cell.finish()
    return Book(_snapshot(panel), policy, profile, source, rows, final,
                pilot._days(panel, profile, rows, final), _outcomes(rows, policy, final))


@dataclass(frozen=True, slots=True)
class Match:
    origin: Origin
    b: Outcome
    b50: Outcome
    d: five_review.Outcome

    @property
    def depth(self):
        return self.b.chart.depth if isinstance(self.b.chart, Breaker) else None

    @property
    def excluded_ms(self):
        if self.b.reason == "depth":
            return self.b.chart.s.published_ms
        return None

    @property
    def raw(self):
        return tuple(name for name, o in zip((*POLICIES, "TM-D"), (self.b, self.b50, self.d))
                     if o.signal)

    @property
    def funded(self):
        return tuple(name for name, o in zip((*POLICIES, "TM-D"), (self.b, self.b50, self.d))
                     if o.entry)


@dataclass(frozen=True, slots=True)
class Comparison:
    b: Book
    b50: Book
    d: five_review.Report
    matches: tuple[Match, ...]
    b_minus_b50: tuple[Fraction, ...]
    b_minus_d: tuple[Fraction, ...]

    @property
    def first_exclusion(self):
        return min((m for m in self.matches if m.excluded_ms is not None),
                   key=lambda m: (m.excluded_ms, m.origin.number), default=None)


def match(b: Outcome, broad: Outcome, d: five_review.Outcome) -> Match:
    """Raw inclusion is mandatory. Account occupancy can reverse fill inclusion."""
    origin = _origin(b.chart)
    if b.chart != broad.chart or origin != _origin(d.chart):
        raise InputError("different-mayne-origin")
    if b.signal and not broad.signal:
        raise InputError("missing-b50-signal")
    for o, policy in ((b, "TM-B"), (broad, "TM-B50")):
        expected = b.chart.proposal(policy) if isinstance(b.chart, Breaker) else None
        if expected != o.signal:
            raise InputError("different-breaker-signal")
    # A simultaneous, earlier-ranked B50-only origin can win the broad
    # slot even when both accounts began the event flat.
    if (b.signal and b.before == broad.before and broad.reason != "priority"
            and b != broad):
        raise InputError("different-shared-order")
    if b.terms and broad.terms and (b.terms != broad.terms or b.activation != broad.activation):
        raise InputError("different-breaker-price")
    return Match(origin, b, broad, d)


def compare(panel: Panel, tape: tuple[Event, ...], profile: str, *, reverse=False) -> Comparison:
    policies = (*POLICIES, "TM-D")
    cells = {p: (five_review.run if p == "TM-D" else run)(panel, tape, p, profile)
             for p in (reversed(policies) if reverse else policies)}
    b, broad, d = (cells[p] for p in policies)
    for left, right, other in zip(b.rows, broad.rows, d.rows, strict=True):
        if left is None or right is None or other is None:
            if left is right is other is None:
                continue
            raise InputError("different-mayne-delivery")
        if (left.events != right.events
                or tuple(e for e in left.events if isinstance(e, Origin))
                != tuple(e for e in other.events if isinstance(e, Origin))):
            raise InputError("different-mayne-history")
    matches = tuple(match(*group) for group in zip(b.outcomes, broad.outcomes, d.outcomes,
                                                  strict=True))
    daily, descriptive = pilot.difference(b, broad), pilot.difference(b, d)
    if (sum(daily) != sum(m.b.net - m.b50.net for m in matches)
            or sum(descriptive) != sum(m.b.net - m.d.net for m in matches)):
        raise InputError("unreconciled-mayne-pair")
    return Comparison(b, broad, d, matches, daily, descriptive)
