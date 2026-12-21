"""Verify both Silver Bullet schedules against the frozen cases and original inputs."""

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
S11 = "46d75e2c09a2151e5dc7e9f890c7d1124c75fc14ad5ef7a275cb526292ad6428"
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("ict_plan", "silver", "silver_review", "silver_replay")
PREFIX = "program23.test_s12_"
TESTS = {"plan": 7, "clock": 6, "room": 9, "target": 6, "pairs": 5}


def check(ok, reason):
    if not ok:
        raise SystemExit("S12 verification failed: " + reason)


def inventory(path, expected=None):
    raw = path.read_bytes()
    check(path.resolve() == path and (expected is None or sha256(raw).hexdigest() == expected),
          "wrong manifest")
    rows = [line.split("  ") for line in raw.decode().splitlines()]
    names = {name for _, name in rows}
    check(len(names) == len(rows), "duplicate path")
    for stamp, name in rows:
        p = ROOT / name
        check(p.resolve() == p and p.is_file() and sha256(p.read_bytes()).hexdigest() == stamp,
              "changed " + name)
    return names


def release():
    prior = HERE.parent / "s11"
    inventory(prior / "S11.sha256", S11)
    s11 = runpy.run_path(str(prior / "verify.py"))
    flatten = s11["release"]()
    expected = {SOURCE + name + ".py" for name in MODULES}
    expected.update("tests/program23/test_s12_" + name + ".py" for name in TESTS)
    expected.add("tests/program23/ict_tapes.py")
    expected.update("docs/strategy-program/s12/" + name for name in
                    ("CONTRACT.md", "accounts.csv", "coverage.csv", "verify.py"))
    check(inventory(HERE / "S12.sha256") == expected, "inventory")
    source = s11["pinned"](HERE.parent / "s01/sources.sha256", s11["S01"])
    pins = {path: stamp for stamp, path in
            (row.split("  ") for row in source.decode().splitlines())}
    for name in ("strategies/C", "BENCHMARKS", "RULES", "CLOCKS", "EXECUTION",
                 "STUDY", "VERIFICATION", "WALKTHROUGH"):
        file = "docs/ict/" + name + ".md"
        s11["pinned"](ROOT / file, pins[file])
    deps = {*MODULES, "balances", "bars", "chart", "checkpoint", "civil", "control_replay",
            "cutoffs", "events", "evidence", "fingerprints", "funding", "grids", "intents",
            "journal", "pilot", "pivots", "sequence", "simulation"}
    for name in MODULES:
        tree = ast.parse((ROOT / SOURCE / (name + ".py")).read_bytes())
        allowed = {"dataclasses", "datetime", "fractions"}
        if name == "silver_replay":
            allowed.update({"pathlib", "sqlite3"})
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level:
                refs = [node.module] if node.module else [n.name for n in node.names]
                check(node.level == 1 and set(refs) <= deps, "unexpected runtime module")
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                refs = {node.module} if isinstance(node, ast.ImportFrom) else {a.name for a in node.names}
                check(refs <= allowed, "unexpected library")
            elif isinstance(node, ast.Call):
                target = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
                check(target not in {"open", "exec", "eval", "order_send", "__import__", "connect",
                                     "system", "popen", "load_extension"}, "unexpected capability")
    return flatten


def records(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, strict=True))


def coverage(names):
    cases = [r for file in ("entries.csv", "shared.csv")
             for r in records(HERE.parent / "s04" / file) if r["sprint"] == "S12"]
    obligations = [(f"{r['case']}/{n:02}", label) for r in cases
                   for n, label in enumerate(r["variants"].split("|"), 1)]
    mapped = records(HERE / "coverage.csv")
    check(len(cases) == len({r["case"] for r in cases}) == 12 and len(obligations) == 28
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
    from forex_demo_lab.program23.silver_replay import REVISION
    check(REVISION == ("P23-S12/invented/v1", "P23-G0.1", S11), "replay version")
    names = set()
    for module, count in TESTS.items():
        suite = unittest.defaultTestLoader.loadTestsFromName(PREFIX + module)
        tests = set(flatten(suite))
        result = unittest.TextTestRunner().run(suite)
        check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
              and result.testsRun == len(tests) == count, module + " checks")
        names.update(tests)
    coverage(names)
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    for r in records(HERE / "accounts.csv"):
        print(r["policy"], r["profile"], "invented ending USD", r["ending"])
    print("S12 passed.", len(names), "tests, 12 cases, 28 variants, four recovered accounts.")


if __name__ == "__main__":
    main()
