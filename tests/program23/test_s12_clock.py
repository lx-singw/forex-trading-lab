"""First eligible ICT-C and C+1h M5 evidence, activation, expiry and liquidation."""

from copy import deepcopy
from dataclasses import replace
from datetime import date, time
import unittest

from forex_demo_lab.program23 import Quote
from forex_demo_lab.program23.civil import NY, UTC, civil_ms
from forex_demo_lab.program23.silver import Silver

from .ict_tapes import BASE, DAY, M5, at, bars, fixture


PRIMARY = "ICT-C"
DELAYED = "ICT-C+1h"


class ClockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefixes = {}
        cls.addClassCleanup(cls.prefixes.clear)

    def path(self, quotes, proofs, *, policy=PRIMARY, day=DAY, short=False, profile="base",
             lagged=None):
        study, tape = fixture(quotes=quotes, proofs=proofs, short=short, day=day)
        midnight = civil_ms(day, time(), NY)
        # Share only an identically replayed context, never an active window.
        cut = midnight + min(quotes[0][0], at(9, 55) if policy == PRIMARY else at(15))
        key = day, policy, profile, short, cut
        if key not in self.prefixes:
            cell = Silver(study, policy=policy, profile=profile)
            prefix = tuple(e for e in tape if e.receipt_ms < cut)
            for e in prefix:
                cell.push(e)
            self.prefixes[key] = study, prefix, cell
        reference, prefix, old = self.prefixes[key]
        self.assertTrue(study == reference and prefix == tape[:len(prefix)])
        cell = deepcopy(old)
        rows = {}
        for e in tape[len(prefix):]:
            offset = e.receipt_ms - midnight
            if offset == lagged and isinstance(e, Quote):
                e = replace(e, source_ms=e.source_ms - 1)
            self.assertNotIn(offset, rows)
            rows[offset] = cell.push(e)
        self.assertFalse(cell.finish().occupied)
        return rows

    def test_c01_crossing_triple_and_first_inside_publication(self):
        # The straddling triple really is directional and separated by 30.
        lead = bars(at(9, 55), ((1260, 1300, 1250, 1270),))
        end = at(10, 15)
        quotes = lead + bars(at(10)) + tuple((end + n, 1490, 10) for n in (2099, 2100, 2101))
        rows = self.path(quotes, ((at(10, 10), 100), (end, 100)))
        proof = rows[at(10, 10) + 100]
        self.assertFalse(proof.attempts or proof.update.state.occupied)
        p, m, n = proof.execution.publication.bars[-3:]
        self.assertEqual([(g.bars, reason) for g, reason in proof.ignored],
                         [((p, m, n), "straddled")])
        self.assertGreater(m.close, m.open)
        self.assertEqual(n.low - p.high, 30)
        a, = rows[end + 100].attempts
        self.assertFalse(a.vetoes)
        self.assertEqual([b.start_ms for b in a.gap.bars],
                         [a.window.start_ms + i * M5 for i in range(3)])
        self.assertEqual(a.gap.bars[-1].end_ms, a.window.start_ms + 3 * M5)
        for lag in (100, 2099, 2100):
            self.assertEqual(rows[end + lag].update.state.waiting, a.number)
            self.assertFalse(rows[end + lag].update.state.reserved)
        ticket = rows[end + 2101].execution.active
        self.assertEqual((ticket.terms.plan.entry - BASE, ticket.terms.plan.stop - BASE,
                          ticket.terms.target - BASE), (1450, 1319, 2000))

    def test_c02_opposite_ignored_without_morning_raid(self):
        # The pre-open tape is flat. No pivot pair is needed for C.
        shape = ((1470, 1510, 1460, 1480), (1480, 1490, 1390, 1400), (1400, 1410, 1360, 1390),
                 (1390, 1500, 1380, 1480), (1480, 1550, 1450, 1490))
        end = at(10, 25)
        quotes = bars(at(10), shape) + ((end + 2101, 1490, 10),)
        rows = self.path(quotes, ((at(10, 15), 100), (end, 100)))
        proof = rows[at(10, 15) + 100]
        p, m, n = proof.execution.publication.bars[-3:]
        self.assertEqual([(g.bars, reason) for g, reason in proof.ignored],
                         [((p, m, n), "opposite")])
        self.assertTrue(m.close < m.open and n.high < p.low)
        self.assertFalse(proof.attempts or proof.update.state.occupied)
        a, = rows[end + 100].attempts
        self.assertEqual((a.gap.side, a.gap.near - BASE, a.gap.anchor - BASE), ("buy", 1450, 1360))
        self.assertEqual(a.gap.bars[0], n)
        self.assertTrue(rows[end + 2101].update.state.reserved)

    def test_c05_signal_proof_and_activation_deadlines(self):
        cutoff = at(11)
        close = cutoff - M5
        # A last bar ending at the cutoff cannot place an order.
        late = self.path(bars(at(10, 45)) + ((cutoff + 2101, 1490, 10),), ((cutoff, 100),))
        self.assertEqual(late[cutoff + 100].attempts[0].vetoes, ("deadline",))
        self.assertFalse(any(r.update.state.occupied for r in late.values()))
        for delta in (-1, 0, 1):
            with self.subTest(delta=delta):
                # The triple ends at 10:55. Delay its proof until the final millisecond or later.
                rows = self.path(bars(at(10, 40)) + ((cutoff + 3000, 1490, 10),),
                                 ((close, M5 + delta),))
                evidence = rows[cutoff + delta]
                self.assertEqual(evidence.attempts[0].vetoes, () if delta < 0 else ("deadline",))
                self.assertEqual(bool(evidence.update.state.waiting), delta < 0)
                self.assertFalse(any(r.update.state.reserved for r in rows.values()))
                # With timely evidence only the strictly earlier activation succeeds.
                rows = self.path(bars(at(10, 40)) + ((cutoff + delta, 1490, 10),), ((close, 100),))
                self.assertTrue(rows[close + 100].update.state.waiting)
                self.assertEqual(bool(rows[cutoff + delta].update.state.reserved), delta < 0)
                self.assertFalse(any(r.execution.fills for r in rows.values()))

    def test_c06_only_both_clocks_before_expiry_can_fill(self):
        end, cutoff = at(10, 15), at(11)
        for delta, lagged in ((-1, None), (0, None), (1, None), (0, cutoff)):
            with self.subTest(delta=delta, lagged=lagged):
                quotes = bars(at(10)) + ((end + 2101, 1490, 10), (cutoff + delta, 1440, 10),
                                         (at(11, 1), 1440, 10), (at(11, 20), 2000, 10))
                rows = self.path(quotes, ((end, 100),), lagged=lagged)
                self.assertEqual(rows[end + 2101].update.state.reserved, 17)
                execution = rows[cutoff + delta].execution
                if delta < 0:
                    self.assertEqual(execution.actions, ("entry", "protect"))
                    self.assertEqual(rows[at(11, 1)].update.state.held, 17)
                    self.assertEqual(rows[at(11, 20)].execution.fills[0].kind, "target")
                else:
                    self.assertIn("expire", execution.actions)
                    self.assertEqual(execution.vetoes, ("deadline",))
                    self.assertFalse(any(r.execution.fills for r in rows.values()))

    def test_c08_delayed_expiry_before_1600_and_protection_before_clock(self):
        end, cutoff = at(15, 15), at(16)
        prefix = bars(at(15)) + ((end + 2101, 1490, 10),)
        for short, profile in ((False, "base"), (True, "adverse")):
            def delayed(tail):
                return self.path(prefix + tail, ((end, 100),), policy=DELAYED,
                                 short=short, profile=profile)

            pending = delayed(((cutoff, 1440, 10),))
            expiry = pending[cutoff].execution
            self.assertTrue(expiry.before.reserved)
            self.assertIn("expire", expiry.actions)
            self.assertFalse(expiry.fills or expiry.active)
            for bid, reason, buy_price, sell_price in ((1310, "stop", 1308, 1705),
                                                       (2010, "target", 2000, 1010),
                                                       (1490, "clock", 1488, 1525)):
                with self.subTest(short=short, reason=reason):
                    rows = delayed(((cutoff - 1, 1440, 10), (cutoff, bid, 10)))
                    self.assertEqual(rows[cutoff - 1].update.entered, 16 if short else 17)
                    closing = rows[cutoff].execution
                    fill, = closing.fills
                    self.assertEqual((fill.kind, fill.price - BASE),
                                     (reason, sell_price if short else buy_price))
                    self.assertFalse(closing.active or closing.update.state.occupied)

    def test_all_six_hours_follow_new_york_in_winter_and_summer(self):
        for day, offset in ((date(2000, 2, 8), 5), (date(2000, 6, 6), 4)):
            for policy, hours in ((PRIMARY, (3, 10, 14)), (DELAYED, (4, 11, 15))):
                with self.subTest(day=day, policy=policy):
                    quotes = tuple(q for h in hours for q in bars(at(h)) + ((at(h, 15) + 2101, 1490, 10),))
                    rows = self.path(quotes, tuple((at(h, 15), 100) for h in hours),
                                     day=day, policy=policy)
                    self.assertEqual(sum(len(r.attempts) for r in rows.values()), 3)
                    for h in hours:
                        a, = rows[at(h, 15) + 100].attempts
                        start = civil_ms(day, time(h + offset), UTC)
                        self.assertEqual((a.window.start_ms, a.deadline_ms), (start, start + 12 * M5))
                        self.assertTrue(rows[at(h, 15) + 2101].update.state.reserved)
                        self.assertIn("expire", rows[at(h + 1)].execution.actions)
