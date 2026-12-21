"""Verify frozen controls first, then common adaptations and durable checkpoints."""

import ast
import csv
from dataclasses import astuple
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "src/forex_demo_lab/program23/"
TESTS = ("native", "clocks", "comparison", "replay")
PREFIX = "program23.test_s10_"
MODULES = ("control_replay", "controls", "hourly", "native_hour", "reconciliation")
S09 = "81a2d60aae44471a1a3d24d4ef0209da7be058df895a6abecdcd65ab873cb4f4"
REFERENCE = "343f1a0ba6d7b2fafca901af1c6067751e9ae99a"
TAPE = "be91b06f74da8bb6a79b9a13d1e2dcbde59eebff75ccb50305f765d57ddd59cd"


def check(ok, reason):
    if not ok:
        raise SystemExit("S10 verification failed: " + reason)


def inventory(path, expected=None):
    raw = path.read_bytes()
    check(path.resolve() == path and (expected is None or sha256(raw).hexdigest() == expected),
          "wrong manifest")
    rows = [line.split("  ") for line in raw.decode().splitlines()]
    names = {name for _, name in rows}
    check(len(names) == len(rows), "duplicate inventory entry")
    for fingerprint, name in rows:
        file = ROOT / name
        check(file.resolve() == file and file.is_file()
              and sha256(file.read_bytes()).hexdigest() == fingerprint, "changed " + name)
    return names


def release():
    expected = {SOURCE + name + ".py" for name in MODULES}
    expected.update("tests/program23/test_s10_" + name + ".py" for name in TESTS)
    expected.update("tests/program23/" + name + ".py" for name in ("native_reference", "control_tapes"))
    expected.update("docs/strategy-program/s10/" + name for name in
                    ("CONTRACT.md", "RECONCILIATION.md", "coverage.csv", "verify.py"))
    check(inventory(HERE / "S10.sha256") == expected, "release inventory")
    prior = HERE.parent / "s09"
    inventory(prior / "S09.sha256", S09)
    g1 = runpy.run_path(str(prior / "verify.py"))
    g1["release"]()  # Pinned parent, G0, S04 to S09 and their earlier import checks.
    for name in MODULES:
        tree = ast.parse((ROOT / SOURCE / (name + ".py")).read_bytes())
        allowed = {"dataclasses", "fractions"}
        if name == "control_replay":
            allowed.update({"hashlib", "pathlib", "sqlite3"})
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level:
                deps = [node.module] if node.module else [n.name for n in node.names]
                check(node.level == 1 and all(
                    d in (*MODULES, "balances", "bars", "chart", "checkpoint", "civil", "cutoffs",
                          "events", "evidence", "fingerprints", "funding", "grids", "intents",
                          "journal", "sequence", "simulation", "sizing") for d in deps),
                      "nonlocal dependency")
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                deps = {node.module} if isinstance(node, ast.ImportFrom) else {a.name for a in node.names}
                check(deps <= allowed, "unapproved library")
            elif isinstance(node, ast.Call):
                target = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
                check(target not in {"open", "exec", "eval", "order_send", "__import__", "connect",
                                     "system", "popen", "load_extension"}, "unexpected capability")
    return g1["flatten"]


def coverage(names):
    from forex_demo_lab.program23.evidence import digest
    from forex_demo_lab.program23.reconciliation import compare
    from program23.control_tapes import fixture
    from program23.test_s10_comparison import check_frozen

    with (HERE / "coverage.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, strict=True))
    check([(r["policy"], r["profile"]) for r in rows]
          == [(p, c) for p in ("CASH", "C00") for c in ("base", "adverse")], "cell inventory")
    for r in rows:
        cash = r["policy"] == "CASH"
        plan, tape = fixture(policy=r["policy"], profile=r["profile"])
        report = compare(plan, tape)
        check(report.source_digest == TAPE and len(tape) == 234 and digest(plan) == r["plan_sha256"]
              and r["partition"] == "invented" and r["source"] == ("115" if cash else "019B")
              and r["parity"] == "matched" and PREFIX + r["test"] in names, "fixture binding")
        counts = tuple(int(r[k]) for k in ("raw", "eligible", "account_vetoes", "attempts",
                                           "expired", "fills", "exits"))
        check((report.scheduled, report.observed) == (int(r["scheduled"]), int(r["observed"]))
              and astuple(report.counts("common")) == astuple(report.counts("native")) == counts,
              "unreconciled stages")
        a, b = report.final.state, report.state
        for key in ("gross", "fees", "carry", "held"):
            check(getattr(a, key) == getattr(b, key) == Fraction(r[key]), "unreconciled totals")
        check(a.cash == b.cash == Fraction(r["ending"])
              and (a.reference, b.reference) == (Fraction(r["native_mark"]), Fraction(r["common_mark"])),
              "unreconciled marks")
        if cash:
            check(not report.pairs and not r["entry"] and not r["exit"] and int(r["steps"]) == 0
                  and r["first_change"] == "none", "cash turnover")
        else:
            check_frozen(report)
            pair = report.pairs[0]
            check(pair.differences == (r["first_change"], "mark"), "unreported change")
            for leg in (pair.native, pair.common):
                check((leg.steps, leg.entry, leg.exit_price) ==
                      (int(r["steps"]), int(r["entry"]), int(r["exit"])), "trade shape")
        print(r["policy"], r["profile"], "invented ending USD", r["ending"])


def main():
    check(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    check(sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1", "unreviewed reference environment")
    flatten = release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    from forex_demo_lab.program23.control_replay import REVISION
    from program23 import native_reference

    check(REVISION == ("P23-S10/invented/v1", REFERENCE, S09)
          and native_reference.BASE == REFERENCE and len(native_reference.PINS) == 15,
          "reference version")
    native_reference.verify()
    names = set()
    for suffix, count in zip(TESTS, (9, 9, 15, 5), strict=True):
        suite = unittest.defaultTestLoader.loadTestsFromName(PREFIX + suffix)
        tests = set(flatten(suite))
        result = unittest.TextTestRunner().run(suite)
        check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
              and result.testsRun == len(tests) == count, suffix + " checks")
        names.update(tests)
    coverage(names)
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    print("S10 passed. 15 frozen bindings, 38 checks, four synthetic cells. G2 remains pending.")


if __name__ == "__main__":
    main()
