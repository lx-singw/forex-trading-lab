"""Run the pinned P23-S04 witnesses or inspect one collection-qualified source ID."""

import argparse
import ast
from decimal import Decimal
import hashlib
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FILES = {f"docs/strategy-program/s04/{name}" for name in
         ("entries.csv", "shared.csv", "verify.py", "WITNESSES.md")}
FILES.update(f"tests/program23/{name}.py" for name in (
    "__init__", "catalogue", "ledgers", "timing", "harness", "test_catalogue", "test_witnesses"))
IMPORTS = set("""argparse ast collections csv dataclasses decimal functools hashlib itertools
                 json os pathlib re subprocess sys types typing unittest program23""".split())


def verify_inputs():
    unseen = FILES.copy()
    for line in (HERE / "S04.sha256").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ")
        if name not in unseen:
            raise ValueError(f"extra or repeated manifest entry: {name}")
        unseen.remove(name)
        path = ROOT / name
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"invalid path: {name}")
        contents = path.read_bytes()
        if hashlib.sha256(contents).hexdigest() != expected:
            raise ValueError(f"changed file: {name}")
        if name.endswith(".py"):
            for node in ast.walk(ast.parse(contents)):
                if isinstance(node, ast.Import):
                    modules = {a.name for a in node.names}
                elif isinstance(node, ast.ImportFrom):
                    if node.level == 1 and f"tests/program23/{node.module}.py" in FILES:
                        continue
                    modules = {node.module}
                else:
                    continue
                if modules - IMPORTS:
                    raise ValueError(f"unexpected import in {name}")
    if unseen:
        raise ValueError(f"missing manifest entries: {sorted(unseen)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", help="show one source row and its planned checks, e.g. ICT/H08")
    args = parser.parse_args()
    verify_inputs()
    sys.path.insert(0, str(ROOT / "tests"))
    from program23 import catalogue, harness, ledgers, test_catalogue, test_witnesses, timing

    plans = catalogue.read_plans()
    originals = catalogue.sources()
    targets = catalogue.validate(plans, originals)
    if args.case:
        case = args.case
        if case not in originals:
            parser.error("unknown case ID, include its collection prefix")
        src = originals[case]
        row = next(r for r in plans if r["case"] == case)
        print(f"{case}  {src.path}#L{src.line} at {catalogue.BASE}")
        print(catalogue.frozen(src.path).decode().splitlines()[src.line - 1])
        print("Scope", row["scope"], "·", row["topic"], "· acceptance pending")
        for key, (kind, sprint, label) in targets.items():
            if key.startswith(case + "/"):
                print(sprint, kind, key, label)
        links = [name for name, t in (timing.SCENARIOS | ledgers.LEDGERS).items()
                 if case in t.cases]
        links.extend(method for method, keys in test_catalogue.EXAMPLES.items() if case in keys)
        print("Related S04 fragments:", ", ".join(links) or "none")
        return

    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(module)
                               for module in (test_catalogue, test_witnesses))
    result = unittest.TextTestRunner().run(suite)
    if not result.wasSuccessful() or result.skipped or result.testsRun != 21:
        raise SystemExit("Incomplete or failed S04 checks")

    expected = ledgers.LEDGERS["both-capped"].expected
    altered = expected[:-1] + (expected[-1]._replace(cash=expected[-1].cash + Decimal("0.01")),)
    try:
        harness.compare("both-capped", expected, altered)
    except harness.Divergence as discrepancy:
        print("Deliberate error rejected:", discrepancy)
    else:
        raise SystemExit("Missed one-cent fault")
    print(f"{len(plans)} source cases, {len(targets)} planned checks. No case acceptance inferred.")
    for label, fixtures in (("Timing", timing.SCENARIOS), ("Accounting", ledgers.LEDGERS)):
        print(f"{label}: {len(fixtures)} scenarios, {sum(len(t.tape) for t in fixtures.values())} steps.")


if __name__ == "__main__":
    main()
