"""One closed synthetic account shard. The launcher owns the output pipe."""

from pathlib import Path
import resource
import sys
from time import monotonic_ns, process_time_ns


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    if (len(sys.argv) != 3 or sys.argv[1] not in ("development", "validation")
            or sys.argv[2] not in ("serial", "even", "odd")
            or not sys.flags.isolated or not sys.dont_write_bytecode):
        raise SystemExit("S29 unregistered worker request")
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests"), str(HERE)]
    import guard
    from forex_demo_lab.program23 import rehearsal, shards
    from program23.g3_ledger import audit

    request = rehearsal.permit(*sys.argv[1:])
    # No worker writes to the filesystem. Abort on excess address space or CPU.
    resource.setrlimit(resource.RLIMIT_AS, (768 * 1024**2,) * 2)
    resource.setrlimit(resource.RLIMIT_CPU, (3600, 3601))
    guard.seal()
    start = monotonic_ns()
    path = rehearsal.source(request)
    cells, costs = [], []
    for policy, cost in request.keys:
        begin, cpu = monotonic_ns(), process_time_ns()
        try:
            view = rehearsal.lane(path, policy)
            item, rows = shards.execute(request.scope, view, cost)
            count = audit(policy, cost, rows, funded_ms=view.clock.sessions[0].start_ms,
                          events=view.tape)
            rehearsal.require(count == item["deliveries"], "unaudited-receipt")
            cells.append(item)
            del rows
        except Exception:
            # Only registry labels. No paths, exception arguments or payloads.
            sys.stderr.write("S29 account failed " + policy + " " + cost + "\n")
            raise
        costs.append([policy, cost, monotonic_ns() - begin, process_time_ns() - cpu])
    envelope = shards.pack(request, cells)
    payload = shards.canonical(dict(envelope=envelope, timings=costs,
                                    elapsed_ns=monotonic_ns() - start,
                                    cpu_ns=process_time_ns(),
                                    peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
    rehearsal.require(len(payload) <= 32 * 1024**2, "worker-budget")
    guard.check()
    sys.stdout.buffer.write(payload)


if __name__ == "__main__":
    main()
