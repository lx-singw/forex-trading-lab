"""Rebuild the invented S11 gate from pinned code, original cases and raw quotes."""

import ast
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S01 = "e97a5089871582aecc4fe80cb5c6e443b1cafa07480ef49535fc5e26312b3e2c"
S10 = "f6cee5e521447f4a27587d56ddcd7078a9a9e93e0a58c39427656ea0e5eda2f6"
MODULES = ("jea_zones", "jea_a", "pilot", "pilot_replay")
SOURCE = "src/forex_demo_lab/program23/"
PREFIX = "program23.test_s11_"
TESTS = {"zones": 8, "context": 7, "direct": 10, "matrix": 9}


def check(ok, reason):
    if not ok:
        raise SystemExit("S11 verification failed: " + reason)


def pinned(path, expected):
    raw = path.read_bytes()
    check(path.resolve() == path and sha256(raw).hexdigest() == expected, "changed " + path.name)
    return raw


def release():
    prior = HERE.parent / "s10"
    for row in pinned(prior / "S10.sha256", S10).decode().splitlines():
        stamp, path = row.split("  ")
        pinned(ROOT / path, stamp)
    s10 = runpy.run_path(str(prior / "verify.py"))
    flatten = s10["release"]()
    expected = {SOURCE + name + ".py" for name in MODULES}
    expected.update("tests/program23/test_s11_" + name + ".py" for name in TESTS)
    expected.add("tests/program23/jea_tapes.py")
    expected.update("docs/strategy-program/s11/" + name for name in
                    ("CONTRACT.md", "G2.md", "cells.csv", "coverage.csv", "verify.py"))
    check(s10["inventory"](HERE / "S11.sha256") == expected, "inventory")
    source = pinned(HERE.parent / "s01/sources.sha256", S01)
    pins = {path: stamp for stamp, path in
            (row.split("  ") for row in source.decode().splitlines())}
    for name in ("RULES", "EXECUTION", "strategies/A", "VERIFICATION", "STUDY"):
        path = "docs/jeafx/" + name + ".md"
        pinned(ROOT / path, pins[path])

    deps = {*MODULES, "balances", "bars", "chart", "checkpoint", "civil", "control_replay",
            "controls", "cutoffs", "events", "evidence", "fingerprints", "funding", "intents",
            "journal", "native_hour", "pivots", "reconciliation", "sequence", "simulation", "sizing"}
    for name in MODULES:
        tree = ast.parse((ROOT / SOURCE / (name + ".py")).read_bytes())
        allowed = {"dataclasses", "fractions"}
        if name == "pilot_replay":
            allowed.update({"pathlib", "sqlite3"})
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level:
                imported = [node.module] if node.module else [n.name for n in node.names]
                check(node.level == 1 and set(imported) <= deps, "unexpected runtime module")
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                imported = {node.module} if isinstance(node, ast.ImportFrom) else {a.name for a in node.names}
                check(imported <= allowed, "unexpected library")
            elif isinstance(node, ast.Call):
                target = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
                check(target not in {"open", "exec", "eval", "order_send", "__import__", "connect",
                                     "system", "popen", "load_extension"}, "unexpected capability")
    return flatten


def records(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, strict=True))


def coverage(names):
    cases = [r for file in ("entries.csv", "shared.csv")
             for r in records(HERE.parent / "s04" / file) if r["sprint"] == "S11"]
    obligations = [(f"{r['case']}/{n:02}", label) for r in cases
                   for n, label in enumerate(r["variants"].split("|"), 1)]
    mapped = records(HERE / "coverage.csv")
    check(len(cases) == len({r["case"] for r in cases}) == 13 and len(obligations) == 41
          and all(r["check"] == "test" for r in cases), "S04 scope")
    check([(r["variant"], r["obligation"]) for r in mapped] == obligations, "S04 coverage")
    for r in mapped:
        case = r["variant"].split("/")[1].lower()
        check(PREFIX + r["test"] in names and ".test_" + case + "_" in r["test"],
              "unverified " + case)


def main():
    check(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    check(sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1", "unreviewed environment")
    flatten = release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    from forex_demo_lab.program23.pilot_replay import REVISION
    from program23 import native_reference
    check(REVISION == ("P23-S11/invented/v1", "P23-G0.1", S10), "replay version")
    native_reference.verify()
    # Reproduce the committed native references independently before comparing cells.
    names = set()
    for suite_name, count in [("program23.test_s10_native", 9),
                              *((PREFIX + name, n) for name, n in TESTS.items())]:
        suite = unittest.defaultTestLoader.loadTestsFromName(suite_name)
        tests = set(flatten(suite))
        result = unittest.TextTestRunner().run(suite)
        check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
              and result.testsRun == len(tests) == count, suite_name)
        names.update(tests)
    coverage(names)
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    for r in records(HERE / "cells.csv"):
        print(r["policy"], r["profile"], "invented daily equity USD", r["wed"], r["thu"], r["fri"])
    print("S11 passed. 34 checks plus 9 native checks. 13 cases, 41 variants, six reopened cells.")


if __name__ == "__main__":
    main()
