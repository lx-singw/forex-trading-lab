"""Verify the S08 execution release and trace each S04 assignment to a passing test."""

import csv
from hashlib import sha256
from pathlib import Path
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("cutoffs", "dispatch", "intents", "prices", "simulation")
TESTS = ("cutoffs", "execution", "ledgers", "prices", "priority", "settlement")
PREFIX = "program23.test_s08_"
G0 = "3a46a472d9681ff1a609df963869994fd949160777806d5d7a52ab9be92f9f97"
S04 = "675c10e0d5db61bff277b59e7582297f458c49b3da3043b84819caa7a9347ef4"
S05 = "1a7c119b30fe27a74e729a74a07e88bce5743431ac53f9662cac7fd5a6c62ba7"
S06 = "3471ece1d19f4f9355cd70566dd962a359926708d6e6180e3c1cf06783c808a1"
S07 = "a84cc3facb4828700ec3b6bd1afc5952ef280d1e8bd6971495142f3e6b14301b"
PARENT = "5161ea257431a0b75b09e6c76721a27dbe02a2d740ab06d1164a80321bdfbff2"


def check(ok, reason):
    if not ok:
        raise SystemExit("S08 verification failed: " + reason)


def pinned(name, expected):
    path = ROOT / name
    check(path.resolve() == path and path.is_file(), "invalid reviewed file")
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == expected, f"changed {name}")
    return raw


def manifest(raw):
    rows = [line.split("  ") for line in raw.decode().splitlines()]
    result = {name: digest for digest, name in rows}
    check(len(result) == len(rows), "duplicate binding")
    return result


def release():
    expected = {SOURCE + m + ".py" for m in MODULES}
    expected.update("tests/program23/test_s08_" + m + ".py" for m in TESTS)
    expected.update("docs/strategy-program/s08/" + f for f in
                    ("CONTRACT.md", "coverage.csv", "verify.py"))
    files = manifest((HERE / "S08.sha256").read_bytes())
    check(files.keys() == expected, "release inventory")
    for name, digest in files.items():
        pinned(name, digest)
    pinned("src/forex_demo_lab/__init__.py", PARENT)
    for release_id, expected_digest in (("S05", S05), ("S06", S06), ("S07", S07)):
        path = f"docs/strategy-program/{release_id.lower()}/{release_id}.sha256"
        for name, digest in manifest(pinned(path, expected_digest)).items():
            pinned(name, digest)
    base = "docs/strategy-program/s02/"
    for name, digest in manifest(pinned(base + "G0.sha256", G0)).items():
        pinned(base + name, digest)
    prior = manifest(pinned("docs/strategy-program/s04/S04.sha256", S04))
    for module in ("__init__", "harness", "ledgers", "timing"):
        name = f"tests/program23/{module}.py"
        pinned(name, prior[name])
    table = "docs/strategy-program/s04/shared.csv"
    source = csv.DictReader(pinned(table, prior[table]).decode().splitlines(), strict=True)
    cases = [row for row in source if row["sprint"] == "S08"]
    obligations = [(f"{row['case']}/{i:02}", label) for row in cases
                   for i, label in enumerate(row["variants"].split("|"), 1)]
    check(len(cases) == len({row["case"] for row in cases}) == 38
          and len(obligations) == 114 and all(r["check"] == "test" for r in cases),
          "unexpected S04 scope")
    with (HERE / "coverage.csv").open(encoding="utf-8", newline="") as handle:
        mapped = list(csv.DictReader(handle, strict=True))
    check([(r["variant"], r["obligation"]) for r in mapped] == obligations, "variant mapping")
    return mapped


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test.id()


def reconcile():
    from dataclasses import replace

    from program23.harness import audit, compare
    from program23.ledgers import LEDGERS
    from program23.test_s08_ledgers import horizon, replay

    count = 0
    unresolved = []
    for name, path in LEDGERS.items():
        window = horizon(name, path.order)
        observed = tuple(replay(path.cost, path.order, path.tape, window=window))
        compare(name, path.expected, observed)
        audit(name, replace(path, expected=observed))
        count += len(observed)
        if observed[-1].equity is None:
            unresolved.append(name)
    check((len(LEDGERS), count) == (22, 78), "accounting path inventory")
    check(unresolved == ["missing-settlement", "no-clock-exit"], "terminal liabilities")
    print("S08 reproduced and S04 independently audited 78 postings across 22 paths.")
    print("20 flat endings. Two expected outstanding liabilities retained.")


def main():
    mapped = release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    suite = unittest.defaultTestLoader.loadTestsFromNames([PREFIX + m for m in TESTS])
    names = set(flatten(suite))
    check(all(PREFIX + row["test"] in names for row in mapped), "unbound S04 variant")
    result = unittest.TextTestRunner().run(suite)
    check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
          and result.testsRun == len(names) == 64, "missing, skipped or failed checks")
    reconcile()
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    print("S08 passed. All 38 assigned S04 cases and 114 variants link to passing tests.")
    print("Invented data only. G1 remains pending.")


if __name__ == "__main__":
    main()
