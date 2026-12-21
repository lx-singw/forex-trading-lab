"""P23-S10. Drive native openings and delayed C00 proofs from raw invented ticks."""

from dataclasses import replace
from datetime import date
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.controls import ControlPlan, Controls
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.events import Clock, InputError, Quote, Watermark


HOUR = 3_600_000
OPEN = 201 * HOUR
NEXT = OPEN + HOUR
END = OPEN + 3 * HOUR
MID = 111000
FRIDAY = date(1970, 1, 9)
MONDAY = date(1970, 1, 12)


def plan(*, sessions=(Session(FRIDAY, 0, END),), funded=OPEN):
    return ControlPlan(policy="C00", profile="base", sessions=sessions,
                       known_ms=-1, funded_ms=funded,
                       partition=Partition(END - HOUR, END - 1000, END))


class Feed:
    """One source sequence for prices and proofs. No signals or levels supplied."""

    def __init__(self, setup=None):
        self.cell = Controls(plan() if setup is None else setup)
        self.tape = []
        # 200 equal bid closes. H201 closes one point higher. Each of the
        # last 14 true ranges spans 50 points, giving a 100-point stop.
        for hour in range(201):
            at = hour * HOUR
            if hour >= 187:
                self.quote(at, MID + 50)
            self.quote(at + 1, MID + (hour == 200))

    def quote(self, when, bid=MID, *, spread=10, receipt=None, **flags):
        n = len(self.tape) + 1
        event = Quote(seq=n, order=n, source_ms=when, bid=bid, ask=bid + spread,
                      receipt_ms=when if receipt is None else receipt, **flags)
        self.tape.append(event)
        return self.cell.push(event)

    def proof(self, until=OPEN, *, receipt=None):
        n = len(self.tape) + 1
        event = Watermark(seq=n, order=n, until_ms=until,
                          receipt_ms=until if receipt is None else receipt)
        self.tape.append(event)
        return self.cell.push(event)


