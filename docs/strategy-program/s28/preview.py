"""Render the built-in S28 example. No path, ledger or strategy arguments."""

from hashlib import sha256
from pathlib import Path
import runpy
import sys


def main():
    if sys.argv[1:] not in ([], ["--write-example"]):
        raise SystemExit("usage: python3 -I -B docs/strategy-program/s28/preview.py [--write-example]")
    here = Path(__file__).resolve().parent
    verifier = runpy.run_path(str(here / "verify.py"))
    verifier["environment"]()
    root = verifier["ROOT"]
    sys.path.insert(0, str(root / "src"))
    verifier["registry"]()
    from forex_demo_lab.program23.illustration import demonstration
    from forex_demo_lab.program23.reporting import html, machine

    report = demonstration()
    output = {"evidence.json": machine(report), "index.html": html(report)}
    for filename, data in output.items():
        print(sha256(data).hexdigest(), filename)
    if sys.argv[1:]:
        parent = root / "reports"
        if parent.resolve() != parent or not parent.is_dir():
            raise SystemExit("The repository reports directory is required.")
        target = parent / "p23-s28"
        try:
            target.mkdir(mode=0o700)
        except FileExistsError:
            raise SystemExit("reports/p23-s28 already exists. No files changed.") from None
        for filename, data in output.items():
            with (target / filename).open("xb") as file:
                file.write(data)
        print("Created reports/p23-s28/index.html and reports/p23-s28/evidence.json")


if __name__ == "__main__":
    main()
