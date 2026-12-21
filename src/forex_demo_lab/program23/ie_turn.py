"""S16. Freeze the first Inter Equity M15 pair, break and additional defenses."""

from dataclasses import dataclass, replace

from .bars import Bar
from .events import InputError, Quote
from .grids import WIDTHS
from .ie_outer import Parent
from .pivots import PivotCheck, pivot_checks


@dataclass(frozen=True, slots=True)
class Turn:
    parent: Parent
    recent: tuple[Bar, ...] = ()
    k_pivot: PivotCheck | None = None
    l_pivot: PivotCheck | None = None
    i: Bar | None = None
    reactions: tuple[Bar, ...] = ()
    reason: str = ""

    @property
    def k(self):
        return self.k_pivot.level if self.k_pivot else None

    @property
    def l(self):
        return self.l_pivot.level if self.l_pivot else None

    @property
    def width(self):
        return abs(self.k - self.l) // 4 if self.i else None

    @property
    def f(self):
        return self.reactions[0] if self.reactions else None


def known(bar: Bar | None, quote: Quote) -> bool:
    """An earlier ordered proof may share a timestamp with the trigger."""
    if not bar or bar.order >= quote.order:
        return False
    if bar.symbol != quote.symbol or bar.published_ms > quote.receipt_bounds[0]:
        raise InputError("unordered-ie-proof")
    return True


def _whole(i, b):
    """The break must already be known at the start of the defense."""
    if i.published_ms < b.start_ms:
        return True
    if i.published_ms > b.start_ms:
        if i.earliest_ms <= b.start_ms:
            raise InputError("ambiguous-ie-defense")
        return False
    # On a boundary the proof must precede the first tradeable observation.
    proof, first = i.proof_key, b.first_key
    if not proof or not first or proof.revision != first.revision:
        raise InputError("unproven-ie-defense")
    return proof.seq < first.seq


def _window(turn, b):
    parent = turn.parent
    width = WIDTHS["M15"]
    if (b.frame != "M15" or b.symbol != parent.o.symbol or b.start_ms % width
            or b.end_ms - b.start_ms != width):
        raise InputError("invalid-ie-child")
    if not turn.recent:
        if b.start_ms != parent.start_ms:
            raise InputError("missing-ie-child")
    else:
        prev = turn.recent[-1]
        if (b.start_ms != prev.end_ms or b.slot != prev.slot + 1
                or b.definition_digest != prev.definition_digest):
            raise InputError("discontinuous-ie-child")
        if b.order == prev.order:
            if (b.earliest_ms, b.published_ms, b.proof_key) != (
                    prev.earliest_ms, prev.published_ms, prev.proof_key):
                raise InputError("inconsistent-ie-proof")
        elif b.order < prev.order or prev.published_ms > b.earliest_ms:
            raise InputError("unordered-ie-proof")
    return turn.recent[-2:] + (b,)


def advance(turn: Turn, bar: Bar) -> Turn:
    """Publish one quarter. The caller consumes U from ordered bids before publication."""
    p = turn.parent
    if turn.reason or bar.start_ms < p.start_ms:
        return turn
    if p.reason or p.side not in ("buy", "sell"):
        raise InputError("invalid-ie-parent")
    if not bar.known_before(p.deadline_ms):
        return replace(turn, reason="parent-expired")
    window = _window(turn, bar)
    item = replace(turn, recent=window)
    sign = p.sign
    if not item.l_pivot:
        if len(window) < 3:
            return item
        mark, = pivot_checks(window, "IE", before_ms=bar.published_ms + 1)
        first, second = ("high", "low") if sign == 1 else ("low", "high")
        if not item.k_pivot:
            return replace(item, k_pivot=mark) if mark.kind == first else item
        if mark.kind == second:
            item = replace(item, l_pivot=mark)
        # Through and including L's confirming close, an early break also
        # removes the simpler S opportunity. Wicks and exact closes survive.
        if (bar.close - item.k) * sign > 0:
            return replace(item, reason="early-break")
        if item.l_pivot:
            if item.k_pivot.order >= mark.order:
                return replace(item, reason="simultaneous-pair")
            if not sign * p.e < sign * item.l < sign * item.k < sign * p.t:
                return replace(item, reason="invalid-pair")
        return item

    extreme = bar.low if sign == 1 else bar.high
    distance = (extreme - item.l) * sign
    if distance < 0:
        # A delayed publication can expose an earlier sweep, never a defense.
        return replace(item, reason="prior-breach")
    if (bar.close - item.k) * sign <= 0:
        return item
    if not item.i:
        # I needs only the close. Its opening tick may precede proof of L.
        return replace(item, i=bar) if bar.order > item.l_pivot.order else item
    if (item.width and distance <= item.width and bar.order > item.i.order
            and _whole(item.i, bar)):
        return replace(item, reactions=item.reactions + (bar,))
    return item
