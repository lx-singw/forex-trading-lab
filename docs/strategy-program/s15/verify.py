"""Verify Mayne displacement and the paired ICT morning retracements."""

import ast
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S14 = "e08d23a160f8fce9fccc6fc7254e84ad759ead1c57404bc3f5976dd98140ba37"
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("five_minute", "five_replay", "five_review", "ict_morning", "mayne_map", "mayne_shift", "ote")
PREFIX = "program23.test_s15_"
TESTS = {"replay": 3, "accounts": 6, "mayne": 5, "ote": 9, "morning": 11, "map": 8, "shift": 12, "timing": 3}


def check(ok, reason):
    if not ok:
        raise SystemExit("S15 verification failed: " + reason)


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
    prior = HERE.parent / "s14"
    inventory(prior / "S14.sha256", S14)
    s14 = runpy.run_path(str(prior / "verify.py"))
    s14["release"]()
    expected = {SOURCE + name + ".py" for name in MODULES}
    expected.update("tests/program23/test_s15_" + name + ".py" for name in TESTS)
    expected.update(("tests/program23/mayne_tapes.py", "tests/program23/ote_tapes.py"))
    expected.update("docs/strategy-program/s15/" + name for name in
                    ("CONTRACT.md", "coverage.csv", "verify.py"))
    check(inventory(HERE / "S15.sha256") == expected, "inventory")
    s11 = runpy.run_path(str(HERE.parent / "s11/verify.py"))
    source = s11["pinned"](HERE.parent / "s01/sources.sha256", s11["S01"])
    pins = {path: stamp for stamp, path in
            (row.split("  ") for row in source.decode().splitlines())}
    shared = ("BENCHMARKS", "RULES", "EXECUTION", "STUDY", "VERIFICATION", "WALKTHROUGH")
    for family, chapters in (("ict", (*shared, "strategies/A", "strategies/B")),
                             ("trader-mayne", (*shared, "strategies/B", "strategies/D")),
                             ("comlucro", ("strategies/B", "strategies/C"))):
        for chapter in chapters:
            file = f"docs/{family}/{chapter}.md"
            s11["pinned"](ROOT / file, pins[file])
    deps = {*MODULES, "balances", "bars", "chart", "checkpoint", "control_replay",
            "civil", "ict_plan", "silver", "cutoffs", "events", "evidence", "fingerprints", "funding", "grids", "intents",
            "jea_a", "journal", "pilot", "pivots", "prices", "sequence", "simulation", "sizing"}
    for name in MODULES:
        tree = ast.parse((ROOT / SOURCE / (name + ".py")).read_bytes())
        allowed = {"dataclasses", "datetime", "fractions"}
        if name == "five_replay":
            allowed.update({"pathlib", "sqlite3"})
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level:
                refs = [node.module] if node.module else [n.name for n in node.names]
                check(node.level == 1 and set(refs) <= deps, f"unexpected import in {name} {refs}")
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                refs = {node.module} if isinstance(node, ast.ImportFrom) else {a.name for a in node.names}
                check(refs <= allowed, "unexpected library")
            elif isinstance(node, ast.Call):
                target = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
                check(target not in {"open", "exec", "eval", "order_send", "__import__", "connect",
                                     "system", "popen", "load_extension"}, "unexpected capability")


def records(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, strict=True))


def coverage(names):
    cases = [r for file in ("entries.csv", "shared.csv")
             for r in records(HERE.parent / "s04" / file) if r["sprint"] == "S15"]
    obligations = [(f"{r['case']}/{n:02}", label) for r in cases
                   for n, label in enumerate(r["variants"].split("|"), 1)]
    mapped = records(HERE / "coverage.csv")
    check(len(cases) == len({r["case"] for r in cases}) == 30 and len(obligations) == 72
          and all(r["check"] == "test" for r in cases), "S04 scope")
    check([(r["variant"], r["obligation"]) for r in mapped] == obligations, "S04 coverage")
    for r in mapped:
        case = r["variant"].split("/")[1].lower()
        check(PREFIX + r["test"] in names and ".test_" + case + "_" in r["test"],
              "unverified " + case)


def run_module(item):
    module, count = item
    suite = unittest.defaultTestLoader.loadTestsFromName(PREFIX + module)
    names = {t.id() for t in flatten(suite)}
    result = unittest.TestResult()
    suite.run(result)
    for test, trace in result.errors + result.failures:
        print(test.id(), trace, file=sys.stderr)
    check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
          and result.testsRun == len(names) == count, module + " checks")
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    print(module, count, "passed", flush=True)
    return names


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def main():
    check(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    check(sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1", "unreviewed environment")
    release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    from forex_demo_lab.program23.five_replay import REVISION
    check(REVISION == ("P23-S15/invented/v1", "P23-G0.1", S14), "replay version")
    # Each worker owns its accounts. Only verified test IDs cross processes.
    with ProcessPoolExecutor(max_workers=4) as pool:
        names = set().union(*pool.map(run_module, TESTS.items()))
    coverage(names)
    print("S15 passed.", len(names), "tests, 30 cases, 72 variants. Invented evidence only.")


if __name__ == "__main__":
    main()
