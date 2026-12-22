"""Recreate one full receipt stream on stdout from its registered artificial input."""

from pathlib import Path
import runpy
import sys


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: python3 -I -B docs/strategy-program/s29/retrace.py PARTITION POLICY COST")
    here = Path(__file__).resolve().parent
    verify = runpy.run_path(str(here / "verify.py"))
    verify["environment"]()
    root = verify["ROOT"]
    sys.path[:0] = [str(root / "src"), str(root / "tests"), str(here)]

    import guard
    from forex_demo_lab.program23 import panel, rehearsal as r, shards
    from forex_demo_lab.program23.evidence import encode
    from program23.g3_ledger import audit

    name, policy, cost = sys.argv[1:]
    if name not in r.PARTITIONS or policy not in panel.CORE or cost not in panel.PROFILES:
        raise SystemExit("unregistered-receipt")
    request = r.permit(name, "serial")
    guard.seal()
    path = r.source(request)
    v = r.lane(path, policy)
    index, rows = shards.execute(request.scope, v, cost)
    audit(policy, cost, rows, funded_ms=v.clock.sessions[0].start_ms, events=v.tape)
    payload = shards.canonical(index) + b"\n" + b"".join(encode(row) + b"\n" for row in rows)
    guard.check()
    sys.stdout.buffer.write(payload)


if __name__ == "__main__":
    main()
