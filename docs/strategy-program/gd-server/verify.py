"""Reproduce a dated overlap check and a bar ambiguity with no broker access."""

import csv
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
REVIEW_DAY = date(2026, 12, 22)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    require(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1,
            "unsafe-source")
    return path.read_bytes()


def release():
    require(sys.flags.isolated and sys.dont_write_bytecode, "use -I -B")
    files = (HERE / "README.md", HERE / "verify.py")
    index = "".join(f"{sha256(read(p)).hexdigest()}  {p.relative_to(HERE.parents[2])}\n"
                    for p in files)
    require(read(HERE / "GD-R3.sha256") == index.encode(), "review-index")
    windows = read(HERE.parent / "s03/windows.csv")
    require(sha256(windows).hexdigest() ==
            "1445085ab8e6e82122ff78eb1c470bd43d1e050530cd18a5386bb4e37e5a4451",
            "window-register")
    return list(csv.DictReader(windows.decode().splitlines(), strict=True))


def check_bounds(rows, symbol):
    """Civil labels only. Include the review day in a possible sync through today."""
    bands = [r for r in rows if r["instrument"] == symbol]
    require(len(bands) == 17 and all(r[k] == "CLOSED" for r in bands
            for k in ("warmup", "development", "validation", "settlement")), "uses")
    reserved, = (r for r in bands if r["policy"] == "RESERVED")
    first = date.fromisoformat(reserved["start_label"])
    end = date.fromisoformat(reserved["until_label_exclusive"])
    require(first <= REVIEW_DAY < end, "review-outside-reservation")
    # Even if a one-day response were confined to a development-only label,
    # possible background work from that same start extends into the reservation.
    examples = [date.fromisoformat(r["start_label"]) for r in bands
                if r["policy"] == "DEVELOPMENT_ONLY"]
    require(len(examples) == 2, "development-bands")
    for start in examples:
        one_day = start + timedelta(days=1)
        sync_end = REVIEW_DAY + timedelta(days=1)
        require(start < one_day <= first, "example-overlap")
        require(max(start, first) < min(sync_end, end), "missed-sync-overlap")
    return len(examples)


def ambiguity():
    # Invented bid events and a constant one-point spread. Count every update.
    def summary(bids):
        return (bids[0], max(bids), min(bids), bids[-1], len(bids), 1,
                (bids[-1], bids[-1] + 1))

    def first_touch(bids):
        for bid in bids:
            if bid <= 98:
                return "stop"
            if bid >= 102:
                return "target"
        return "neither"

    a, b = (100, 102, 98, 101), (100, 98, 102, 101)
    require(summary(a) == summary(b), "different-candles")
    touches = first_touch(a), first_touch(b)
    require(touches == ("target", "stop"), "unexpected-order")
    return touches


if __name__ == "__main__":
    require(len(sys.argv) == 1, "no-inputs")
    rows = release()
    examples = {s: check_bounds(rows, s) for s in ("EURUSD", "GBPUSD")}
    print(json.dumps(dict(possible_overlaps=examples, invented_first_touch=ambiguity(),
                          server_transfer="UNTESTED", remote_depth="UNKNOWN"), sort_keys=True))
