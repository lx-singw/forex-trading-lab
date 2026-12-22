"""S30. One synthetic validation preflight. No data reader or account capability."""

from dataclasses import dataclass

from .balances import Account, DAY_MS
from .events import InputError
from .evidence import digest
from .history import History, minima, shortfalls
from .panel import CORE, PROFILES


# Abstract clock for metadata examples, distinct from the short S29 paths.
WEEK = 7 * DAY_MS
FIRST, START, END = (n * WEEK for n in (10, 130, 234))
SYMBOLS = ("EURUSD", "GBPUSD")


@dataclass(frozen=True, slots=True)
class Chunk:
    symbol: str
    archive: str
    revision: int
    first_ms: int
    end_ms: int


@dataclass(frozen=True, slots=True)
class Restriction:
    symbol: str
    archive: str
    reason: str
    first_ms: int
    end_ms: int


@dataclass(frozen=True, slots=True)
class Feature:
    symbol: str
    observed_ms: int
    confirmed_ms: int
    received_ms: int
    decision_ms: int


@dataclass(frozen=True, slots=True, repr=False)
class Proposal:
    mode: str
    chunks: tuple[Chunk, ...]
    holdout: str
    histories: tuple[History, ...]
    opening: tuple[tuple[str, str, Account], ...]
    features: tuple[Feature, ...]
    c_hours: tuple[int, ...]
    h_sign: int
    spread_limit: int


_CHUNKS = tuple(Chunk(s, "primary", 1, FIRST, END) for s in SYMBOLS)


def fixture():
    histories = tuple(History(p, START, START, 120, tuple(minima(p).items())) for p in CORE)
    opening = tuple((p, c, Account(START // DAY_MS, START)) for c in PROFILES for p in CORE)
    features = tuple(Feature(s, START - 2, START - 1, START, START) for s in SYMBOLS)
    return Proposal("invented", _CHUNKS, digest(_CHUNKS), histories, opening, features,
                    (3, 10, 14), 1, 15)


# Hash of the complete typed fixture. A caller cannot authorize its own new hash.
SEAL = "699cdfd1f87453233bb46ca076ef97903c6be3d064fd3d18b9f4eddba76c0fca"


def _require(condition, reason):
    if not condition:
        raise InputError(reason)


def _restrict(row):
    _require(type(row) is Restriction and type(row.symbol) is str and row.symbol in SYMBOLS
             and type(row.archive) is str and row.archive in ("primary", "alternative")
             and type(row.reason) is str and row.reason in ("excluded", "protected", "exposed")
             and type(row.first_ms) is type(row.end_ms) is int
             and 0 <= row.first_ms < row.end_ms, "invalid-restriction")
    return row


def _preflight(proposal, restrictions):
    _require(type(proposal.mode) is str and proposal.mode == "invented", "invalid-proposal")
    chunks = proposal.chunks
    _require(type(chunks) is tuple and len(chunks) == 2, "source-pair")
    for part, symbol in zip(chunks, SYMBOLS, strict=True):
        _require(type(part) is Chunk and type(part.symbol) is str and part.symbol == symbol
                 and type(part.first_ms) is type(part.end_ms) is int
                 and 0 <= part.first_ms < START < part.end_ms, "invalid-span")
        for row in restrictions:
            # Archive identity cannot erase exposure. Include the entire stored chunk.
            if (row.symbol == symbol and part.first_ms < row.end_ms
                    and row.first_ms < part.end_ms):
                raise InputError(row.reason)
        _require(START - part.first_ms >= 120 * WEEK, "short-warmup")

    _require(proposal.holdout == digest(chunks), "changed-commitment")
    _require(chunks == _CHUNKS, "changed-source")
    _require(type(proposal.features) is tuple, "invalid-feature")
    for f in proposal.features:
        _require(type(f) is Feature and f.symbol in SYMBOLS
                 and all(type(t) is int for t in (f.observed_ms, f.confirmed_ms,
                                                  f.received_ms, f.decision_ms))
                 and FIRST <= f.observed_ms <= f.confirmed_ms <= f.received_ms <= f.decision_ms
                 and START <= f.decision_ms < END, "noncausal-feature")

    _require(not shortfalls(START, proposal.histories), "incomplete-grid")
    fresh = Account(START // DAY_MS, START)
    _require(type(proposal.opening) is tuple, "invalid-opening")
    for cell in proposal.opening:
        _require(type(cell) is tuple and len(cell) == 3 and type(cell[2]) is Account,
                 "invalid-opening")
        _require(not cell[2].occupied and cell[2] == fresh, "funding-not-reset")


@dataclass(frozen=True, slots=True)
class Attempt:
    number: int
    prior: str
    request_digest: str | None
    reason: str
    consumed: bool


class Trial:
    """Single-use, in-memory fault fixture. One instance models one sealed scope."""

    def __init__(self, known=()):
        _require(type(known) is tuple, "invalid-restriction")
        # Both instruments have a protected interval ending exactly at the chunk start.
        base = tuple(Restriction(s, "primary", "protected", FIRST - WEEK, FIRST) for s in SYMBOLS)
        self._restrictions = base + tuple(_restrict(r) for r in known)
        self._tip = digest((SEAL, self._restrictions))
        self._records = ()

    @property
    def records(self):
        return self._records

    @property
    def tip(self):
        return self._tip

    def attempt(self, proposal):
        """Consume on first success. Any failure closes the trial. No silent retries."""
        spent = bool(self._records and self._records[0].consumed)
        requested, accepted = None, False
        try:
            _require(type(proposal) is Proposal, "invalid-proposal")
            requested = digest(proposal)
            if spent:
                _require(proposal.c_hours == (3, 10, 14), "post-validation-window-search")
                _require(proposal.h_sign == 1, "post-validation-peer-search")
            _require(not self._records, "already-consumed" if spent else "quarantined")
            _preflight(proposal, self._restrictions)
            _require(requested == SEAL, "changed-seal")
        except InputError as error:
            reason = error.code
        except (AttributeError, TypeError, ValueError, RecursionError):
            reason = "invalid-proposal"
        else:
            spent, accepted, reason = True, True, "invented-only"
        row = Attempt(len(self._records) + 1, self._tip, requested, reason, spent)
        self._records += (row,)
        self._tip = digest(row)
        if not accepted:
            raise InputError(reason)
        return row