class ClockTests(unittest.TestCase):
    def test_p10_opening_stop_cannot_free_new_cross(self):
        for delayed in (False, True):
            with self.subTest(delayed=delayed):
                run = Feed()
                opening = run.quote(OPEN)
                self.assertEqual((opening.native.entered, opening.update.entered), (22, 0))
                claim = run.proof().decisions[-1]
                self.assertEqual(claim.reading, opening.opening)
                self.assertEqual((claim.reason, claim.expires_ms), ("claim", NEXT))
                entry = run.quote(OPEN + 2001)
                self.assertEqual((entry.update.entered, entry.update.protected), (22, MID - 88))
                run.quote(NEXT - 1, MID - 2)
                # Same source opening. Either the proof or the stop comes first.
                if not delayed:
                    reversal, = run.proof(NEXT).decisions
                gap = run.quote(NEXT, MID - 100)
                self.assertEqual((gap.native.reason, gap.native.exit_kind), ("busy", "stop"))
                self.assertEqual((gap.execution.actions, gap.execution.fills[0].price),
                                 (("stop",), MID - 102))
                self.assertFalse(run.cell.state.occupied)
                if delayed:
                    reversal, = run.proof(NEXT, receipt=NEXT + 1).decisions
                self.assertEqual(reversal.reading, gap.opening)
                self.assertEqual((reversal.reading.previous, reversal.reading.current,
                                  reversal.reading.side), (F(3, 100), F(-3, 100), -1))
                self.assertEqual(reversal.reason, "busy-opening" if delayed else "busy")
                later = run.quote(NEXT + 2002)
                self.assertEqual(later.execution.fills, ())
                self.assertFalse(run.cell.state.occupied)
                self.assertEqual(run.cell.state.cash, F("9973.38"))

    def test_delayed_proof_strict_clocks_and_one_spread_attempt(self):
        for spread in (15, 16):
            with self.subTest(spread=spread):
                run = Feed()
                native = run.quote(OPEN)
                self.assertEqual(native.native.entered, 22)
                # The decision is not available at the nominal hour end.
                self.assertFalse(run.quote(OPEN + 2001).update.state.occupied)
                publication = run.proof(receipt=OPEN + 3000)
                proof = run.tape[-1]
                ready = OPEN + 5000
                self.assertEqual(publication.execution.active.ready_ms, ready)
                self.assertEqual(publication.decisions[-1].bar.published_ms, OPEN + 3000)
                for source, receipt in ((ready - 1, ready - 1), (ready, ready),
                                        (ready, ready + 1)):
                    stale = run.quote(source, receipt=receipt)
                    self.assertEqual(stale.execution.actions, ("wait",))
                indicative = run.quote(ready + 1, tradeable=False)
                self.assertEqual(indicative.execution.actions, ("wait",))
                attempt = run.quote(ready + 1, spread=spread)
                if spread == 15:
                    self.assertEqual(attempt.execution.actions, ("entry", "protect"))
                    self.assertEqual(attempt.execution.fills[0].price, MID + 17)
                else:
                    self.assertEqual((attempt.execution.actions, attempt.execution.vetoes),
                                     (("reject",), ("spread",)))
                before = run.cell.state
                self.assertIsNone(run.cell.push(proof))
                self.assertIsNone(run.cell.push(run.tape[-1]))
                self.assertEqual(run.cell.state, before)
                cheaper = run.quote(ready + 2, spread=9)
                self.assertFalse(cheaper.execution.fills)
                self.assertEqual(run.cell.state.held, 22 if spread == 15 else 0)

    def test_late_batch_releases_only_still_current_opportunity(self):
        run = Feed()
        first = run.quote(OPEN)
        run.quote(NEXT - 1, MID - 2)
        self.assertFalse(run.cell.state.occupied)
        proof = run.proof(NEXT, receipt=NEXT + 5)
        self.assertEqual(len(proof.decisions), 202)
        self.assertEqual({d.reason for d in proof.decisions[:-2]}, {"context"})
        old, fresh = proof.decisions[-2:]
        self.assertEqual((old.reading, old.expires_ms, old.reason),
                         (first.opening, NEXT, "deadline"))
        self.assertEqual((fresh.reading.side, fresh.expires_ms, fresh.reason),
                         (-1, NEXT + HOUR, "claim"))
        self.assertEqual(run.cell.active.signal.origin, fresh.reading.origin)
        opening = run.quote(NEXT + 2006)
        self.assertEqual(opening.opening, fresh.reading)
        self.assertEqual(opening.native.reason, "busy")
        # This reverse signal has 13 × 50 + 3 true-range points. Round
        # 653/7 up to 94 before sizing the short at 25 / (94 + 2 + 7).
        self.assertEqual((fresh.reading.grid, opening.update.entered), (94, 24))
        self.assertEqual((opening.execution.fills[0].price, opening.update.state.stop),
                         (MID - 2, MID + 92))

    def test_exclusive_end_by_receipt_and_proof(self):
        for source, receipt, allowed in ((NEXT - 1, NEXT - 1, True),
                                         (NEXT - 1, NEXT, False), (NEXT, NEXT, False)):
            with self.subTest(source=source, receipt=receipt):
                run = Feed()
                run.proof()
                run.quote(OPEN)
                row = run.quote(source, receipt=receipt)
                self.assertEqual(row.execution.actions,
                                 ("entry", "protect") if allowed else ("expire",))
                self.assertEqual(run.cell.state.held, 22 if allowed else 0)
        run = Feed()
        run.quote(OPEN)
        old = run.proof(OPEN, receipt=NEXT).decisions[-1]
        self.assertEqual((old.reason, old.expires_ms), ("deadline", NEXT))
        self.assertFalse(run.cell.state.occupied)

    def test_scheduled_gap_is_not_an_empty_open_hour(self):
        sessions = (Session(FRIDAY, 0, OPEN), Session(MONDAY, NEXT, END))
        run = Feed(plan(sessions=sessions))
        closing = run.proof().decisions[-1]
        self.assertEqual((closing.reading.side, closing.reason), (1, "no-next-hour"))
        reopen = run.quote(NEXT)
        self.assertEqual(reopen.native.reason, "gap")
        self.assertFalse(reopen.native.attempt)
        self.assertFalse(run.quote(NEXT + 2001).update.state.occupied)
        run.quote(NEXT + HOUR)
        run.proof(END)
        self.assertEqual((run.cell.finish().state.cash, run.cell.state.cash), (10000, 10000))
        # Identical prices without a predeclared closure constitute missing evidence.
        missing = Feed()
        missing.quote(NEXT)
        with self.assertRaisesRegex(InputError, "empty-open-bucket"):
            missing.proof(NEXT)
        self.assertTrue(missing.cell.halted)

    def test_delayed_context_cross_does_not_transfer_into_funding(self):
        run = Feed(plan(funded=NEXT))
        self.assertIsNone(run.quote(OPEN).native)
        release = run.proof(OPEN, receipt=NEXT)
        self.assertEqual((release.decisions[-1].reading.side, release.decisions[-1].reason),
                         (1, "context"))
        self.assertFalse(run.cell.state.occupied)
        opened = run.quote(NEXT)
        self.assertEqual(opened.native.reason, "no-cross")
        self.assertFalse(run.quote(NEXT + 2001).update.state.occupied)

    def test_suffix_cannot_change_published_prefix(self):
        def observe(suffix):
            run = Feed()
            rows = (run.proof(), run.quote(OPEN), run.quote(OPEN + 2001))
            if suffix is not None:
                run.quote(NEXT - 1, suffix)
                run.proof(NEXT)
            return rows

        prefix = observe(None)
        self.assertEqual(prefix[-1].execution.actions, ("entry", "protect"))
        for suffix in (MID + 300, MID - 300):
            self.assertEqual(observe(suffix), prefix)

    def test_coverage_and_clock_faults_prevent_fresh_risk(self):
        run = Feed()
        run.proof()
        run.quote(OPEN)
        with self.assertRaisesRegex(InputError, "ambiguous-deadline"):
            run.quote(NEXT - 1, receipt=NEXT, receipt_error_ms=1)
        self.assertTrue(run.cell.halted)
        self.assertFalse(run.cell.state.held)
        run = Feed()
        run.proof()
        run.quote(OPEN)
        duplicate = run.tape[-1]
        with self.assertRaisesRegex(InputError, "conflicting"):
            run.cell.push(replace(duplicate, ask=duplicate.ask + 1))
        self.assertTrue(run.cell.halted)
        self.assertFalse(run.cell.state.held)

    def test_terminal_proof_cannot_settle_or_publish_past_liability(self):
        setup = replace(plan(), sessions=(Session(FRIDAY, 0, NEXT),),
                        partition=Partition(NEXT - 10000, NEXT - 1000, NEXT))
        run = Feed(setup)
        run.proof()
        run.quote(OPEN)
        run.quote(OPEN + 2001)
        # The last quote is outside the liquidation window. A watermark
        # at the cutoff is only a clock event for this unresolved account.
        terminal = run.proof(NEXT)
        self.assertTrue(run.cell.halted)
        self.assertEqual(terminal.execution.actions, ("unresolved",))
        self.assertEqual(terminal.publication, terminal.execution.publication)
        self.assertIsInstance(terminal.publication.step.event, Clock)
        self.assertEqual((terminal.publication.bars, terminal.decisions), ((), ()))
        self.assertIsNone(terminal.native)
        state = run.cell.state
        self.assertEqual((state.held, state.stop, state.equity), (22, MID - 88, None))
        self.assertEqual((state.cash, state.incidents), (F("9999.23"), ("unresolved-settlement",)))
        with self.assertRaises(InputError):
            run.cell.finish()
        with self.assertRaises(InputError):
            run.quote(NEXT + 1, MID + 500)
        self.assertEqual(run.cell.state, state)
