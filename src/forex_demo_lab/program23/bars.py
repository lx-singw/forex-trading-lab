"""Immutable bid bars and evidence emitted at a single proven delivery."""

from dataclasses import dataclass

from .events import SYMBOLS, EventKey, InputError, integer
from .sequence import Step


# Highest dependency first when a single proof releases multiple frames.
FRAMES = ("W1", "TM_W1", "D1", "H4", "H1", "M15", "M10", "M5")


@dataclass(frozen=True, slots=True, kw_only=True)
class Bar:
    """A full scheduled bucket, never a forming candle. Times are UTC milliseconds.

    Direct construction also supports small S04 unit witnesses. The chart
    builder supplies the count, observation keys, proof and prefix provenance.
    """

    symbol: str
    frame: str
    slot: int
    start_ms: int
    end_ms: int
    open: int
    high: int
    low: int
    close: int
    published_ms: int
    order: int
    published_from_ms: int | None = None
    quarter_count: int = 0
    count: int = 0
    first_key: EventKey | None = None
    high_key: EventKey | None = None
    low_key: EventKey | None = None
    last_key: EventKey | None = None
    proof_key: EventKey | None = None
    prefix_digest: str = ""
    definition_digest: str = ""

    def __post_init__(self):
        if (type(self.symbol) is not str or self.symbol not in SYMBOLS
                or type(self.frame) is not str or self.frame not in FRAMES):
            raise InputError("invalid-series")
        for value in (self.start_ms, self.end_ms, self.published_ms):
            integer(value)
        for value in (self.slot, self.count, self.quarter_count):
            integer(value, minimum=0)
        for value in (self.order, self.open, self.high, self.low, self.close):
            integer(value, minimum=1)
        early = self.published_ms if self.published_from_ms is None else self.published_from_ms
        integer(early)
        if not self.start_ms < self.end_ms <= early <= self.published_ms:
            raise InputError("invalid-bar-time")
        if not self.low <= min(self.open, self.close) <= max(self.open, self.close) <= self.high:
            raise InputError("invalid-bar-price")
        if self.quarter_count > 16 or (self.frame != "H4" and self.quarter_count):
            raise InputError("invalid-quarter-count")
        if type(self.prefix_digest) is not str or type(self.definition_digest) is not str:
            raise InputError("invalid-bar-prefix")
        for key in (self.first_key, self.high_key, self.low_key, self.last_key, self.proof_key):
            if key is not None and (type(key) is not EventKey or key.stream != self.symbol):
                raise InputError("invalid-bar-evidence")

    @property
    def earliest_ms(self) -> int:
        return self.published_ms if self.published_from_ms is None else self.published_from_ms

    def known_before(self, cutoff_ms: int) -> bool:
        """Strict information cutoff, e.g. before a child interval starts."""
        integer(cutoff_ms)
        if self.earliest_ms < cutoff_ms <= self.published_ms:
            raise InputError("ambiguous-publication-cutoff")
        return self.published_ms < cutoff_ms


@dataclass(frozen=True, slots=True)
class Exclusion:
    """Known calendar restriction. The interval cannot become a chart candle."""

    frame: str
    slot: int
    start_ms: int
    end_ms: int
    reason: str


@dataclass(frozen=True, slots=True)
class Closure:
    """An execution instruction for later integration. It never fills an order."""

    close_ms: int
    reopen_ms: int | None
    cancel_unfilled: bool = True
    preserve_open_risk: bool = True


@dataclass(frozen=True, slots=True)
class Publication:
    """Apply deadlines/closures first. Resolve old obligations before new bars."""

    step: Step
    closures: tuple[Closure, ...]
    bars: tuple[Bar, ...]
    excluded: tuple[Exclusion, ...]
