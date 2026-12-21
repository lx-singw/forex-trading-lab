"""P23-S09 crash the actual offline writer, including inside one observation.

The parent never forks with an open checkpoint. Each child owns a new private
journal and exits without unwinding Python, flushing buffers or closing SQLite.
A missing probe, normal exit, exception or unrelated process death fails the test.
"""

from dataclasses import dataclass, replace
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23 import Clock, balances, checkpoint, dispatch, funding, postings
from forex_demo_lab.program23.balances import Account
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.checkpoint import Checkpoint, Delivery
from forex_demo_lab.program23.simulation import Simulator

from .test_s08_ledgers import BASE, LATE
from .test_s09_equivalence import ledger
from .test_s09_integrity import settled
from .test_s09_latch import witness


@dataclass(frozen=True)
class Cut:
    """One-based delivery. The step beyond the last delivery is the final seal."""

    step: int
    owner: object
    method: str
    field: str = ""
    occurrence: int = 1


def interrupt(cut, after):
    """Install a process-local probe only for the single transition under test."""
    method = getattr(cut.owner, cut.method)
    getter = isinstance(method, property)
    original = method.fget if getter else method
    hits = 0

    def probe(*args, **kwargs):
        nonlocal hits
        matches = not cut.field or cut.field in kwargs
        if cut.owner is funding and cut.method == "replace":
            # Funding also copies full Account records for inspection.
            # Only cancellation clears these two fields in isolation.
            matches = kwargs == {"waiting": None, "commitment": None}
        if matches:
            hits += 1
            if hits == cut.occurrence:
                if after:
                    original(*args, **kwargs)
                    os._exit(92)
                os._exit(91)
        return original(*args, **kwargs)

    setattr(cut.owner, cut.method, property(probe) if getter else probe)


def crash(folder, plan, tape, cut, after):
    pid = os.fork()
    if pid == 0:
        try:
            with Checkpoint.create(folder, plan, tape) as writer:
                if cut.step > 1:
                    writer.advance(cut.step - 1)
                interrupt(cut, after)
                if cut.step > len(tape):
                    writer.seal()
                else:
                    writer.advance(1)
        except BaseException:
            os._exit(93)
        os._exit(94)
    _, status = os.waitpid(pid, 0)
    return os.waitstatus_to_exitcode(status)


def snapshot(writer):
    return (writer.cursor, writer.digest, writer.state, writer.active,
            writer.results, writer.halted, writer.sealed)


def overnight(name, bid):
    """Keep an invented exposure through Wednesday and exit at the next cutoff."""
    plan, tape = ledger(name)
    if name == "breaker-gap":
        # Retain the Mayne reservation but trade through its limit only.
        opening = replace(tape[-1].event, bid=BASE + 1450, ask=BASE + 1460)
        tape = tape[:-1] + (Delivery(opening),)
    else:
        # Keep the JeaFx first visit and entry, omit the target.
        tape = tape[:-1]
    rollover = Delivery(Clock(seq=2, order=len(tape) + 1, receipt_ms=LATE + 10000))
    at = plan.partition.liquidate_ms
    quote = replace(tape[-1].event, seq=len(tape), order=len(tape) + 2,
                    receipt_ms=at, source_ms=at, bid=BASE + bid, ask=BASE + bid + 10)
    return plan, tape + (rollover, Delivery(quote))


