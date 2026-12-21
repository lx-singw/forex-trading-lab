"""C00 on completed EURUSD H1 bids. Prices and ranges are integer points."""

from dataclasses import dataclass
from fractions import Fraction

from .bars import Bar
from .events import InputError
from .grids import WIDTHS

HOUR = WIDTHS["H1"]
HISTORY = 201


@dataclass(frozen=True, slots=True)
class Reading:
    origin: int
    end_ms: int
    count: int
    previous: Fraction | None
    current: Fraction | None
    ranges: tuple[int, ...]
    side: int
    reason: str

    @property
    def distance(self) -> Fraction:
        return Fraction(sum(self.ranges), 7)

    @property
    def grid(self) -> int:
        return (sum(self.ranges) + 6) // 7


def _difference(bars) -> Fraction:
    return (Fraction(sum(b.close for b in bars[-20:]), 20)
            - Fraction(sum(b.close for b in bars[-50:]), 50))


def cross(history: tuple[Bar, ...]) -> Reading:
    """Inspect the pure signal, even if account admission would suppress it."""
    if type(history) is not tuple:
        raise InputError("invalid-history")
    last = None
    for bar in history:
        if (type(bar) is not Bar or bar.symbol != "EURUSD" or bar.frame != "H1"
                or bar.start_ms % HOUR or bar.end_ms - bar.start_ms != HOUR
                or last and (bar.start_ms < last.end_ms or bar.slot <= last.slot
                             or bar.published_ms < last.published_ms
                             or bar.definition_digest != last.definition_digest)):
            raise InputError("invalid-hourly-series")
        last = bar
    key = (last.slot + 1 if last else 0, last.end_ms if last else 0, len(history))
    if len(history) < 51:
        return Reading(*key, None, None, (), 0, "warmup")
    old = _difference(history[:-1])
    new = _difference(history)
    side = 1 if old <= 0 < new else -1 if old >= 0 > new else 0
    ranges = tuple(max(b.high, a.close) - min(b.low, a.close)
                   for a, b in zip(history[-15:-1], history[-14:], strict=True))
    return Reading(*key, old, new, ranges, side, "sma_cross" if side else "no_cross")
