"""Immutable synthetic input records. Times are integer UTC milliseconds on a fixture clock."""

from dataclasses import dataclass
from typing import NamedTuple

SYMBOLS = ("EURUSD", "GBPUSD")
MAX_INT = (1 << 63) - 1


class InputError(ValueError):
    """A stable diagnostic. Never interpolate an untrusted input into a reason."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def integer(value: int, *, minimum: int = -MAX_INT) -> None:
    if type(value) is not int or not minimum <= value <= MAX_INT:
        raise InputError("invalid-integer")


def _bounds(ms: int, error: int) -> tuple[int, int]:
    integer(ms)
    integer(error, minimum=0)
    if abs(ms) + error > MAX_INT:
        raise InputError("clock-overflow")
    return ms - error, ms + error


class EventKey(NamedTuple):
    """One source message, independent of its contents or delivery attempt."""

    stream: str
    revision: int
    seq: int


@dataclass(frozen=True, slots=True, kw_only=True)
class _Observation:
    seq: int
    order: int
    receipt_ms: int
    symbol: str = "EURUSD"
    revision: int = 1
    segment: int = 1
    receipt_error_ms: int = 0
    complete: bool = True
    correction: bool = False

    def __post_init__(self):
        if type(self.symbol) is not str or self.symbol not in SYMBOLS:
            raise InputError("invalid-symbol")
        for field in (self.seq, self.order, self.revision, self.segment):
            integer(field, minimum=1)
        _bounds(self.receipt_ms, self.receipt_error_ms)
        if self.complete is not True:
            raise InputError("unproven-coverage")
        if self.correction is not False:
            raise InputError("correction-unsupported")

    @property
    def key(self) -> EventKey:
        return EventKey(self.symbol, self.revision, self.seq)

    @property
    def receipt_bounds(self) -> tuple[int, int]:
        return _bounds(self.receipt_ms, self.receipt_error_ms)


@dataclass(frozen=True, slots=True, kw_only=True)
class Quote(_Observation):
    """A complete two-sided snapshot in integer points with explicit side flags."""

    source_ms: int
    bid: int
    ask: int
    source_error_ms: int = 0
    bid_updated: bool = True
    ask_updated: bool = True
    tradeable: bool = True

    def __post_init__(self):
        _Observation.__post_init__(self)
        integer(self.bid, minimum=1)
        integer(self.ask, minimum=1)
        if self.ask < self.bid:
            raise InputError("crossed-quote")
        if any(type(f) is not bool for f in (self.bid_updated, self.ask_updated, self.tradeable)):
            raise InputError("invalid-flag")
        if not (self.bid_updated or self.ask_updated):
            raise InputError("empty-update")
        if self.source_bounds[1] > self.receipt_bounds[0]:
            raise InputError("unsupported-source-receipt-order")

    @property
    def source_bounds(self) -> tuple[int, int]:
        return _bounds(self.source_ms, self.source_error_ms)

    def ready_after(self, cutoff_ms: int) -> bool:
        """Both clocks must be strictly past the supplied processing deadline."""
        integer(cutoff_ms)
        if not self.tradeable:
            return False
        intervals = (self.source_bounds, self.receipt_bounds)
        if any(hi <= cutoff_ms for _, hi in intervals):
            return False
        if any(lo <= cutoff_ms for lo, _ in intervals):
            raise InputError("ambiguous-readiness")
        return True


@dataclass(frozen=True, slots=True, kw_only=True)
class Watermark(_Observation):
    """Positive evidence that all updates with source time < until_ms are known."""

    until_ms: int

    def __post_init__(self):
        _Observation.__post_init__(self)
        integer(self.until_ms)
        if self.until_ms > self.receipt_bounds[0]:
            raise InputError("premature-watermark")


@dataclass(frozen=True, slots=True, kw_only=True)
class Clock:
    """Exact scheduler delivery. Carries no quote or evidence of stream completeness."""

    seq: int
    order: int
    receipt_ms: int

    def __post_init__(self):
        integer(self.seq, minimum=1)
        integer(self.order, minimum=1)
        integer(self.receipt_ms)

    @property
    def key(self) -> EventKey:
        return EventKey("clock", 1, self.seq)

    @property
    def receipt_bounds(self) -> tuple[int, int]:
        return self.receipt_ms, self.receipt_ms


Event = Quote | Watermark | Clock
