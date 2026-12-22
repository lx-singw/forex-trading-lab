"""Invented capacity boundaries. No history reader, selection or release mode."""

from dataclasses import replace
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]


def _require(ok, code):
    if not ok:
        raise ValueError(code)


def _verify():
    pins = {"src/forex_demo_lab/__init__.py":
            "5161ea257431a0b75b09e6c76721a27dbe02a2d740ab06d1164a80321bdfbff2"}
    for n, digest in (("05", "1a7c119b30fe27a74e729a74a07e88bce5743431ac53f9662cac7fd5a6c62ba7"),
                      ("06", "3471ece1d19f4f9355cd70566dd962a359926708d6e6180e3c1cf06783c808a1")):
        index = ROOT / f"docs/strategy-program/s{n}/S{n}.sha256"
        _require(index.resolve() == index and index.is_file(), "manifest-path")
        raw = index.read_bytes()
        _require(sha256(raw).hexdigest() == digest, "manifest-revision")
        for line in raw.decode().splitlines():
            stamp, key = line.split("  ")
            if key.startswith("src/forex_demo_lab/program23/"):
                pins[key] = stamp
    for name, stamp in pins.items():
        p = ROOT / name
        _require(p.resolve() == p and p.is_file() and sha256(p.read_bytes()).hexdigest() == stamp,
                 "package-revision")


def check():
    _verify()
    sys.path.insert(0, str(ROOT / "src"))
    try:
        from forex_demo_lab.program23 import InputError, Quote, Sequencer
        from forex_demo_lab.program23.civil import sessions
        from forex_demo_lab.program23.grids import build_grids
    finally:
        sys.path.pop(0)

    def reject(code, fn, *args):
        try:
            fn(*args)
        except InputError as e:
            _require(e.code == code, "unexpected-" + e.code)
            return
        raise ValueError("failed-to-reject-" + code)

    days = sessions(date(2001, 1, 1), 205)  # abstract Mondays, no holiday claims
    first = days[0]

    def grid(span, frame):
        return build_grids(span, (frame,), first.start_ms - 1, ())[0]

    _require(len(grid(days[:1024], "D1")) == 1024, "session-boundary")
    reject("invalid-calendar", grid, days, "D1")

    def sparse(delta):
        offset = delta * 86_400_000
        return first, replace(first, day=first.day + timedelta(days=delta),
                              start_ms=first.start_ms + offset, end_ms=first.end_ms + offset)

    _require(len(grid(sparse(1499), "H1")) == 48, "elapsed-boundary")
    reject("calendar-limit", grid, sparse(1500), "H1")

    def five(count):
        last = replace(days[28], end_ms=days[28].start_ms + count * 300_000, regular=False)
        return (*days[:28], last)

    _require(len(grid(five(128), "M5")) == 8192, "grid-boundary")
    reject("grid-limit", grid, five(129), "M5")

    missing = {}
    for minute in (0, 5, 30):
        week = (replace(first, start_ms=first.start_ms + minute * 60_000), *days[1:5])
        for frame in ("D1", "W1", "TM_W1"):
            if minute:
                reject("invalid-venue-day", grid, week, frame)
            else:
                _require(all(not b.exclusion for b in grid(week, frame)), "normal-week")
        loss = 1440 - len(grid(week, "M5"))
        _require(loss == minute // 5, "five-minute-loss")
        _require(grid(week, "H1")[0].exclusion == ("partial" if minute else ""), "opening-hour")
        missing[f"17:{minute:02}"] = loss

    seq = Sequencer(symbols=("EURUSD", "GBPUSD"))
    for n in range(1, 4098):
        event = Quote(symbol="EURUSD" if n % 2 else "GBPUSD", seq=(n+1)//2, order=n,
                      source_ms=n*1000, receipt_ms=n*1000+1, bid=100000+n, ask=100010+n)
        if n <= 4096:
            _require(seq.push(event) is not None, "missing-delivery")
        else:
            reject("event-budget", seq.push, event)
    _require(seq.halted and seq.count == 4096, "event-boundary")
    seconds = (120 + 157) * 5 * 24 * 3600
    return {"sessions": 1024, "elapsed_days": 1500, "aligned_m5": 8192,
            "joint_events": seq.count, "lost_opening_m5": missing,
            "illustration_1hz": {"paired_records": 2 * seconds, "bytes_at_64": 128 * seconds,
                                 "cell_visits": (84 + 2) * seconds}}


if __name__ == "__main__":
    _require(sys.flags.isolated and sys.dont_write_bytecode and len(sys.argv) == 1,
             "expected-isolated-no-arguments")
    print(json.dumps(check(), sort_keys=True))
