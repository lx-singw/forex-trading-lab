"""S05 admission. No file, stream, callback or arbitrary configuration at the boundary."""

from dataclasses import dataclass
from enum import StrEnum

from .events import Clock, Event, InputError, Quote, Watermark
from .fingerprints import _digest, input_digest
from .sequence import Sequencer


class RunMode(StrEnum):
    INVENTED = "invented"
    METADATA_REVIEW = "metadata-review"
    DEVELOPMENT_COUNT = "development-count"
    DEVELOPMENT_PERFORMANCE = "development-performance"
    SEALED_VALIDATION = "sealed-validation"
    REPORT_ONLY = "report-only"


@dataclass(frozen=True, slots=True, kw_only=True, repr=False)
class Manifest:
    mode: RunMode
    source: str
    revision: int
    config_digest: str
    input_digest: str


@dataclass(frozen=True, slots=True)
class Receipt:
    mode: RunMode
    count: int
    redeliveries: int
    final_before_ms: int
    config_digest: str
    input_digest: str
    prefix_digest: str
    run_digest: str


_SOURCE = "p23-invented-pair"
_REVISION = 1
_SYMBOLS = ("EURUSD", "GBPUSD")
_CUTOFFS = (1000, 3000)
_DELIVERIES = 10
_UNIQUE = 9
# Pin the authorized metadata and the complete delivered tape independently.
_CONFIG = "8af9f025b9ef92a0eb7971733250744deef12d0760d9d741e635f085e11c14a6"
_INPUT = "a02902523619965759340f692c4aefccd6bf4f09f1f60fbd70d36c7f89c6b933"


def _config_digest() -> str:
    return _digest("config", {
        "purpose": "P23-S05-sequencing", "mode": RunMode.INVENTED.value,
        "definitions": "P23-G0.1",
        "g0": "3a46a472d9681ff1a609df963869994fd949160777806d5d7a52ab9be92f9f97",
        "source": _SOURCE, "revision": _REVISION, "symbols": _SYMBOLS,
        "segment": 1, "time": "synthetic-utc-ms", "point": "0.00001",
        "due": _CUTOFFS, "deliveries": _DELIVERIES, "unique": _UNIQUE,
        "partitions": (), "participants": (), "outputs": ("receipt",),
    })


def manifest() -> Manifest:
    """Return a fresh immutable copy of the only admitted request."""
    return Manifest(mode=RunMode.INVENTED, source=_SOURCE, revision=_REVISION,
                    config_digest=_CONFIG, input_digest=_INPUT)


def _admit(request: Manifest) -> None:
    if type(request) is not Manifest:
        raise InputError("invalid-manifest")
    try:
        if request.mode is not RunMode.INVENTED:
            raise InputError("disabled-mode")
        if (type(request.source) is not str or request.source != _SOURCE
                or type(request.revision) is not int or request.revision != _REVISION):
            raise InputError("unapproved-source")
        if (type(request.config_digest) is not str or request.config_digest != _CONFIG
                or _config_digest() != _CONFIG):
            raise InputError("config-mismatch")
        if type(request.input_digest) is not str or request.input_digest != _INPUT:
            raise InputError("input-mismatch")
    except AttributeError:
        raise InputError("invalid-manifest") from None


def _load() -> tuple[Event, ...]:
    """A hand-authored inventory. Called only after the complete request passes."""
    first = Quote(seq=1, order=1, source_ms=5, receipt_ms=8, bid=111100, ask=111110)
    return (
        first,
        Quote(seq=1, order=2, symbol="GBPUSD", source_ms=5, receipt_ms=8, bid=125000, ask=125012),
        first,
        Clock(seq=1, order=3, receipt_ms=1000),
        Watermark(seq=2, order=4, until_ms=1000, receipt_ms=1003),
        Quote(seq=2, order=5, symbol="GBPUSD", source_ms=999, receipt_ms=1004,
              bid=125000, ask=125014, bid_updated=False),
        Watermark(seq=3, order=6, symbol="GBPUSD", until_ms=1000, receipt_ms=1004),
        Quote(seq=3, order=7, source_ms=1000, receipt_ms=1004, bid=111101, ask=111111),
        Watermark(seq=4, order=8, symbol="GBPUSD", until_ms=3000, receipt_ms=3000),
        Watermark(seq=4, order=9, until_ms=3000, receipt_ms=3002),
    )


def replay(request: Manifest) -> Receipt:
    """Return a receipt only after complete, authorized, deterministic sequencing."""
    _admit(request)
    tape = _load()
    if type(tape) is not tuple or len(tape) != _DELIVERIES or input_digest(tape) != _INPUT:
        raise InputError("tape-mismatch")

    cursor = Sequencer(symbols=_SYMBOLS, revision=_REVISION, deadlines_ms=_CUTOFFS,
                       max_events=_UNIQUE)
    for event in tape:
        cursor.push(event)
    end = cursor.final_before_ms
    if cursor.count != _UNIQUE or end != _CUTOFFS[-1]:
        raise InputError("incomplete-replay")
    result = _digest("receipt", [_CONFIG, _INPUT, cursor.prefix_digest, cursor.count, end])
    return Receipt(RunMode.INVENTED, cursor.count, len(tape) - cursor.count, end,
                   _CONFIG, _INPUT, cursor.prefix_digest, result)
