"""S19. Reconcile Judas decisions and contrast them with TM-E on shared quotes."""

from dataclasses import dataclass, replace
from datetime import date
from fractions import Fraction

from . import fourth_review
from .balances import Account, ZERO
from .events import Clock, Event, InputError, Quote, Watermark
from .fingerprints import input_digest
from .funding import _snapshot
from .intents import Fill, Signal
from .judas import Candidate, Receipt
from .judas_path import Path
from .pilot import Day, _days
from .prices import Terms
from .sequence import MAX_EVENTS
from .silver import Study
from .sizing import Size


@dataclass(frozen=True, slots=True)
class Outcome:
    path: Path
    reason: str = ""
    signal: Signal | None = None
    ready_ms: int | None = None
    decision: Event | None = None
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

    @property
    def room(self):
        if self.terms:
            p = self.terms.plan
            return Fraction(self.terms.target - p.entry, p.entry - p.stop)
        return None


@dataclass(frozen=True, slots=True)
class Book:
    panel: Study
    profile: str
    opening_lag_ms: int | None
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[Day, ...]
    outcomes: tuple[Outcome, ...]
    policy: str = "ICT-D"


def _outcomes(study, rows, final):
    plans = {}
    for row in rows:
        if not row:
            continue
        r = row.execution
        proposals = []
        for path in row.events:
            n = path.number
            if path.stage == "plan":
                if n in plans:
                    raise InputError("duplicate-judas-plan")
                plans[n] = Outcome(path)
            else:
                if n not in plans or plans[n].path.terminal:
                    raise InputError("invalid-judas-transition")
                plans[n] = replace(plans[n], path=path)
            signal = path.proposal()
            if signal:
                if (path.bar.order != row.update.step.order or signal.target != path.plan.target
                        or signal.target in (path.low, path.high)):
                    raise InputError("invalid-judas-confirmation")
                proposals.append(signal)
                reason = "" if r.selected == n else "occupied"
                plans[n] = replace(plans[n], signal=signal, reason=reason)
        if tuple(proposals) != r.signals:
            raise InputError("different-judas-offer")
        n = r.prior.signal.origin if r.prior else r.selected
        if n is not None:
            # S18's market receipt reconciliation also checks S08 readiness
            # and the exclusive deadline. The weekly branch is inapplicable.
            plans[n] = fourth_review._charge(plans[n], row)

    expected = {s.day.toordinal() for s in study.sessions}
    expected.update(d.toordinal() for d in study.holidays)
    if plans.keys() != expected:
        raise InputError("missing-judas-date")
    for n, item in plans.items():
        if not item.signal:
            item = plans[n] = replace(item, reason=item.path.reason)
        if (not item.path.terminal or not item.reason or item.carry
                or bool(item.entry) != bool(item.exit)
                or not item.entry and (item.fees or item.gross or item.fills)):
            raise InputError("incomplete-judas-account")
    for flow in ("gross", "fees", "carry"):
        if sum(getattr(o, flow) for o in plans.values()) != getattr(final, flow):
            raise InputError("unreconciled-judas-flow")
    return tuple(plans[n] for n in sorted(plans))


def run(study: Study, tape: tuple[Event, ...], profile: str, *,
        opening_lag_ms: int | None = 0) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-judas-tape")
    stamp = input_digest(tape)
    cell = Candidate(study, profile, opening_lag_ms=opening_lag_ms)
    rows = tuple(cell.push(q) for q in tape)
    state = cell.finish()
    return Book(_snapshot(study), profile, opening_lag_ms, stamp, rows, state,
                _days(study, profile, rows, state), _outcomes(study, rows, state))


@dataclass(frozen=True, slots=True)
class Match:
    day: date
    judas: Outcome
    london: fourth_review.Outcome

    @property
    def funded(self):
        if self.judas.entry:
            return "both" if self.london.entry else "judas-only"
        return "london-only" if self.london.entry else "neither"

    @property
    def contribution(self):
        return self.judas.net - self.london.net


@dataclass(frozen=True, slots=True)
class Comparison:
    judas: Book
    london: fourth_review.Book
    matches: tuple[Match, ...]
    daily_difference: tuple[Fraction, ...]


def _same_inputs(ny, tape, uk, extended):
    """Only London may have a longer pre-funding prefix in this diagnostic.

    The complete funded tape must agree including every receipt, uncertainty
    bound, proof and duplicate. Local ordinals restart at one for each cursor.
    """
    if (type(ny) is not Study or type(uk) is not Study
            or type(tape) is not tuple or type(extended) is not tuple
            or not 1 <= len(tape) <= len(extended) <= MAX_EVENTS
            or ny.funded_ms != ny.sessions[0].start_ms or ny.funded_ms != uk.funded_ms
            or ny.partition != uk.partition or ny.known_ms != uk.known_ms
            or ny.max_gap_ms != uk.max_gap_ms):
        return False
    # A declared holiday can precede the first open session on either panel.
    first_date = min((ny.sessions[0].day, *ny.holidays))
    if (ny.sessions != tuple(s for s in uk.sessions if s.day >= first_date)
            or set(ny.holidays) != {d for d in uk.holidays if d >= first_date}):
        return False
    offset = len(extended) - len(tape)
    order, seq = 0, {}
    for e in extended[:offset]:
        if type(e) not in (Quote, Watermark, Clock) or e.receipt_bounds[1] >= ny.funded_ms:
            return False
        order = max(order, e.order)
        seq[e.key.stream] = max(seq.get(e.key.stream, 0), e.seq)
    for a, b in zip(tape, extended[offset:], strict=True):
        if (type(a) not in (Quote, Watermark, Clock) or type(a) is not type(b)
                or a.receipt_bounds[0] < ny.funded_ms
                or replace(a, order=a.order + order, seq=a.seq + seq.get(a.key.stream, 0)) != b):
            return False
    return True


def contrast(ict_study: Study, ict_tape: tuple[Event, ...], london_study: Study,
             london_tape: tuple[Event, ...], profile: str, *,
             opening_lag_ms: int | None = 0) -> Comparison:
    if not _same_inputs(ict_study, ict_tape, london_study, london_tape):
        raise InputError("incompatible-contrast")
    ny = run(ict_study, ict_tape, profile, opening_lag_ms=opening_lag_ms)
    uk = fourth_review.run(london_study, london_tape, "TM-E", profile)
    later = {o.path.day: o for o in uk.outcomes}
    matches = tuple(Match(o.path.plan.day, o, later[o.path.plan.day]) for o in ny.outcomes)
    if tuple(d.day for d in ny.days) != tuple(d.day for d in uk.days):
        raise InputError("different-contrast-dates")
    daily = tuple(a.change - b.change for a, b in zip(ny.days, uk.days, strict=True))
    if sum(daily) != sum(m.contribution for m in matches):
        raise InputError("unreconciled-contrast")
    return Comparison(ny, uk, matches, daily)
