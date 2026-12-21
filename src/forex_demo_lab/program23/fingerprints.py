"""Deterministic S05 digests. Never serialize object representations or Python hashes."""

from dataclasses import fields
from hashlib import sha256
import json

from .events import Clock, Event, InputError, Quote, Watermark

SCHEMA = "P23-S05/v1"


def _digest(domain: str, value: object) -> str:
    # Callers supply only validated ASCII keys, integers, booleans, text and arrays.
    payload = json.dumps([SCHEMA, domain, value], sort_keys=True, ensure_ascii=True,
                         separators=(",", ":"), allow_nan=False)
    return sha256(payload.encode("ascii")).hexdigest()


def _snapshot(event: Event) -> Event:
    """Revalidate even a frozen object and retain no caller-owned state."""
    cls = type(event)
    if cls is not Quote and cls is not Watermark and cls is not Clock:
        raise InputError("invalid-record")
    try:
        return cls(**{f.name: getattr(event, f.name) for f in fields(cls)})
    except AttributeError:
        raise InputError("invalid-record") from None


def _event_digest(event: Event) -> str:
    data = {f.name: getattr(event, f.name) for f in fields(event)}
    return _digest("event", [type(event).__name__, data])


def event_digest(event: Event) -> str:
    """Fingerprint one original delivery, including flags, clock bounds and order."""
    return _event_digest(_snapshot(event))


def input_digest(events: tuple[Event, ...]) -> str:
    """Commit to the supplied tape, including any redeliveries, outside the cursor."""
    if type(events) is not tuple:
        raise InputError("invalid-tape")
    return _digest("input", [event_digest(event) for event in events])