class CrashTests(unittest.TestCase):
    def setUp(self):
        self.interruptions = 0

    def exercise(self, fixture, *cuts, seal=False):
        plan, tape = fixture
        with TemporaryDirectory(dir="/tmp") as folder:
            with Checkpoint.create(Path(folder), plan, tape) as clean:
                expected = [snapshot(clean)]
                for _ in tape:
                    clean.advance(1)
                    expected.append(snapshot(clean))
                if seal:
                    clean.seal()
                    expected.append(snapshot(clean))
                results = clean.results

        for cut in cuts:
            for after in (False, True):
                case = self.subTest(policy=plan.policy, step=cut.step, owner=cut.owner.__name__,
                                    method=cut.method, field=cut.field, n=cut.occurrence,
                                    edge="after" if after else "before")
                with case, TemporaryDirectory(dir="/tmp") as tmp:
                    folder = Path(tmp)
                    code = crash(folder, plan, tape, cut, after)
                    self.assertEqual(code, 92 if after else 91)
                    # SQLite commit is the visibility boundary. An interrupted
                    # in-memory action cannot advance the durable cursor.
                    committed = after and cut.method in ("_sync", "_commit")
                    with Checkpoint.resume(folder, plan, tape) as recovered:
                        self.assertEqual(snapshot(recovered), expected[cut.step - 1 + committed])
                        if recovered.cursor < len(tape):
                            recovered.advance(len(tape))
                        if seal and not recovered.sealed:
                            recovered.seal()
                        self.assertEqual(snapshot(recovered), expected[-1])
                        self.interruptions += 1
        return results

    def test_formation_review_visit_and_expiry(self):
        rows = self.exercise(ledger("bid-only"),
                             Cut(1, Simulator, "_schedule"),
                             Cut(1, funding.Book, "_admit"),
                             Cut(2, Chart, "_observe"),
                             Cut(3, dispatch, "replace", "visited"),
                             Cut(4, funding, "replace", "commitment"))
        self.assertEqual(rows[2].actions, ("visit",))
        self.assertEqual(rows[3].actions, ("retire",))
        self.assertFalse(rows[-1].update.state.occupied)

        # Cancellation both while processing and after activation. The exact
        # deadline wins over an otherwise eligible quote in the same slot.
        for name, step in (("clock-exit", 2), ("split-carry", 3)):
            plan, tape = ledger(name)
            signal = replace(tape[0].signals[0], expires_ms=tape[step - 1].event.receipt_ms)
            tape = (replace(tape[0], signals=(signal,)),) + tape[1:]
            rows = self.exercise((plan, tape), Cut(step, funding, "replace", "commitment"))
            self.assertIn("expire", rows[step - 1].actions)
            self.assertFalse(any(row.fills for row in rows))
        self.assertEqual(self.interruptions, 14)

    def test_activation_fill_protection_and_stop(self):
        # A single JeaFx quote triggers, charges, reads the attached stop
        # and closes. Hit both sides of each operation before publication.
        rows = self.exercise(ledger("through-stop"),
                             Cut(2, dispatch, "replace", "effective_ms"),
                             Cut(2, funding, "reserve"),
                             Cut(3, dispatch, "_working"),
                             Cut(3, funding, "fill"),
                             Cut(3, postings, "replace", "fees"),
                             Cut(3, Account, "stop"),
                             Cut(3, postings, "replace", "gross"))
        self.assertEqual(rows[2].actions, ("entry", "protect", "stop"))
        self.assertIsNotNone(rows[2].update.protected)

        # A market order reserves and fills in the very same update.
        self.exercise(ledger("market-wednesday"),
                      Cut(2, funding, "reserve"), Cut(2, funding, "fill"),
                      Cut(2, Account, "stop"), Cut(3, balances, "replace", "carry"),
                      Cut(5, postings, "replace", "gross"))
        self.assertEqual(self.interruptions, 24)

    def test_partials_financing_and_latch(self):
        rows = self.exercise(ledger("both-capped"),
                             Cut(4, postings, "replace", "gross", 1),
                             Cut(4, postings, "replace", "gross", 2))
        self.assertEqual(rows[-1].update.exited, (11, 11))
        plan, tape = ledger("split-carry")
        # Deepen the final gap so that the residual stop also trips the latch.
        gap = replace(tape[-1].event, bid=BASE + 100, ask=BASE + 110)
        rows = self.exercise((plan, tape[:-1] + (Delivery(gap),)),
                             Cut(2, dispatch, "replace", "effective_ms"),
                             Cut(3, funding, "fill"),
                             Cut(4, postings, "replace", "gross"),
                             Cut(5, balances, "replace", "carry"),
                             Cut(5, balances, "mark"),
                             Cut(7, postings, "replace", "gross"),
                             Cut(7, balances, "replace", "pauses"))
        self.assertTrue(rows[-1].update.state.paused)
        self.exercise(ledger("gap-pause"), Cut(3, balances, "replace", "pauses"))
        rows = self.exercise(overnight("visit-to-target", 600),
                             Cut(6, balances, "replace", "carry"),
                             Cut(7, balances, "replace", "pauses"))
        self.assertTrue(rows[-1].update.state.paused)

        # The second mark on this delivery is the quote after financing.
        # The latch holds on a rebound and resets at the next midnight.
        rows = self.exercise(witness("CL-A", close=False),
                             Cut(13, balances, "replace", "pauses", 2),
                             Cut(14, balances, "replace", "pauses"),
                             Cut(16, balances, "replace", "reference"))
        self.assertEqual([rows[i].update.state.paused for i in (12, 13, 15)],
                         [True, True, False])
        self.assertEqual(self.interruptions, 30)

    def test_time_exit_and_unresolved(self):
        rows = self.exercise(overnight("breaker-gap", 1450),
                             Cut(2, dispatch, "replace", "effective_ms"),
                             Cut(2, funding, "reserve"),
                             Cut(3, funding, "fill"),
                             Cut(4, balances, "replace", "carry"),
                             Cut(5, dispatch, "eligible_close"),
                             Cut(5, postings, "replace", "gross"))
        self.assertGreater(rows[3].update.carry, 0)
        self.assertIn("clock", rows[-1].actions)
        self.exercise(ledger("clock-exit"),
                      Cut(3, funding, "fill"), Cut(4, postings, "replace", "gross"))
        rows = self.exercise(ledger("missing-settlement"), Cut(4, funding, "incident"))
        self.assertIsNone(rows[-1].update.state.equity)
        self.assertEqual(rows[-1].update.state.held, 22)
        self.assertEqual(self.interruptions, 18)

    def test_commit_sync_and_seal(self):
        plan, tape = settled()
        final = len(tape)
        rows = self.exercise((plan, tape),
                             Cut(3, Checkpoint, "_commit"), Cut(3, checkpoint, "_sync"),
                             Cut(final, Chart, "_publish"), Cut(final, checkpoint, "_sync"),
                             Cut(final + 1, Simulator, "require_complete"),
                             Cut(final + 1, Checkpoint, "_commit"),
                             Cut(final + 1, checkpoint, "_sync"), seal=True)
        self.assertIn("entry", rows[2].actions)
        self.assertIn("clock", rows[-2].actions)
        self.assertEqual(self.interruptions, 14)
