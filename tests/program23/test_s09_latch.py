"""CL/E08 and JEA/X12. Reach the exact pause witnesses through actual fills."""

from datetime import date
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23 import Clock, Quote
from forex_demo_lab.program23.balances import DAY_MS
from forex_demo_lab.program23.checkpoint import Checkpoint, Delivery, Plan
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.simulation import Partition, Signal


MON, THU, FRI = (n * DAY_MS for n in (4, 7, 8))


def witness(policy, *, close):
    """Synthetic posting slices with no claim of complete chart coverage."""
    end = FRI + 300000
    plan = Plan(policy, "base", sessions=(Session(date(1970, 1, 5), MON, end),),
                frames=("H4",), known_ms=MON - 1, partition=Partition(FRI + 30000, FRI + 60000, end))
    split = policy == "CL-A"

    def setup(origin, expiry=FRI + 10000):
        return Signal(origin, "buy", anchor=110892 if split else 110890,
                      limit=110990 if split else 111000, target=113000, expires_ms=expiry)

    def tick(seq, order, at, bid, *signals):
        return Delivery(Quote(seq=seq, order=order, receipt_ms=at, source_ms=at,
                              bid=bid, ask=bid + 10), signals=signals)

    tape = []
    # Each day buys 0.20 at 111000. Monday and Tuesday each lose USD 70
    # including the slipped gap and fees. Wednesday earns USD 140 on the
    # liquidation mark, including a CL half exit at 111218.
    for i in range(3):
        now = MON + i * DAY_MS
        last = 110659 if i < 2 else (112198 if split else 111709)
        tape.append(Delivery(Clock(seq=i + 1, order=4 * i + 1, receipt_ms=now),
                             signals=(setup(i + 1, now + 10000),)))
        for j, bid in enumerate((111040, 110990, last), 1):
            tape.append(tick(3 * i + j, 4 * i + j + 1, now + 2000 + j, bid))

    trigger = tick(10, 13, THU, 111207 if split else 111218)
    recovered = tick(11, 14, THU + 1, 111807 if split else 111568, setup(4), setup(5))
    tape.extend((trigger, recovered, trigger))
    if close:
        tape.append(tick(12, 15, THU + 2, 113000))
        tape.append(Delivery(Clock(seq=4, order=16, receipt_ms=THU + 3), signals=(setup(6),)))
        tape.append(Delivery(Clock(seq=5, order=17, receipt_ms=FRI),
                             signals=tuple(setup(i) for i in (4, 5, 6, 7))))
    else:
        midnight = Delivery(Clock(seq=4, order=15, receipt_ms=FRI))
        tape.extend((midnight, midnight))
    return plan, tuple(tape)


class LatchTests(unittest.TestCase):
    def test_exact_threshold_and_protected_recovery(self):
        for policy, stop, held, recovered, single in (
            ("CL-A", 110891, 10, 9960, F("0.30")),
            ("JEA-A", 110889, 20, 9970, F("0.60")),
        ):
            with self.subTest(policy=policy), TemporaryDirectory(dir="/tmp") as tmp:
                args = (Path(tmp), *witness(policy, close=False))
                with Checkpoint.create(*args) as cp:
                    cp.advance(13)
                    self.assertEqual([cp.results[i].update.state.equity for i in (3, 7, 11)],
                                     [9930, 9860, 10000])
                    self.assertEqual(cp.results[-1].actions, ("roll", "pause"))
                    self.assertEqual((cp.state.reference, cp.state.equity), (10000, 9900))
                    self.assertEqual((cp.state.held, cp.state.stop), (held, stop))
                    self.assertEqual(cp.state.carry, 3 * single)
                    latched = cp.state
                with Checkpoint.resume(*args) as cp:
                    self.assertEqual(cp.state, latched)
                    cp.advance(1)
                    self.assertEqual(cp.results[-1].blocked, (4, 5))
                    self.assertEqual((cp.state.paused, cp.state.equity), (True, recovered))
                    self.assertEqual((cp.state.held, cp.state.stop), (held, stop))
                    prior = cp.state
                with Checkpoint.resume(*args) as cp:
                    cp.advance(1)
                    self.assertIsNone(cp.results[-1])
                    self.assertEqual(cp.state, prior)
                    cp.advance(1)
                    self.assertEqual((cp.state.paused, cp.state.pauses), (False, 1))
                    self.assertEqual((cp.state.held, cp.state.stop), (held, stop))
                    self.assertEqual((cp.state.reference, cp.state.equity),
                                     (recovered, recovered - single))
                    self.assertEqual(cp.state.carry, 4 * single)
                    reset = cp.state
                with Checkpoint.resume(*args) as cp:
                    cp.advance(1)
                    self.assertIsNone(cp.results[-1])
                    self.assertEqual(cp.state, reset)

    def test_pause_blocks_flat_risk_and_spent_origins(self):
        for policy in ("CL-A", "JEA-A"):
            with self.subTest(policy=policy), TemporaryDirectory(dir="/tmp") as tmp:
                args = (Path(tmp), *witness(policy, close=True))
                with Checkpoint.create(*args) as cp:
                    cp.advance(16)
                    self.assertEqual(cp.results[-1].actions, ("target",))
                    self.assertGreater(cp.state.equity, 10000)
                    self.assertTrue(cp.state.paused)
                    self.assertFalse(cp.state.occupied)
                with Checkpoint.resume(*args) as cp:
                    cp.advance(1)
                    self.assertEqual(cp.results[-1].update.rejection, "paused")
                    self.assertFalse(cp.state.occupied)
                with Checkpoint.resume(*args) as cp:
                    cp.advance(1)
                    self.assertFalse(cp.state.paused)
                    self.assertEqual(cp.results[-1].blocked, (4, 5, 6))
                    self.assertEqual(cp.state.waiting, 7)
