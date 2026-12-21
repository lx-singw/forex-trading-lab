"""Availability of aligned M5 evidence at the primary publication, before any ICT filter."""

from dataclasses import dataclass, field
from typing import Literal

from .bars import Bar
from .events import InputError

_M5 = 300_000


def _valid(bar: Bar, symbol: str, start: int) -> bool:
    return (bar.symbol == symbol and bar.frame == "M5" and bar.start_ms == start
            and start % _M5 == 0 and bar.end_ms == start + _M5
            and bar.end_ms <= bar.earliest_ms <= bar.published_ms)


def _follows(bar: Bar, previous: Bar) -> bool:
    # A single proof may publish several adjacent bars together.
    if bar.order == previous.order:
        return (bar.published_ms, bar.earliest_ms) == (previous.published_ms, previous.earliest_ms)
    return bar.order > previous.order and bar.earliest_ms >= previous.published_ms


def _relative(bar: Bar, primary: Bar, ordered: bool) -> int:
    """-1 known by cutoff, +1 proven late, 0 unresolved or contradictory."""
    if ordered:
        # Only a shared, proven delivery order can resolve a clock tie.
        if bar.order < primary.order and bar.published_ms <= primary.earliest_ms:
            return -1
        if bar.order > primary.order and bar.earliest_ms >= primary.published_ms:
            return 1
    elif bar.published_ms < primary.earliest_ms:
        return -1
    elif bar.earliest_ms > primary.published_ms:
        return 1
    return 0


@dataclass(frozen=True, slots=True)
class PeerWindow:
    """Only a complete and timely window exposes paired bars to a future strategy."""

    primary: tuple[Bar, ...]
    ordered: bool
    _qualified: bool
    _prefix: tuple[Bar, ...] = field(repr=False)

    @property
    def cutoff_ms(self) -> int:
        return self.primary[-1].published_ms

    @property
    def cutoff_order(self) -> int:
        return self.primary[-1].order

    @property
    def status(self) -> Literal["timely", "unknown"]:
        return "timely" if self._qualified and len(self._prefix) == len(self.primary) else "unknown"

    @property
    def aligned(self) -> tuple[Bar, ...]:
        return self._prefix if self.status == "timely" else ()


def _match(primary: tuple[Bar, ...], peer: tuple[Bar, ...], ordered: bool,
           *, at_cutoff: bool) -> tuple[Bar, ...] | None:
    """Match scheduled UTC intervals in publication order. No search for a replacement."""
    if type(peer) is not tuple:
        raise InputError("invalid-peer-history")
    matched = []
    for bar in peer:
        if type(bar) is not Bar:
            raise InputError("invalid-peer-bar")
        relation = _relative(bar, primary[-1], ordered)
        if at_cutoff and relation == 1:
            break
        if bar.end_ms <= primary[0].start_ms or bar.start_ms >= primary[-1].end_ms:
            continue
        if not relation or len(matched) == len(primary):
            return None
        if (bar.definition_digest != primary[0].definition_digest
                or not _valid(bar, "GBPUSD", primary[len(matched)].start_ms)):
            return None
        if matched and not _follows(bar, matched[-1]):
            return None
        matched.append(bar)
    return tuple(matched)


def peer_at(primary: tuple[Bar, ...], peer: tuple[Bar, ...], *,
            ordered: bool, reliable: bool = True) -> PeerWindow:
    """Freeze GBPUSD evidence for exactly EURUSD S through N.

    Supply published M5 bars in delivery order. Set ordered only for a common
    sequencer. Without it, publication bounds must be strictly disjoint. Stale
    or unsupported synchronization requires reliable=False. No processing delay
    is added to N's publication. Missing evidence is never a negative vote.
    """
    if type(ordered) is not bool or type(reliable) is not bool:
        raise InputError("invalid-peer-evidence")
    if type(primary) is not tuple or len(primary) < 2 or any(type(b) is not Bar for b in primary):
        raise InputError("invalid-primary-history")
    for i, bar in enumerate(primary):
        if (not _valid(bar, "EURUSD", primary[0].start_ms + i * _M5)
                or bar.definition_digest != primary[0].definition_digest
                or (i and not _follows(bar, primary[i - 1]))):
            raise InputError("invalid-primary-window")
    known = _match(primary, peer, ordered, at_cutoff=True) if reliable else None
    return PeerWindow(primary, ordered, known is not None, known or ())


def diagnose_peer(window: PeerWindow, peer: tuple[Bar, ...], *,
                  reliable: bool = True) -> Literal["timely", "unknown", "late"]:
    """Audit later evidence without ever releasing new bars to the frozen decision."""
    if type(window) is not PeerWindow or type(reliable) is not bool:
        raise InputError("invalid-peer-window")
    if not window._qualified or window.status == "timely":
        return window.status
    if not reliable:
        return "unknown"
    full = _match(window.primary, peer, window.ordered, at_cutoff=False)
    if full is None or len(full) != len(window.primary):
        return "unknown"
    n = len(window._prefix)
    if full[:n] != window._prefix:
        return "unknown"
    # Even a newly supplied record claiming an earlier timestamp cannot repair
    # an incomplete decision. Only independently proven late evidence is a miss.
    if all(_relative(b, window.primary[-1], window.ordered) == 1 for b in full[n:]):
        return "late"
    return "unknown"
