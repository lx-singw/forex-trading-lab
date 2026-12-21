"""CL-A/B share one H4 impulse, one first contact and one closing M15 turn."""

from dataclasses import dataclass, replace

from .bars import Bar
from .cl_leg import Gap, gaps, spent
from .events import InputError, Quote
from .evidence import digest
from .grids import WIDTHS
from .pivots import PivotCheck, Trend, pivot_checks, trend


_M15 = WIDTHS["M15"]


@dataclass(frozen=True, slots=True)
class Parent:
    bar: Bar
    context: Trend
    gap: Gap | None
    reason: str = ""

    @property
    def key(self) -> str:
        p, t = self.context.points[-2:]
        return digest(("P23-G0.1/CL", self.bar.definition_digest, self.bar.symbol,
                       self.bar.frame, self.side, p.center.start_ms, t.center.start_ms))

    @property
    def side(self):
        return "buy" if self.context.direction == "up" else "sell"

    @property
    def sign(self):
        return 1 if self.side == "buy" else -1

    @property
    def p(self):
        return self.context.points[-2].level

    @property
    def target(self):
        return self.context.points[-1].level

    @property
    def near(self):
        return self.gap.high if self.sign == 1 else self.gap.low

    @property
    def far(self):
        return self.gap.low if self.sign == 1 else self.gap.high

    @property
    def deadline_ms(self):
        # Earlier closures and partition cutoffs are enforced by the caller.
        return self.bar.end_ms + 8 * WIDTHS["H4"]


def _breach(plan, bars):
    start = plan.context.points[-2].center.slot
    return any(b.slot > start and (b.close - plan.p) * plan.sign < 0 for b in bars)


def parent(bars: tuple[Bar, ...], quotes: tuple[Quote, ...]) -> Parent | None:
    """Use the H4 prefix ending with this publication. Emit the impulse once."""
    latest = bars[-1]
    if latest.frame != "H4":
        raise InputError("invalid-cl-parent")
    context = trend(bars, "CL", before_ms=latest.published_ms + 1)
    if not context.direction or context.points[-1].window[-1] != latest:
        return None
    p, t = context.points[-2:]
    leg = tuple(b for b in bars if p.center.slot <= b.slot <= t.center.slot)
    candidates = gaps(leg, "buy" if context.direction == "up" else "sell")
    gap = candidates[-1] if candidates else None
    plan = Parent(latest, context, gap)
    if _breach(plan, bars):
        return replace(plan, reason="lost-protection")
    if not gap:
        return replace(plan, reason="no-parent-gap")
    lo, hi = sorted((plan.p, plan.target))
    if not lo < gap.low < gap.high < hi:
        return replace(plan, reason="parent-gap-outside")
    if spent(gap, bars):
        return replace(plan, reason="parent-gap-spent")
    # Full bars alone omit partial buckets and quotes in the proof delay.
    for q in quotes:
        if q.order > latest.order:
            break
        if not q.tradeable or q.source_bounds[1] < gap.end_ms:
            continue
        if q.source_bounds[0] < gap.end_ms:
            raise InputError("ambiguous-parent-gap")
        if q.source_ms >= t.center.end_ms and (q.bid - plan.target) * plan.sign >= 0:
            return replace(plan, reason="target-spent")
        if gap.low <= q.bid <= gap.high:
            return replace(plan, reason="parent-gap-spent")
        if q.source_ms >= latest.end_ms and (q.bid - plan.far) * plan.sign < 0:
            return replace(plan, reason="jump-through")
    return plan


def intact(plan: Parent, bars: tuple[Bar, ...]) -> bool:
    """Recheck the rolling trend and the original P and T at every H4 proof."""
    current = trend(bars, "CL", before_ms=bars[-1].published_ms + 1)
    return (not plan.reason and current.direction == plan.context.direction
            and current.points[-2:] == plan.context.points[-2:] and not _breach(plan, bars))


@dataclass(frozen=True, slots=True)
class Turn:
    quote: Quote
    pullback: tuple[PivotCheck, ...] = ()
    reference: PivotCheck | None = None
    sweep: str = "absent"
    reason: str = ""
    confirmation: Bar | None = None
    prior_breach: bool = False

    @property
    def start_ms(self):
        return self.quote.source_ms // _M15 * _M15

    @property
    def k(self):
        return self.pullback[-1].level if self.pullback else None

    @property
    def j(self):
        return self.reference.level if self.reference else None


def contact(plan: Parent, quote: Quote, bars: tuple[Bar, ...],
            quotes: tuple[Quote, ...] = ()) -> Turn:
    """Freeze K and J strictly before the first touched quarter starts."""
    if (plan.reason or not quote.tradeable or quote.symbol != plan.bar.symbol
            or (quote.bid - plan.near) * plan.sign > 0):
        raise InputError("invalid-cl-contact")
    turn = Turn(quote)
    if (quote.bid - plan.far) * plan.sign < 0:
        return replace(turn, reason="jump-through")
    if not plan.bar.known_before(turn.start_ms):
        return replace(turn, reason="early-contact")
    points = pivot_checks(bars, "CL", before_ms=turn.start_ms)
    kind, opposite = ("high", "low") if plan.sign == 1 else ("low", "high")
    pair = tuple(p for p in points if p.kind == kind)[-2:]
    j = next((p for p in reversed(points) if p.kind == opposite), None)
    turn = replace(turn, pullback=pair, reference=j)
    if len(pair) < 2 or (pair[0].level - pair[1].level) * plan.sign <= 0:
        return replace(turn, reason="no-pullback")
    # Keep observations even in truncated intervals that supply no full bar.
    if j and any(q.tradeable and j.center.end_ms <= q.source_ms < turn.start_ms
                 and (q.bid - j.level) * plan.sign < 0 for q in quotes):
        return replace(turn, prior_breach=True)
    return turn


def adverse(plan: Parent, bar: Bar) -> bool:
    """The M15 close veto ends when the limit becomes active."""
    return (bar.close - plan.far) * plan.sign < 0


def _sweep(turn, bars, sign):
    if not turn.reference:
        return "absent"
    b = bars[-1]
    if turn.prior_breach or any(x.slot > turn.reference.center.slot
                               and (x.low < turn.j if sign == 1 else x.high > turn.j)
                               for x in bars[:-1]):
        return "failed"
    pierced = b.low < turn.j if sign == 1 else b.high > turn.j
    if pierced and (b.close - turn.j) * sign > 0:
        return "present"
    return "failed"


def advance(plan: Parent, turn: Turn, bars: tuple[Bar, ...]) -> Turn:
    """Process a single new M15 proof with its complete chronological prefix."""
    b = bars[-1]
    if turn.reason or turn.confirmation or b.start_ms < turn.start_ms:
        return turn
    elapsed = (b.start_ms - turn.start_ms) // _M15
    if not elapsed:
        turn = replace(turn, sweep=_sweep(turn, bars, plan.sign))
        # A late publication can invalidate a frozen K but cannot supply a new one.
        if any(x.slot > turn.pullback[-1].center.slot and (x.close - turn.k) * plan.sign > 0
               for x in bars[:-1]):
            return replace(turn, reason="broken-k")
    if adverse(plan, b):
        return replace(turn, reason="parent-edge")
    if elapsed <= 8 and (b.close - turn.k) * plan.sign > 0:
        if not elapsed:
            return replace(turn, reason="contact-break")
        return replace(turn, confirmation=b)
    return replace(turn, reason="turn-expired") if elapsed >= 8 else turn
