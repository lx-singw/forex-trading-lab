"""End-to-end New York break clock and the ordered path after the first V."""

from fractions import Fraction
import unittest

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.five_minute import Candidate
from forex_demo_lab.program23.five_review import compare, run
from forex_demo_lab.program23.ote import Decision, Successor

from .ote_tapes import BASE, END, M, M5, OPEN, at, fixture, midnight


def single(**kwargs):
    return run(*fixture(**kwargs), "ICT-B", "base")


def events(cell, kind):
    return [(row.update.step.event, x) for row in cell.rows if row
            for x in row.events if isinstance(x, kind)]


class PathTests(unittest.TestCase):
    def test_b01_neither_raid_nor_gap_required(self):
        safe = tuple((at(8, 35, ms), 1230, 10) for ms in (5000, 10000, 13000, 30000))
        cell = single(overrides=safe + ((M + 30000, 1230, 10), (END + 60000, 1300, 10)))
        (publication, d), = events(cell, Decision)
        (proof, n), = events(cell, Successor)
        trade, = cell.outcomes
        self.assertEqual((d.morning.j, d.leg.u, d.leg.v), (BASE + 1220, BASE + 1220, BASE + 1410))
        self.assertGreater(min(row.update.step.event.bid for row in cell.rows
                               if hasattr(row.update.step.event, "bid") and
                               midnight() + OPEN <= row.update.step.event.source_ms < d.leg.m.end_ms),
                           d.morning.j)
        self.assertEqual((publication.receipt_ms, trade.activation.source_ms, proof.receipt_ms),
                         tuple(midnight() + END + t for t in (1000, 4000, M5 + 1000)))
        self.assertIsNone(n.area)
        self.assertEqual((trade.signal.limit, trade.reason), (BASE + 1292, "target"))

    def test_b07_later_extension_then_lowest_ask_1280(self):
        pair = compare(*fixture(reach="midpoint", overrides=((at(8, 54), 1270, 10),)),
                       "base", reverse=True)
        match, = pair.matches
        a, b = match.deep, match.midpoint
        (_, successor), = events(pair.deep, Successor)
        self.assertEqual((a.chart.leg.v, successor.n.high), (BASE + 1410, BASE + 1420))
        self.assertEqual((a.signal.limit, b.signal.limit), (BASE + 1267, BASE + 1295))
        self.assertEqual((match.category, match.extreme.ask, match.depth),
                         ("midpoint-only", BASE + 1280, Fraction(130, 230)))
        self.assertEqual((a.reason, a.entry, a.net, b.reason, b.size.steps),
                         ("deadline", None, 0, "target", 20))
        self.assertEqual((a.size.risk, b.size.risk, b.fills[0].price),
                         (Fraction(97, 4), 25, BASE + 1295))
        self.assertEqual(pair.daily_difference, (0, 0, -Fraction("139.60")))

    def test_no_reset_on_equal_v_after_midpoint(self):
        tape = fixture(overrides=((at(8, 43, 10000), 1295, 10), (at(8, 43, 20000), 1410, 10)))
        pair = compare(*tape, "base")
        match, = pair.matches
        a, b = match.deep, match.midpoint
        self.assertEqual((match.category, a.reason, b.reason, b.signal),
                         ("deep-only", "target", "spent-entry", None))
        leg = a.chart.leg
        self.assertEqual(leg.v_quote.source_ms, midnight() + at(8, 43))
        self.assertEqual(leg.midpoint.spent.source_ms - leg.v_quote.source_ms, 10000)
        self.assertEqual(pair.daily_difference, (0, 0, Fraction("181.50")))

    def test_first_touch_in_m_during_proof_or_on_delay_tie(self):
        for stamp, reason in ((at(8, 43, 10000), "spent-entry"),
                              (END, "missed-entry"), (END + 3000, "missed-entry")):
            with self.subTest(stamp=stamp):
                cell = single(overrides=((stamp, 1267, 10),))
                item, = cell.outcomes
                self.assertEqual((item.reason, item.entry, item.activation), (reason, None, None))
                self.assertEqual(item.signal is None, reason == "spent-entry")
                self.assertEqual(cell.state.cash, 10000)

    def test_first_break_ending_at_cutoff_and_one_bucket_late(self):
        a, = single(through=at(10, 25)).outcomes
        b, = single(through=at(10, 30)).outcomes
        self.assertEqual((a.reason, a.signal.expires_ms), ("target", midnight() + at(10, 50)))
        self.assertEqual((b.reason, b.signal), ("no-break", None))

    def test_expiry_before_quote_including_late_batch(self):
        cell = single(reach="neither", overrides=((END + 4 * M5, 1257, 10),))
        item, = cell.outcomes
        self.assertEqual(item.signal.expires_ms, midnight() + at(9, 5))
        self.assertEqual((item.reason, item.entry), ("deadline", None))
        late, = single(delay=4 * M5).outcomes
        self.assertEqual((late.reason, late.signal), ("deadline", None))

    def test_late_break_proof_retains_first_terminal_event(self):
        end = END + 4 * M5
        for delta, reason in ((-1, "target-spent"), (0, "deadline"), (1, "deadline")):
            cell = single(delay=4 * M5 + 2000, reach="neither",
                          overrides=((end + delta, 2000, 10),))
            item, = cell.outcomes
            self.assertEqual((item.reason, item.signal, item.entry), (reason, None, None))

    def test_changing_successor_cannot_rewrite_the_break(self):
        original = single()
        changed = single(overrides=((END + 60000, 1257, 10),))
        cutoff = midnight() + END + 60000

        def prior(cell):
            return tuple(r for r in cell.rows if r.update.step.event.receipt_ms < cutoff)

        self.assertTrue(prior(original) == prior(changed))
        self.assertIsNotNone(events(original, Successor)[0][1].area)
        self.assertIsNone(events(changed, Successor)[0][1].area)
        old, new = original.outcomes[0], changed.outcomes[0]
        self.assertEqual(old.chart.key, new.chart.key)
        self.assertEqual(old.signal, new.signal)
        self.assertEqual(old.activation, new.activation)
        self.assertGreater(old.entry.source_ms, new.entry.source_ms)

    def test_missing_final_proof_and_wrong_family_fail_closed(self):
        study, tape = fixture()
        with self.assertRaises(InputError):
            run(study, tape[:-1], "ICT-B", "base")
        for bad in ("TM-D", "TM-B50", "ICT-A", "B50-ICT"):
            with self.assertRaises(InputError):
                Candidate(study, bad, "base")
