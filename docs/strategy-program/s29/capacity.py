"""Bounded S09 journal probes. Keep runtime measurements out of canonical evidence."""

from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import runpy
import sqlite3
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S09 = "81a2d60aae44471a1a3d24d4ef0209da7be058df895a6abecdcd65ab873cb4f4"
SHAPES = ("sparse", "dense", "bursty", "long")
HOUR = 3_600_000


def check(ok):
    if not ok:
        raise ValueError("capacity-check")


def preflight():
    check(len(sys.argv) == 1 and sys.flags.isolated and sys.dont_write_bytecode
          and sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1")
    prior = HERE.parent / "s09"
    path = prior / "S09.sha256"
    check(path.resolve() == path and sha256(path.read_bytes()).hexdigest() == S09)
    verifier = prior / "verify.py"
    check(verifier.resolve() == verifier and sha256(verifier.read_bytes()).hexdigest()
          == "060bd7ad0f79d26ea2a938566505849a3abccd8abc3c3324960a01ec57877f3b")
    runpy.run_path(str(verifier))["release"]()
    sys.path.insert(0, str(ROOT / "src"))


def fixture(shape):
    from forex_demo_lab.program23 import Clock, Quote, Watermark
    from forex_demo_lab.program23.checkpoint import Delivery, Plan
    from forex_demo_lab.program23.civil import sessions
    from forex_demo_lab.program23.cutoffs import Partition
    from forex_demo_lab.program23.intents import Signal

    # Exercise the execution book with one fixed already-eligible instruction.
    check(shape in SHAPES)
    week = sessions(date(2000, 1, 3))
    schedule = week if shape == "long" else week[1:2]
    start, end = schedule[0].start_ms, schedule[-1].end_ms
    plan = Plan("IE-A", "adverse", sessions=schedule, frames=("H1",), known_ms=start - 1,
                partition=Partition(end - 1000, end - 1000, end))
    signal = Signal(1, "buy", 111000, 111600, start + 60_000)
    tape = [Delivery(Clock(seq=1, order=1, receipt_ms=start), signals=(signal,))]

    def tick(at):
        # Source sequence includes the final proof. The scheduler has its own cursor.
        i = len(tape)
        bid = 111096 + (i - 1) % 4
        tape.append(Delivery(Quote(seq=i, order=i + 1, source_ms=at, receipt_ms=at,
                                   bid=bid, ask=bid + 10)))

    count = 4 if shape in ("dense", "bursty") else 1
    spacing = 0 if shape == "bursty" else HOUR // count
    for hour in range(start, end, HOUR):
        for i in range(count):
            tick(hour + 2101 + i * spacing)
    tick(end - 1000)
    tape.append(Delivery(Watermark(seq=len(tape), order=len(tape) + 1, receipt_ms=end,
                                   until_ms=end)))
    return plan, tuple(tape)


def measure(shape):
    from forex_demo_lab.program23.checkpoint import Checkpoint
    from forex_demo_lab.program23.evidence import digest, encode
    from forex_demo_lab.program23.journal import NAME

    plan, tape = fixture(shape)
    cut = len(tape) // 2
    with TemporaryDirectory(dir="/tmp") as folder:
        root = Path(folder)
        started = perf_counter_ns()
        with Checkpoint.create(root, plan, tape) as writer:
            writer.advance(cut)
            check(writer.cursor == cut and writer.state.held and not writer.sealed)
            tip = writer.digest
        paused = perf_counter_ns()
        prefix_size = (root / NAME).stat().st_size
        opening = perf_counter_ns()
        with Checkpoint.resume(root, plan, tape, expected_tip=tip) as writer:
            recovered = perf_counter_ns()
            check(writer.cursor == cut and writer.state.held and not writer.sealed)
            writer.advance(len(tape) - cut)
            writer.seal()
            check(writer.sealed and writer.cursor == len(tape) and not writer.state.occupied)
            tip = writer.digest
        written = perf_counter_ns()
        journal_size = (root / NAME).stat().st_size
        opening_final = perf_counter_ns()
        with Checkpoint.resume(root, plan, tape, expected_tip=tip) as writer:
            reopened = perf_counter_ns()
            check(writer.sealed and not writer.halted and writer.cursor == len(tape))
            state, rows = writer.state, writer.results
        closed = perf_counter_ns()

    # The equality oracle runs outside the measured journal interval.
    sim = plan.build()
    check(rows == tuple(item.apply(sim) for item in tape))
    sim.require_complete()
    check(state == sim.state and state.fees > 0 and state.carry > 0
          and tuple(f.kind for row in rows for f in row.fills) == ("entry", "clock"))
    write_ns = (paused - started) + (written - recovered)
    check(write_ns > 0 and recovered > opening and reopened > opening_final
          and 0 < prefix_size <= journal_size)
    return dict(shape=shape, quotes=len(tape) - 2, deliveries=len(tape), cut=cut,
                session_hours=(plan.sessions[-1].end_ms - plan.sessions[0].start_ms) // HOUR,
                write_ns=write_ns, recover_ns=recovered - opening,
                sealed_reopen_ns=reopened - opening_final, wall_ns=closed - started,
                deliveries_per_second=round(len(tape) * 10**9 / write_ns, 3),
                prefix_bytes=prefix_size, journal_bytes=journal_size,
                result_bytes=len(encode(rows)), input_digest=digest((plan, tape)),
                result_digest=digest(rows), journal_tip=tip)


def probe(shape):
    # No parent has an open checkpoint. One fresh child per Linux RSS measurement.
    reader, writer = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(reader)
        try:
            os.environ.clear()
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
            data = json.dumps(measure(shape), allow_nan=False).encode("ascii")
            check(len(data) <= 4096 and os.write(writer, data) == len(data))
        except BaseException:
            os._exit(1)
        os._exit(0)
    os.close(writer)
    with os.fdopen(reader, "rb") as stream:
        data = stream.read()
    _, status, usage = os.wait4(pid, 0)
    check(os.waitstatus_to_exitcode(status) == 0 and usage.ru_maxrss > 0)
    return dict(json.loads(data), peak_rss_kib=usage.ru_maxrss)


def main():
    preflight()
    rows = [probe(shape) for shape in SHAPES]
    check(len({row["input_digest"] for row in rows}) == len(SHAPES))
    print(json.dumps(dict(scope="INVENTED_ONLY", release=S09, probes=rows),
                     sort_keys=True, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (Exception, SystemExit):
        raise SystemExit("S29 capacity check failed") from None
