"""Offline audit of the P23-S03 desk records and invented metadata checks."""

from collections import Counter
import csv
from datetime import date
import hashlib
import io
import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = "4d29b44171d281dac3d1266d31a1219faa32d571"
SYMBOLS = ("EURUSD", "GBPUSD")
USES = ("warmup", "development", "validation", "settlement")
CELLS = ("dev_base", "dev_adverse", "val_base", "val_adverse")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", *args], cwd=HERE.parents[2],
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )


def read(name, fields=("id",)):
    with (HERE / (name + ".csv")).open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f, strict=True))
    check(all(None not in r and None not in r.values() for r in rows), name)
    keys = {tuple(r[k] for k in fields) for r in rows}
    check(len(keys) == len(rows) > 0, f"duplicate key or empty {name}")
    return rows


def availability(rows):
    check(len(rows) == 84, "source dimensions")
    for symbol, expected in zip(SYMBOLS, [(21, 13, 8), (34, 0, 8)]):
        subset = [r for r in rows if r["instrument"] == symbol]
        stats = Counter(r["disposition"] for r in subset)
        check(stats == Counter(dict(zip(("BLOCKED", "INSUFFICIENT", "PARKED"), expected))),
              f"source status {symbol}")
    for index in range(1, 43):
        pair = [r for r in rows if r["id"].startswith(f"S{index:02}-")]
        check(len(pair) == 2 and {r["instrument"] for r in pair} == set(SYMBOLS)
              and len({r["route"] for r in pair}) == 1, f"source pair {index}")
    for r in rows:
        revision = "1.0.1" if r["id"] == "S15-EUR" else "UNVERIFIED"
        check(all(r.values()) and r["interval"] == "UNASSIGNED" and
              r["use"] == "desk_review" and r["revision"] == revision, r["id"])


def exposure(windows, pubs):
    check(len(pubs) == 58 and sum(r["precision"] == "unknown" for r in pubs) == 23,
          "publication count")
    check({tag for r in pubs for tag in r["collections"].split("|")} ==
          {"CL", "JEA", "IE", "TM", "ICT"}, "collections")
    for entry in pubs:
        a, b = entry["market_from"], entry["market_until"]
        if entry["precision"] == "unknown":
            check(not a and not b, entry["id"])
        else:
            check(date.fromisoformat(a) < date.fromisoformat(b), entry["id"])
    check(len(windows) == 34, "window count")
    for symbol in SYMBOLS:
        subset = [r for r in windows if r["instrument"] == symbol]
        check(len(subset) == 17 and not subset[0]["start_label"]
              and not subset[-1]["until_label_exclusive"], symbol)
        for left, right in zip(subset, subset[1:]):
            check(left["until_label_exclusive"] == right["start_label"] != "",
                  f"gap or overlap {symbol}")
        for row in subset:
            a = date.fromisoformat(row["start_label"]) if row["start_label"] else date.min
            end = row["until_label_exclusive"]
            b = date.fromisoformat(end) if end else date.max
            check(a < b and all(row[u] == "CLOSED" for u in USES), f"window {symbol} {a}")
            for field, scope in (("named", {symbol}), ("possible", {symbol + " possible",
                                   "multi-market", "FX basket", "unspecified"})):
                hits = [r["id"] for r in pubs if r["instrument"] in scope
                        and r["implication"] != "context" and r["market_from"]
                        and date.fromisoformat(r["market_from"]) < b
                        and a < date.fromisoformat(r["market_until"])]
                check(row[field] == "|".join(hits), f"{symbol} {a} {field} exposure join")


def accounts(rows):
    raw = git("cat-file", "blob", BASE + ":docs/strategy-program/s02/adaptations.csv")
    original = {r["id"]: r for r in csv.DictReader(io.StringIO(raw.decode()))}
    check(len(rows) == len(original) == 52, "policy count")
    check({r["id"] for r in rows if r["direct_peer"]} == {"ICT-H"}, "peer count")
    totals = Counter()
    for row in rows:
        key = row["id"]
        check(row["scope"] == original[key]["scope"] and row["instrument"] == "EURUSD", key)
        check(row["direct_peer"] == ("GBPUSD" if key == "ICT-H" else ""), key)
        check(all(row[k] for k in ("basis", "grids", "clock", "local_history", "timing", "exit")), key)
        status = "WITHHELD" if row["scope"] == "withheld" else "BLOCKED"
        for cell in CELLS:
            check(row[cell] == status, f"{key} {cell}")
            totals[status] += 1
    check(totals == {"BLOCKED": 168, "WITHHELD": 40}, "cell counts")


def main():
    names = {"coverage.csv", "windows.csv", "sources.csv", "publications.csv", "SOURCES.md",
             "PUBLICATIONS.md", "ELIGIBILITY.md", "screen.py", "verify.py"}
    for line in (HERE / "S03.sha256").read_text(encoding="utf8").splitlines():
        expected, name = line.split("  ")
        check(name in names, name)
        names.remove(name)
        path = HERE / name
        check(not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest() == expected,
              f"reviewed bytes changed: {name}")
    check(not names, "incomplete S03 manifest")
    sources, pubs = read("sources"), read("publications")
    windows = read("windows", ("instrument", "start_label"))
    refs = {ref for row in sources + windows for ref in row["evidence"].split("|")}
    refs.update(r["source_path"] for r in pubs)
    check(all(ref.startswith("docs/") and ref.endswith(".md") and ".." not in ref
              for ref in refs), "non-document reference")
    available = git("ls-tree", "-r", "--name-only", BASE, "--", *sorted(refs))
    check(set(available.decode().splitlines()) == refs, "missing committed documentation")
    availability(sources)
    exposure(windows, pubs)
    accounts(read("coverage"))
    print(f"{len(refs)} committed references, 84 source records, 58 publication groups, 34 windows.")
    print("G0 ledger reconciled. 168 blocked core cells, 40 withheld, zero approved reads.")
    demo = runpy.run_path(str(HERE / "screen.py"))
    print("Invented descriptions checked:", demo["demonstrate"](windows))
    print("Synthetic weekly adjacency checks:", demo["check_calendar"]())


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, csv.Error, subprocess.CalledProcessError) as exc:
        sys.exit(f"S03 check failed: {exc}")
