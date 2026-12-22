"""G3 native differential checks on the same invented prefix as the adapted books."""

from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.jea_a import Panel
from forex_demo_lab.program23.panel import PROFILES, REFERENCES, reference

from . import challenger_tapes, control_tapes
from .g3_ledger import audit
from .test_s10_comparison import check_frozen as baseline
from .test_s25_native import check_frozen as challenger


def paired(p, cost, source):
    plan, tape = source
    c = Panel(plan.sessions, plan.known_ms, plan.funded_ms, plan.partition)
    report = reference(p, cost, c, tape)
    if p == "C00":
        baseline(report)
    elif p != "CASH":
        challenger(report, restart=True)
    audit(p, cost, report.rows, funded_ms=c.sessions[0].start_ms, events=tape)
    return report


class ParityTests(unittest.TestCase):
    def test_directions_costs_and_marks(self):
        for side in (1, -1):
            for cost in PROFILES:
                first = 111068
                source = challenger_tapes.fixture(side=side)
                fingerprints = set()
                slip, fee, steps = (2, 7, 22) if cost == "base" else (5, 10, 21)
                for p in REFERENCES:
                    with self.subTest(p=p, side=side, cost=cost):
                        r = paired(p, cost, source)
                        fingerprints.add(r.source_digest)
                        self.assertEqual((r.scheduled, r.observed), (2, 2))
                        if p in ("CASH", "C03"):
                            self.assertEqual((r.state.cash, r.final.state.cash, r.state.fees),
                                             (10000, 10000, 0))
                            self.assertFalse(any(x.decision.reading.side for x in r.pairs))
                            continue
                        a, b = r.pairs
                        self.assertEqual((a.decision.reading.side, b.decision.reading.side), (side, 0))
                        self.assertEqual((a.native.steps, a.common.steps), (steps, steps))
                        delta = a.common.attempt.receipt_ms - a.native.attempt.receipt_ms
                        self.assertEqual((delta, a.decision.bar.published_ms - r.plan.funded_ms),
                                         (2101, 100))
                        self.assertEqual((a.native.exit_kind, a.common.exit_kind), ("target", "target"))
                        entry = first + (10 if side == 1 else 0) + side * slip
                        lots = F(steps, 100)
                        self.assertEqual(a.common.entry, entry)
                        self.assertEqual(a.common.mark, 10000 - lots * (10 + 2 * slip + fee))
                        vote = p in ("UNANIMOUS", "AGREE2")
                        floor = vote and cost == "adverse"
                        spread = 12 if floor else 10
                        self.assertEqual(a.native.mark, 10000 - lots * (spread + slip + F(fee, 2)))
                        self.assertEqual(a.native.entry, entry + (spread - 10 if side == 1 else 0))
                        self.assertEqual(a.common.net, (200 - fee) * lots)
                        self.assertEqual(a.native.net, a.common.net)
                        if floor and side == 1:
                            expected = ("spread-floor", "timing", "entry", "margin", "mark",
                                        "exit_quote", "exit_price")
                        elif floor:
                            expected = ("spread-floor", "timing", "margin", "mark", "exit_quote")
                        else:
                            expected = ("timing", "margin", "mark") if vote else ("timing", "mark")
                        self.assertEqual(a.differences, expected)
                        self.assertEqual(r.daily_equity[0][1], 10000 + a.common.net)
                self.assertEqual(len(fingerprints), 1)

    def test_reentry_abstention_and_spread(self):
        for cost in PROFILES:
            for side in (1, -1):
                src = challenger_tapes.fixture(pattern="reversion", side=side)
                direct, selector, filtered = (paired(p, cost, src) for p in ("C03", "C04", "C05"))
                self.assertEqual(direct.pairs[0].common, selector.pairs[0].common)
                self.assertEqual(direct.pairs[0].decision.reading.side, side)
                self.assertFalse(filtered.pairs[0].common.attempt)
            for p in REFERENCES[1:]:
                src = challenger_tapes.fixture(pattern="reversion" if p == "C03" else "all",
                                               spread=16)
                r = paired(p, cost, src)
                a = r.pairs[0]
                self.assertEqual((a.native.reason, a.common.reason), ("spread", "spread"))
                self.assertFalse(r.state.occupied or r.state.fees or r.final.state.fees)

    def test_daily_room_and_pause(self):
        for gap in (110680, 110600):
            r = paired("C00", "base", control_tapes.two_crosses(gap=gap))
            loss, next_hour = r.pairs
            self.assertLess(loss.common.net, -25)
            self.assertEqual(loss.native.net, loss.common.net)
            if gap == 110680:
                self.assertEqual(loss.common.net, F("-89.98"))
                self.assertEqual((next_hour.native.budget, next_hour.common.budget),
                                 (F("9910.02") / 400, F("10.02")))
                self.assertEqual((next_hour.native.steps, next_hour.common.steps), (15, 6))
                self.assertEqual(r.state.cash, F("9908.76"))
            else:
                self.assertTrue(r.state.paused)
                self.assertEqual((next_hour.common.reason, next_hour.common.attempt),
                                 ("paused", None))
