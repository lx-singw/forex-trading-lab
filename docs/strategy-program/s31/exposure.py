"""S31. Reconcile S03 civil-label restrictions and invented calendar counterexamples."""

import csv
from datetime import datetime, timedelta
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import stat
from typing import NamedTuple


PINS = {
    "windows.csv": (8619, "1445085ab8e6e82122ff78eb1c470bd43d1e050530cd18a5386bb4e37e5a4451"),
    "publications.csv": (13583, "119ae911d2054d1db1e95dc23b0ee6d27a097b9e743dd2c35d852967f5bb0bfa"),
}
SYMBOLS = ("EURUSD", "GBPUSD")
USES = ("warmup", "development", "validation", "settlement")


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _registers():
    rows = []
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    folder = os.open(Path(__file__).absolute().parents[1] / "s03", flags | os.O_DIRECTORY)
    try:
        for name, (size, digest) in PINS.items():
            with os.fdopen(os.open(name, flags, dir_fd=folder), "rb") as file:
                info = os.fstat(file.fileno())
                _require(stat.S_ISREG(info.st_mode) and info.st_size == size and info.st_nlink == 1,
                         "unexpected S03 metadata file")
                data = file.read(size + 1)
            _require(sha256(data).hexdigest() == digest, "S03 exposure digest")
            rows.append(list(csv.DictReader(io.StringIO(data.decode("utf-8")))))
    finally:
        os.close(folder)
    return rows


def _label(value):
    if value == "":
        return None
    day = datetime.fromisoformat(value)
    _require(day.date().isoformat() == value, "civil label")
    return day


def _bands(windows, symbol):
    _require(symbol in SYMBOLS, "unknown instrument")
    bands = []
    prior = None
    for row in windows:
        if row["instrument"] != symbol:
            continue
        start = _label(row["start_label"])
        end = _label(row["until_label_exclusive"])
        _require(start == prior and (not bands or start is not None), "broken partition")
        _require(start is None or end is None or start < end, "empty band")
        _require(all(row[use] == "CLOSED" for use in USES), "unexpected permission")
        bands.append((start, end, row))
        prior = end
    _require(len(bands) == 17 and prior is None, "incomplete partition")
    return bands


def _overlap(start, end, lower, upper):
    return (lower is None or lower < end) and (upper is None or start < upper)


def _overlays(bands, symbol, groups):
    total = {"named": 0, "possible": 0}
    for lower, upper, row in bands:
        hits = {"named": [], "possible": []}
        for p in groups:
            if p["implication"] == "context" or p["precision"] == "unknown":
                continue
            start, end = _label(p["market_from"]), _label(p["market_until"])
            if not _overlap(start, end, lower, upper):
                continue
            market = p["instrument"]
            if market == symbol:
                hits["named"].append(p["id"])
            elif market in ("multi-market", "FX basket", "unspecified", symbol + " possible"):
                hits["possible"].append(p["id"])
        for key, ids in hits.items():
            _require("|".join(ids) == row[key], f"{symbol} {key} intersection")
            total[key] += len(ids)
    return total


def _blocked(windows, symbol, use, start, end, offsets, *, before=0, after=0):
    """Explain all blocks on an invented whole chunk. Margins and possible offsets use seconds."""
    _require(use in USES, "unknown purpose")
    _require(all(type(t) is datetime and t.tzinfo is None for t in (start, end))
             and start < end, "missing or invalid bounds")
    _require(type(offsets) is tuple and len(offsets) == 2
             and all(type(t) is int and abs(t) < 86400 for t in offsets)
             and offsets[0] <= offsets[1], "unresolved offset")
    _require(all(type(t) is int and t >= 0 for t in (before, after)), "invalid margin")
    # Conservative union across the stated range of source-minus-reference offsets.
    lower = start - timedelta(seconds=before + offsets[1])
    upper = end + timedelta(seconds=after - offsets[0])
    reasons = tuple(row["policy"] for a, b, row in _bands(windows, symbol)
                    if _overlap(lower, upper, a, b))
    _require(reasons and all(reasons), "no disposition")
    return reasons


class _Partition(NamedTuple):
    """Invented complete year indices, preceding week states and terminal event offsets."""

    years: tuple
    weeks: tuple
    histories_complete: bool
    last_entry: int
    cutoff: int
    expiry: int
    settlement: int
    finality: int
    read_end: int


