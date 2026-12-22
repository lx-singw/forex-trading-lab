"""Recheck a negative research decision. No provider API, input path or approval mode."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent / "s31"
PARENT_GATE = "c9432009067386bf6e45f68930f0e9017f00e40e63f3149557b8c96cb8aba0ca"
PARENT_RECEIPT = "422815be77ca6d66c95209e4ee2f196ba5e7afc78ade35b89b39e7f0a23e95bc"
FILES = ("ALTERNATIVES.md APLUS.md BROKER.md CAPACITY.md CUSTODY.md PLAN.md README.md "
         "RECORDINGS.md REQUEST.md RETAIL.md VENUES.md capacity.py custody.py proofs.csv "
         "routes.csv screen.py verify.py").split()


def require(value, reason):
    if not value:
        raise ValueError(reason)


def read(path):
    require(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1, "unsafe-source")
    return path.read_bytes()


def release():
    require(sys.flags.isolated and sys.dont_write_bytecode, "use -I -B")
    entries = (f"{sha256(read(HERE / f)).hexdigest()}  {(HERE / f).relative_to(ROOT)}\n"
               for f in sorted(FILES))
    require(read(HERE / "GD-R1.sha256") == "".join(entries).encode(), "review-changed")
    raw = read(PRIOR / "GD.sha256")
    require(sha256(raw).hexdigest() == PARENT_GATE, "parent-index")
    for index in (raw, read(PRIOR / "S31.sha256")):
        for line in index.decode().splitlines():
            digest, name = line.split("  ")
            require(sha256(read(ROOT / name)).hexdigest() == digest, "parent-changed")


def parent():
    result = subprocess.run([sys.executable, "-I", "-B", str(PRIOR / "verify.py")],
                            cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True,
                            timeout=180, check=True)
    require(sha256(result.stdout).hexdigest() == PARENT_RECEIPT, "parent-receipt")
    return json.loads(result.stdout)


def register(name):
    return list(csv.DictReader(read(name).decode().splitlines(), strict=True))


def research(routes, proofs):
    require([r["id"] for r in routes] == [f"R{i:02}" for i in range(1, 33)], "route-list")
    require([r["id"] for r in proofs] == [p["id"] for p in register(PRIOR / "proofs.csv")],
            "proof-list")
    require(all(r["evidence"] in FILES and r["decision_test"] and r["owner"] in ("P","D","E","Q")
                for r in proofs), "proof-source")
    for n, proof in enumerate(proofs):
        if n < 12:
            expected = {0: ("NO_DATA_GRANT", "METADATA_ONLY"), 3: ("UNASSIGNED",)*2,
                        4: ("FIXTURE_ONLY",)*2, 5: ("FIXTURE_ONLY",)*2,
                        11: ("LIMIT_DEMONSTRATED",)*2}.get(n, ("UNVERIFIED",)*2)
        else:
            expected = "NOT_RUN", "DEFERRED_S35"
        require((proof["development"], proof["validation"]) == expected, "changed-scope")
    require(all(r["reference"] in FILES and r["first_test"] and r["product"]
                for r in routes), "route-evidence")
    totals = Counter(r["decision"] for r in routes)
    require(totals == dict(ASK_BROKER=2, NO_SPEND=2, ASK_ARCHIVE=5, PARKED=3,
                           LIMITED=10, EXCLUDE=9, PROSPECTIVE=1), "route-decision")
    return totals


def run():
    release()
    original = parent()
    routes, proofs = (register(HERE / name) for name in ("routes.csv", "proofs.csv"))
    totals = research(routes, proofs)
    bad_route = [routes[0] | {"decision": "APPROVE"}, *routes[1:]]
    bad_dev = [proofs[0] | {"development": "PASS"}, *proofs[1:]]
    bad_val = [*proofs[:-1], proofs[-1] | {"validation": "READ"}]
    for changes in ((bad_route, proofs), (routes, bad_dev), (routes, bad_val)):
        try:
            research(*changes)
        except ValueError as e:
            require(str(e) in ("route-decision", "changed-scope"), "negative-test")
        else:
            raise ValueError("unexpected-upgrade")
    checks = {name: runpy.run_path(str(HERE / (name + ".py")))["check"]()
              for name in ("screen", "capacity", "custody")}
    require(original["gate"] == "BLOCKED" and not original["counts_authorized"]
            and original["accounts"]["admitted"] == 0, "parent-scope")
    return dict(revision="P23-GD-R1", gate="BLOCKED", validation="METADATA_ONLY",
                historical_access=False, counts_authorized=False, prior_checks=original["tests"],
                routes=totals, unresolved=len(proofs), synthetic=checks)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("GD-R1 takes no arguments")
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
