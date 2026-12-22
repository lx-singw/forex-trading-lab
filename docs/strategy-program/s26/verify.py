"""P23-S26. Read pinned declarations and run invented component checks only."""

from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S01 = "6f22ffdb8ff08b1cd4d6eb79ddbcea50b01dd61d55ee3fe0ebb67aa87af4ac05"
S03 = "a56eccd62106f128d559616faa32ef0884eda60ee556a0c4d152a988b9c9ac41"
S25 = "28cfe0eddd8915ec1614b28a318cefd0498326e0418793e9ea91b854794b45cd"
BASE = "343f1a0ba6d7b2fafca901af1c6067751e9ae99a"
PREFIX = "program23.test_s26_"
TESTS = {"daily": 9, "elliott": 10, "lines": 10, "boundaries": 6}
CELLS = ("dev_base", "dev_adverse", "val_base", "val_adverse")


def check(ok, reason):
    if not ok:
        raise SystemExit("S26 verification failed: " + reason)


def read(path):
    check(path.is_file() and path.resolve() == path, "missing or redirected " + str(path))
    return path.read_bytes()


def inventory(file, root, expected=None):
    raw = read(file)
    check(expected is None or sha256(raw).hexdigest() == expected, "manifest " + file.name)
    names = set()
    for line in raw.decode().splitlines():
        stamp, name = line.split("  ")
        path = root / name
        check(name not in names and path.is_relative_to(root) and
              sha256(read(path)).hexdigest() == stamp, "changed or duplicate " + name)
        names.add(name)
    return names


def release():
    prior = HERE.parent / "s25"
    inventory(prior / "S25.sha256", ROOT, S25)
    runpy.run_path(str(prior / "verify.py"))["release"]()
    desk = HERE.parent / "s03"
    inventory(desk / "S03.sha256", desk, S03)
    registers = ("controls.csv", "exclusions.csv", "participants.csv", "questions.csv", "sources.sha256")
    check(sha256(b"".join(read(HERE.parent / "s01" / name) for name in registers)).hexdigest()
          == S01, "changed S01 inventory")
    expected = {"tests/program23/test_s26_" + name + ".py" for name in TESTS}
    expected.add("tests/program23/conditional_reference.py")
    expected.update("docs/strategy-program/s26/" + name for name in
                    ("ARCHIVE.md", "REVIEW.md", "archive.csv", "coverage.csv", "sources.sha256", "verify.py"))
    check(inventory(HERE / "S26.sha256", ROOT) == expected, "release inventory")


def records(path):
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, strict=True))
    check(rows and all(None not in r and None not in r.values() for r in rows), path.name)
    return rows


def sources():
    from program23 import conditional_reference as ref

    pins = dict(reversed(line.split("  ")) for line in
                read(HERE.parent / "s01/sources.sha256").decode().splitlines())
    check(ref.BASE == BASE and len(pins) == 138 and len(ref.PINS) == 47
          and len(read(ref.MANIFEST).splitlines()) == len(ref.PINS), "definition inventory")
    rows = records(HERE / "archive.csv")
    check(all(p in pins for r in rows for p in r["source_paths"].split("|")), "unknown S01 path")
    primary = {p for r in rows if r["role"] == "optional" for p in r["source_paths"].split("|")}
    check(len(primary) == 19 and primary <= ref.PINS.keys(), "unbound optional definition")
    shared = pins.keys() & ref.PINS.keys()
    check(len(shared) == 20 and all(pins[p] == ref.PINS[p] for p in shared), "changed source")
    for path in ref.PINS:
        ref.source(path)  # compares the actual committed blob before any projections
    print("47 frozen metadata and definition bindings checked.")


def archive():
    """Join decisions by canonical ID, keeping aliases and prior exclusions out of cell counts."""
    candidates = records(HERE.parent / "s01/participants.csv")
    controls = records(HERE.parent / "s01/controls.csv")
    prior = records(HERE.parent / "s01/exclusions.csv")
    entries = records(HERE.parent / "s04/entries.csv")
    sprints = {r["scope"]: r["sprint"] for r in entries}
    check({r["id"] for r in candidates} == sprints.keys() and len(sprints) == 23
          and all(sprints[r["scope"]] == r["sprint"] for r in entries), "candidate receipts")
    review = []
    for row in candidates + controls:
        key = row["id"]
        group = row.get("kind", "candidate")
        if group == "candidate":
            sprint = sprints[key]
        elif group == "matched":
            sprint = sprints[row["parent"]]
        elif group == "optional":
            sprint = "S26"
        else:
            sprint = "S10" if key in ("C00", "CASH") else "S25"
        aliases = [row.get("source_label", ""), *row.get("aliases", "").split("|")]
        review.append(dict(id=key, role="incumbent" if group == "core" else group,
                           subject=row.get("title", row.get("definition")),
                           family=row.get("family", ""), parent=row.get("parent", ""),
                           aliases="|".join(a for a in aliases if a and a != key),
                           receipt=sprint, status="WITHHELD" if group == "optional" else "BLOCKED",
                           core_slots="0" if group == "optional" else "4",
                           optional_slots="4" if group == "optional" else "0",
                           source_paths=row.get("chapter", row.get("source_paths"))))
    for n, row in enumerate(prior, 1):
        review.append(dict(id=f"ARC-{n:02}", role="archive", subject=row["scope"], family="",
                           parent="", aliases="", receipt="S01", status=row["disposition"].upper(),
                           core_slots="0", optional_slots="0", source_paths=row["source_paths"]))
    return review


