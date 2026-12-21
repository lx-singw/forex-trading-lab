"""Verify the S09 recovery release and trace each S04 assignment to a passing test."""

import ast
import csv
from hashlib import sha256
from pathlib import Path
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("checkpoint", "evidence", "journal")
TESTS = ("crash", "equivalence", "failures", "gate", "integrity", "latch")
PREFIX = "program23.test_s09_"
G0 = "3a46a472d9681ff1a609df963869994fd949160777806d5d7a52ab9be92f9f97"
S04 = "675c10e0d5db61bff277b59e7582297f458c49b3da3043b84819caa7a9347ef4"
S05 = "1a7c119b30fe27a74e729a74a07e88bce5743431ac53f9662cac7fd5a6c62ba7"
S06 = "3471ece1d19f4f9355cd70566dd962a359926708d6e6180e3c1cf06783c808a1"
S07 = "a84cc3facb4828700ec3b6bd1afc5952ef280d1e8bd6971495142f3e6b14301b"
S08 = "e3a3e646689287670ffed951713c39835b945e84acdeb1c22366a01e28c7df54"
PARENT = "5161ea257431a0b75b09e6c76721a27dbe02a2d740ab06d1164a80321bdfbff2"


def check(ok, reason):
    if not ok:
        raise SystemExit("S09 verification failed: " + reason)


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
    expected.update("tests/program23/test_s09_" + m + ".py" for m in TESTS)
    expected.update("docs/strategy-program/s09/" + f for f in
                    ("CONTRACT.md", "G1.md", "coverage.csv", "verify.py"))
    files = manifest((HERE / "S09.sha256").read_bytes())
    check(files.keys() == expected, "release inventory")
    for name, digest in files.items():
        pinned(name, digest)
    pinned("src/forex_demo_lab/__init__.py", PARENT)
    for release_id, expected_digest in (("S04", S04), ("S05", S05), ("S06", S06),
                                        ("S07", S07), ("S08", S08)):
        path = f"docs/strategy-program/{release_id.lower()}/{release_id}.sha256"
        dependencies = manifest(pinned(path, expected_digest))
        for name, digest in dependencies.items():
            pinned(name, digest)
        files.update(dependencies)
    base = "docs/strategy-program/s02/"
    for name, digest in manifest(pinned(base + "G0.sha256", G0)).items():
        pinned(base + name, digest)
    table = "docs/strategy-program/s04/shared.csv"
    source = csv.DictReader(pinned(table, files[table]).decode().splitlines(), strict=True)
    cases = [row for row in source if row["sprint"] == "S09"]
    obligations = [(f"{row['case']}/{i:02}", label) for row in cases
                   for i, label in enumerate(row["variants"].split("|"), 1)]
    check(len(cases) == len({row["case"] for row in cases}) == 17
          and len(obligations) == 93 and all(r["check"] == "test" for r in cases),
          "unexpected S04 scope")
    with (HERE / "coverage.csv").open(encoding="utf-8", newline="") as handle:
        mapped = list(csv.DictReader(handle, strict=True))
    check([(r["variant"], r["obligation"]) for r in mapped] == obligations, "variant mapping")
    modules = sorted("program23." + Path(path).stem for path in files
                     if path.startswith("tests/program23/test_"))
    check(len(modules) == 29, "suite inventory")
    imports(files)
    return mapped, modules


def imports(files):
    """Only reviewed program modules and these standard libraries are in scope."""
    allowed = set("bisect collections.abc contextlib dataclasses datetime enum fractions "
                  "functools hashlib io itertools json operator stat types typing zoneinfo".split())
    special = {"__main__": {"sys"}, "civil": {"pathlib"}, "checkpoint": {"pathlib", "sqlite3"},
               "journal": {"fcntl", "os", "pathlib", "sqlite3"}}
    modules = {Path(name).stem for name in files if name.startswith(SOURCE)}
    for name in modules:
        path = SOURCE + name + ".py"
        for node in ast.walk(ast.parse(pinned(path, files[path]))):
            if isinstance(node, ast.ImportFrom) and node.level:
                deps = {node.module} if node.module else {n.name for n in node.names}
                check(node.level == 1 and deps <= modules, "unreviewed internal import")
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                deps = ({node.module} if isinstance(node, ast.ImportFrom)
                        else {n.name for n in node.names})
                check(deps <= allowed | special.get(name, set()), "unreviewed external import")
            elif isinstance(node, ast.Call):
                target = getattr(node.func, "id", None) or getattr(node.func, "attr", "")
                check(target not in {"__import__", "eval", "exec", "system", "popen", "fork",
                                     "spawn", "load_extension", "order_send"}, "unexpected hook")


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test.id()


def main():
    mapped, modules = release()
    check(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    check(sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1", "unreviewed G1 environment")
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    from forex_demo_lab.program23.checkpoint import REVISION
    from program23.ledgers import LEDGERS
    from program23.timing import SCENARIOS

    check(REVISION == ("P23-S09/invented/v1", G0, S08), "checkpoint version")
    check(len(SCENARIOS) == 28 and sum(len(x.expected) for x in SCENARIOS.values()) == 64
          and len(LEDGERS) == 22 and sum(len(x.expected) for x in LEDGERS.values()) == 78,
          "invented witness inventory")
    suite = unittest.defaultTestLoader.loadTestsFromNames(modules)
    names = set(flatten(suite))
    check(sum(n.startswith(PREFIX) for n in names) == 44, "S09 checks")
    check(all(PREFIX + row["test"] in names for row in mapped), "unbound S04 variant")
    result = unittest.TextTestRunner().run(suite)
    check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
          and result.testsRun == len(names) == 260, "missing, skipped or failed checks")
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    print("S09 passed. 17 assigned cases and 93 variants link to passing tests.")
    print("100 interrupted writers recovered. 78 postings on 22 paths matched in three schedules.")
    print("Two unresolved endings retained. G1 scope is invented simulation only.")


if __name__ == "__main__":
    main()
