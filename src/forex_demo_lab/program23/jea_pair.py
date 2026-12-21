"""P23-S13. Direct versus confirmed on every common invented H4 origin."""

from collections import defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction

from .balances import ZERO
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .funding import _snapshot
from .jea_a import Contact, Direct, Origin, Panel
from .jea_b import Confirmed, Receipt
from .pilot import Cell, _days, difference
from .prices import Terms
from .sequence import MAX_EVENTS


@dataclass(frozen=True, slots=True)
class Outcome:
    """A settled trade or a documented abstention. Terms bind at reservation."""

    reason: str
    signal_ms: int | None = None
    ready_ms: int | None = None
    activation: Quote | None = None
    terms: Terms | None = None
    risk: Fraction = ZERO
    entry: Quote | None = None
    steps: int = 0
    exit: Quote | None = None
    close_price: int | None = None
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO

    @property
    def net(self) -> Fraction:
        return self.gross - self.fees - self.carry

    @property
    def distance(self) -> int | None:
        if self.terms:
            return abs(self.terms.plan.entry - self.terms.plan.stop)
        return None

    @property
    def spread_fraction(self) -> Fraction | None:
        return Fraction(self.terms.spread, self.distance) if self.terms else None


@dataclass(frozen=True, slots=True)
class Pair:
    origin: Origin
    visit: Contact | None
    a: Outcome
    b: Outcome

    @property
    def group(self) -> str:
        if self.a.entry:
            return "both" if self.b.entry else "a-only"
        return "b-only" if self.b.entry else "neither"

    @property
    def difference(self) -> Fraction:
        return self.b.net - self.a.net

    @property
    def delay_ms(self) -> int | None:
        if self.a.entry and self.b.entry:
            return self.b.entry.receipt_bounds[1] - self.a.entry.receipt_bounds[1]
        return None

    @property
    def improvement(self) -> int | None:
        if self.a.entry and self.b.entry:
            plan = self.a.terms.plan
            return plan.sign * (plan.entry - self.b.terms.plan.entry)
        return None


@dataclass(frozen=True, slots=True)
class Group:
    group: str
    count: int
    difference: Fraction
    outcome: str = ""
    missed_reason: str = ""


@dataclass(frozen=True, slots=True)
class Report:
    a: Cell
    b: Cell
    pairs: tuple[Pair, ...]
    daily: tuple[Fraction, ...]

    @property
    def source_digest(self) -> str:
        return self.a.source_digest

    @property
    def visited(self) -> tuple[Pair, ...]:
        """A bid that jumped through is retained in pairs, outside this subset."""
        return tuple(p for p in self.pairs if p.visit and not p.visit.through)

    @property
    def groups(self) -> tuple[Group, ...]:
        totals = {label: [] for label in ("both", "a-only", "b-only", "neither")}
        for p in self.pairs:
            totals[p.group].append(p.difference)
        return tuple(Group(k, len(v), sum(v, ZERO)) for k, v in totals.items())

    @property
    def misses(self) -> tuple[Group, ...]:
        totals = defaultdict(list)
        for p in self.pairs:
            if p.group not in ("a-only", "b-only"):
                continue
            trade, miss = (p.a, p.b) if p.a.entry else (p.b, p.a)
            sign = "win" if trade.net > 0 else "loss" if trade.net < 0 else "flat"
            totals[p.group, sign, miss.reason].append(p.difference)
        return tuple(Group(k, len(v), sum(v, ZERO), sign, reason)
                     for (k, sign, reason), v in sorted(totals.items()))


def _outcomes(cell, origins):
    """Assign costs to the prior slot even when a new signal is blocked on exit."""
    outcomes = {n: Outcome(o.vetoes[0] if o.vetoes else "") for n, o in origins.items()}
    for row in cell.rows:
        if not row:
            continue
        r, u = row.execution, row.update
        event = u.step.event
        if isinstance(row, Receipt):
            for child in row.events:
                if child.reason:
                    outcomes[child.number] = replace(outcomes[child.number], reason=child.reason)
        for s in r.signals:
            current = outcomes[s.origin]
            if current.signal_ms is not None:
                raise InputError("duplicate-pair-attempt")
            reason = current.reason
            if s.origin != r.selected:
                reason = "occupied" if r.before.occupied else "priority"
            outcomes[s.origin] = replace(current, reason=reason, signal_ms=event.receipt_bounds[1])
        n = r.prior.signal.origin if r.prior else r.selected
        if n is None:
            continue
        current = outcomes[n]
        if r.selected and r.active:
            current = replace(current, ready_ms=r.active.ready_ms)
        if r.vetoes and not (current.reason and r.vetoes[0] == "price-veto"):
            current = replace(current, reason=r.vetoes[0])
        if u.state.reserved and not r.before.reserved:
            current = replace(current, activation=event, terms=r.active.terms,
                              risk=u.state.reserved_risk)
        if u.entered:
            current = replace(current, entry=event, steps=u.entered)
        if u.exited:
            leg = r.fills[-1]
            current = replace(current, exit=event, close_price=leg.price, reason=leg.kind)
        if u.gross or u.fees or u.carry:
            current = replace(current, gross=current.gross + u.gross, fees=current.fees + u.fees,
                              carry=current.carry + u.carry)
        outcomes[n] = current
    for result in outcomes.values():
        if (not result.reason or bool(result.entry) != bool(result.exit)
                or not result.entry and (result.gross or result.fees or result.carry)):
            raise InputError("unfinished-pair")
    for flow in ("gross", "fees", "carry"):
        if sum(getattr(o, flow) for o in outcomes.values()) != getattr(cell.state, flow):
            raise InputError("unreconciled-pair")
    return outcomes


def _combine(a: Cell, b: Cell) -> Report:
    daily = difference(b, a)
    origins, visits = {}, {}
    if len(a.rows) != len(b.rows):
        raise InputError("unpaired-coverage")
    for x, y in zip(a.rows, b.rows, strict=True):
        if x is None and y is None:
            continue
        if (not x or not y or x.update.step != y.update.step or x.funded != y.funded
                or x.daily != y.daily or x.origins != y.origins or x.visits != y.visits):
            raise InputError("unpaired-origins")
        for o in x.origins:
            if o.number in origins:
                raise InputError("duplicate-parent")
            origins[o.number] = o
        for v in x.visits:
            if v.number not in origins or v.number in visits:
                raise InputError("unpaired-contact")
            visits[v.number] = v
    left, right = _outcomes(a, origins), _outcomes(b, origins)
    pairs = tuple(Pair(o, visits.get(n), left[n], right[n]) for n, o in origins.items())
    if sum(p.difference for p in pairs) != sum(daily):
        raise InputError("unreconciled-pair")
    return Report(a, b, pairs, daily)


def compare(panel: Panel, tape: tuple[Event, ...], profile: str, *, reverse=False) -> Report:
    """Run independent books. Withhold comparison on any open or missing evidence."""
    if (type(panel) is not Panel or type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS
            or type(reverse) is not bool):
        raise InputError("invalid-pair-tape")
    panel = _snapshot(panel)
    source = input_digest(tape)
    policies = (("JEA-A", Direct), ("JEA-B", Confirmed))
    cells = {}
    for policy, engine in reversed(policies) if reverse else policies:
        run = engine(panel, profile)
        rows = tuple(run.push(e) for e in tape)
        final = run.finish()
        days = _days(panel, profile, rows, final)
        cells[policy] = Cell(policy, profile, panel, source, rows, final, days, None)
    return _combine(cells["JEA-A"], cells["JEA-B"])
