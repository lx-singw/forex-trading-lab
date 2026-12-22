"""Verify JEA-C and ICT-E separately and compare three roles for the far edge."""

import ast
from concurrent.futures import ProcessPoolExecutor
import csv
from datetime import date
from hashlib import sha256
from pathlib import Path
import re
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S22 = "5020e3ecfbbf5b5b83ab7f423c7bb0661a086cb891be1429b57d60359e2cfab0"
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("expansion", "expansion_replay", "expansion_review", "ict_box", "jea_slow")
PREFIX = "program23.test_s23_"
TESTS = {"replay": 3, "accounts": 8, "edges": 7, "slow": 9, "box": 14, "timing": 8}


def check(ok, reason):
    if not ok:
        raise SystemExit("S23 verification failed: " + reason)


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
    prior = HERE.parent / "s22"
    inventory(prior / "S22.sha256", S22)
    s22 = runpy.run_path(str(prior / "verify.py"))
    s22["release"]()
    expected = {SOURCE + name + ".py" for name in MODULES}
    expected.update("tests/program23/test_s23_" + name + ".py" for name in TESTS)
    expected.update(("tests/program23/box_tapes.py", "tests/program23/edge_tapes.py",
                     "tests/program23/slow_tapes.py"))
    expected.update("docs/strategy-program/s23/" + name for name in
                    ("CONTRACT.md", "coverage.csv", "verify.py"))
    check(inventory(HERE / "S23.sha256") == expected, "inventory")
    s11 = runpy.run_path(str(HERE.parent / "s11/verify.py"))
    source = s11["pinned"](HERE.parent / "s01/sources.sha256", s11["S01"])
    pins = {path: stamp for stamp, path in
            (row.split("  ") for row in source.decode().splitlines())}
    common = ("BENCHMARKS", "RULES", "EXECUTION", "STUDY", "VERIFICATION")
    for educator, chapters in (("jeafx", ("strategies/C",)),
                               ("ict", ("CLOCKS", "WALKTHROUGH", "strategies/D", "strategies/E")),
                               ("trader-mayne", ("strategies/E",))):
        for chapter in common + chapters:
            file = f"docs/{educator}/{chapter}.md"
            s11["pinned"](ROOT / file, pins[file])
    deps = {*MODULES, "balances", "bars", "chart", "checkpoint", "civil", "control_replay",
            "cutoffs", "events", "evidence", "fingerprints", "fourth_review", "funding", "grids",
            "ict_morning", "ict_plan", "intents", "jea_a", "jea_d", "jea_zones", "journal",
            "judas_path", "judas_review", "pilot", "pivots", "prices", "sequence", "silver",
            "simulation", "sizing"}
    for name in MODULES:
        tree = ast.parse((ROOT / SOURCE / (name + ".py")).read_bytes())
        allowed = {"dataclasses", "datetime", "fractions"}
        if name == "expansion_replay":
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
             for r in records(HERE.parent / "s04" / file) if r["sprint"] == "S23"]
    obligations = [(f"{r['case']}/{n:02}", label) for r in cases
                   for n, label in enumerate(r["variants"].split("|"), 1)]
    mapped = records(HERE / "coverage.csv")
    check(len(cases) == len({r["case"] for r in cases}) == 14 and len(obligations) == 40
          and all(r["check"] == "test" for r in cases), "S04 scope")
    check([(r["variant"], r["obligation"]) for r in mapped] == obligations, "S04 coverage")
    for r in mapped:
        case = r["variant"].split("/")[1].lower()
        check(PREFIX + r["test"] in names and ".test_" + case + "_" in r["test"],
              "unverified " + case)


def fixtures():
    """Recreate the published inputs, including both cursors in each comparison."""
    from forex_demo_lab.program23.fingerprints import input_digest
    from program23 import box_tapes, edge_tapes, slow_tapes

    tapes = [slow_tapes.fixture()[1], slow_tapes.fixture(short=False)[1],
             box_tapes.fixture()[1], box_tapes.fixture(short=True)[1],
             box_tapes.fixture(outcome="room")[1]]
    for mode in edge_tapes.MODES:
        tapes.extend(edge_tapes.fixture(mode)[1::2])
    tapes.extend(edge_tapes.fixture("expansion", day=date(2012, 3, 13), short=True)[1::2])
    contract = (HERE / "CONTRACT.md").read_text(encoding="utf-8")
    rows = re.findall(r"\| (\d+) \| `([0-9a-f]{64})` \|", contract)
    check(len(rows) == 15 and rows == [(str(len(t)), input_digest(t)) for t in tapes],
          "published input fingerprints")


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
    from forex_demo_lab.program23.expansion_replay import REVISION
    check(REVISION == ("P23-S23/invented/v1", "P23-G0.1", S22), "replay version")
    fixtures()
    # Each worker owns its accounts. Only verified test IDs cross processes.
    with ProcessPoolExecutor(max_workers=4) as pool:
        names = set().union(*pool.map(run_module, TESTS.items()))
    coverage(names)
    print("S23 passed.", len(names), "tests, 14 cases, 40 variants. Invented evidence only.")


if __name__ == "__main__":
    main()