def inventory_checks(rows):
    check(rows == archive(), "missing or changed archive entry")
    check(len({r["id"] for r in rows}) == len(rows) == 67, "archive identities")
    check(Counter(r["role"] for r in rows) == {"candidate": 23, "incumbent": 12, "matched": 7,
                                               "optional": 10, "archive": 15}, "policy roles")
    check(Counter(r["status"] for r in rows) == {"BLOCKED": 42, "WITHHELD": 10, "PARKED": 5,
                                                 "DUPLICATE": 5, "EXCLUDED": 4, "ALIAS": 1},
          "archive statuses")
    names = {}
    for row in rows:
        if row["role"] == "archive":
            continue
        for name in (row["id"], *filter(None, row["aliases"].split("|"))):
            check(name not in names, "ambiguous alias " + name)
            names[name] = row["id"]
        check((HERE.parent / row["receipt"].lower() / "README.md").is_file(), "receipt")
    check(len(names) == 74 and names["B50"] == "TM-B50"
          and names["ICT-B50"] == names["B50-ICT"] == "ICT-B50-ICT"
          and "TRL_BRK3_DLY" not in names, "name resolution")
    check([sum(int(row[k]) for row in rows) for k in ("core_slots", "optional_slots")] == [168, 40],
          "slot budget")
    questions = records(HERE.parent / "s01/questions.csv")
    core = {r["id"] for r in rows if r["status"] == "BLOCKED"}
    check(len({q["id"] for q in questions}) == len(questions) == 57 and
          all({q["candidate"], q["reference"]} <= core for q in questions), "question membership")
    return [r["id"] for r in rows if r["role"] == "optional"]


def availability():
    desk = HERE.parent / "s03"
    routes, windows = records(desk / "sources.csv"), records(desk / "windows.csv")
    pubs = records(desk / "publications.csv")
    check(len({r["id"] for r in routes}) == len(routes) == 84
          and all(r["interval"] == "UNASSIGNED" and r["use"] == "desk_review" for r in routes),
          "changed route status")
    for symbol, insufficient in (("EURUSD", 13), ("GBPUSD", 0)):
        check(Counter(r["disposition"] for r in routes if r["instrument"] == symbol)
              == Counter(BLOCKED=34-insufficient, INSUFFICIENT=insufficient, PARKED=8),
              "changed source coverage " + symbol)
    check(len(windows) == 34 and all(w[k] == "CLOSED" for w in windows
          for k in ("warmup", "development", "validation", "settlement")), "window opened")
    check(len(pubs) == 58 and sum(not p["market_from"] for p in pubs) == 23, "exposure inventory")
    print("84 route records, 34 closed intervals and 58 publication groups retained.")


def coverage(keys, names):
    s02 = {r["id"]: r for r in records(HERE.parent / "s02/adaptations.csv")}
    s03 = {r["id"]: r for r in records(HERE.parent / "s03/coverage.csv")}
    rows = records(HERE / "coverage.csv")
    check([r["id"] for r in rows] == keys == [k for k in s02 if s02[k]["scope"] == "withheld"]
          == [k for k in s03 if s03[k]["scope"] == "withheld"], "wider membership")
    check(all(r["status"] == s03[r["id"]][k] for r in records(HERE / "archive.csv")
              if r["role"] != "archive" for k in CELLS), "historical budget")
    for row in rows:
        key = row["id"]
        prior = s03[key]
        line = key.startswith("TRL_")
        required = set(prior["grids"].split())
        if line:
            required.add("H1")  # synchronized Q midpoint construction
        if key == "TRL_FXR_M":
            required.add("D1")  # LevelFinder consumes published daily extremes
        check(row["s03_grids"] == prior["grids"] and set(row["dependencies"].split()) == required
              and row["basis"] == prior["basis"] == "midpoint"
              and row["clock"] == prior["clock"] == "venue" and "253" in row["history"],
              "calendar dependencies " + key)
        check(s02[key]["rules"] == "defer" and row["parity"] == "COMPONENT_ONLY"
              and row["owner"] == "P" and row["development_gate"] == "GD_PENDING"
              and row["opportunity_gate"] == ("UNAVAILABLE" if line else "N/A")
              and all(row[k] == prior[k] == "WITHHELD" for k in CELLS), "admission " + key)
        check(all(row.values()) and row["evidence"] != row["boundary"] and
              all(PREFIX + row[k] in names for k in ("evidence", "boundary")), "proof " + key)


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def checks():
    names = set()
    for module, count in TESTS.items():
        suite = unittest.defaultTestLoader.loadTestsFromName(PREFIX + module)
        ids = {t.id() for t in flatten(suite)}
        result = unittest.TestResult()
        suite.run(result)
        for test, trace in result.errors + result.failures:
            print(test.id(), trace, file=sys.stderr)
        check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
              and result.testsRun == len(ids) == count and not names & ids, module + " checks")
        names.update(ids)
        print(module, count, "passed", flush=True)
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    return names


def main():
    check(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    check(sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1", "unreviewed environment")
    release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    keys = inventory_checks(records(HERE / "archive.csv"))
    availability()
    sources()
    names = checks()
    coverage(keys, names)
    print("S26 passed.", len(names), "tests. 52 policy identities, 15 archive decisions.")
    print("All ten conditional references withheld. No historical admission or result.")


if __name__ == "__main__":
    main()