def _calendar(development, validation):
    """Find structural failures only. A clean invented schedule conveys no authority."""
    issues = []
    for kind, minimum, p in (("development", 3, development), ("validation", 2, validation)):
        if (len(p.years) < minimum or any(type(y) is not int for y in p.years)
                or any(b != a + 1 for a, b in zip(p.years, p.years[1:]))):
            issues.append(kind + " years")
        # A shortened week contributes nothing. An unsupported week restarts history.
        count = 0
        for week in p.weeks:
            if week is True:
                count += 1
            elif week is not False:
                count = 0
        if count < 120 or p.histories_complete is not True:
            issues.append(kind + " history")
        if (any(type(t) is not int for t in p[3:]) or not p.last_entry < p.cutoff <= p.read_end
                or p.last_entry > min(p.expiry, p.settlement)
                or not max(p.expiry, p.settlement) <= p.finality < p.read_end):
            issues.append(kind + " terminal")
    if (development.years and validation.years and not any(i.endswith("years") for i in issues)
            and development.years[-1] >= validation.years[0]):
        issues.append("overlapping or reversed years")
    return issues


def _scenarios(windows):
    first = datetime(2026, 1, 1)
    last = datetime(2026, 10, 1)
    second = timedelta(seconds=1)
    chunks = (
        ("development", first, last, (0, 0), {}, ("UNASSIGNED",)),
        ("warmup", first, last, (0, 0), {"before": 1}, ("CONSUMED", "UNASSIGNED")),
        ("validation", first, last, (0, 7200), {}, ("CONSUMED", "UNASSIGNED")),
        ("settlement", first, last, (0, 0), {"after": 1}, ("UNASSIGNED", "QUARANTINE")),
        ("warmup", first - second, last + second, (0, 0), {},
         ("CONSUMED", "UNASSIGNED", "QUARANTINE")),
        ("settlement", last, datetime(2026, 11, 1), (-1, 0), {}, ("QUARANTINE", "RESERVED")),
    )
    for symbol in SYMBOLS:
        for use, a, b, offsets, margins, expected in chunks:
            _require(_blocked(windows, symbol, use, a, b, offsets, **margins) == expected,
                     "invented boundary")
    weeks = (True,) * 120
    dev = _Partition((1, 2, 3), weeks, True, 0, 1, 2, 3, 4, 5)
    val = dev._replace(years=(4, 5))
    calendars = (
        (dev, val, []),
        (dev._replace(years=(1, 2)), val, ["development years"]),
        (dev, val._replace(years=(4,)), ["validation years"]),
        (dev, val._replace(years=(3, 4)), ["overlapping or reversed years"]),
        (dev._replace(weeks=weeks[:-1]), val, ["development history"]),
        (dev, val._replace(weeks=weeks + (None,) + weeks[1:]), ["validation history"]),
        (dev._replace(histories_complete=False), val, ["development history"]),
        (dev._replace(finality=5), val, ["development terminal"]),
        (dev, val._replace(settlement=None), ["validation terminal"]),
    )
    for d, v, expected in calendars:
        _require(_calendar(d, v) == expected, "invented chronology")
    return len(chunks) * len(SYMBOLS) + len(calendars)


def check():
    windows, groups = _registers()
    _require(len(windows) == 34 and len(groups) == len({p["id"] for p in groups}) == 58,
             "register size or duplicate")
    unknown = 0
    for p in groups:
        a, b = _label(p["market_from"]), _label(p["market_until"])
        if p["precision"] == "unknown":
            _require(a is None and b is None, "ambiguous publication")
            unknown += 1
        else:
            _require(a and b and a < b, "publication bounds")
    _require(unknown == 23, "undated publication count")
    by_symbol = {s: _overlays(_bands(windows, s), s, groups) for s in SYMBOLS}
    return {
        "windows": len(windows), "closed_uses": len(windows) * len(USES),
        "publications": len(groups), "bounded": len(groups) - unknown, "unbounded": unknown,
        "named": sum(x["named"] for x in by_symbol.values()),
        "possible": sum(x["possible"] for x in by_symbol.values()),
        "by_symbol": by_symbol, "assigned": 0, "scenarios": _scenarios(windows),
    }


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True))
