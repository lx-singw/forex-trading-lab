"""One-way, exact encoding for S09 checkpoints. No persisted object is loaded."""

from dataclasses import fields, is_dataclass
from datetime import date
from fractions import Fraction
from hashlib import sha256
import json

from .chart import Chart
from .events import EventKey, InputError
from .funding import Book
from .sequence import Sequencer
from .simulation import Simulator


def _json(value) -> bytes:
    return json.dumps(value, ensure_ascii=True, allow_nan=False,
                      separators=(",", ":"), sort_keys=True).encode("ascii")


def _value(obj):
    cls = type(obj)
    if obj is None or cls in (bool, int, str):
        return obj
    if cls is Fraction:
        return ["ratio", obj.numerator, obj.denominator]
    if cls is date:
        return ["date", obj.isoformat()]
    if cls in (tuple, list, EventKey):
        return [cls.__name__, [_value(v) for v in obj]]
    if cls is set:
        return ["set", sorted(map(_value, obj), key=_json)]
    if cls is dict:
        items = ([_value(k), _value(v)] for k, v in obj.items())
        return ["map", sorted(items, key=lambda item: _json(item[0]))]
    name = cls.__module__ + "." + cls.__qualname__
    if cls in (Simulator, Book, Chart, Sequencer):
        # Include both private cursors, mutable histories, due indices and
        # consumed identities. A new field changes the checkpoint automatically.
        return [name, {k: _value(v) for k, v in vars(obj).items()}]
    if is_dataclass(obj) and cls.__module__.startswith(__package__ + "."):
        return [name, {f.name: _value(getattr(obj, f.name)) for f in fields(obj)}]
    raise InputError("unsupported-checkpoint-value")


def encode(value) -> bytes:
    return _json(_value(value))


def digest(value) -> str:
    return sha256(encode(value)).hexdigest()
