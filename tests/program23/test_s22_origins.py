"""S22. Change one child fact on a common parent and keep rejected origins."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.breaker_review import compare
from forex_demo_lab.program23.events import Watermark

from .breaker_tapes import BASE, END, EXIT, M5, M15, ROLLOVER, V, fixture


class OriginTests(unittest.TestCase):
    def test_m5_gap_survives_a_superseded_m15_candle(self):
        report = compare(*fixture(overrides=((V - M5 + 30000, 1440, 10),)), "base")
        m, = report.matches
        self.assertEqual((m.raw, m.funded), (("TM-D",), ("TM-D",)))
        self.assertEqual(m.b.reason, "superseded-k")
        self.assertEqual(m.b50.reason, m.b.reason)
        self.assertEqual(m.d.net, F("97.41"))
        self.assertIsNone(report.first_exclusion)

    def test_m15_reversal_survives_equality_at_the_later_gap_edge(self):
        edits = ((END - M5 + 10000, 1360, 10),)
        report = compare(*fixture(overrides=edits), "base")
        m, = report.matches
        self.assertEqual(m.raw, ("TM-B", "TM-B50"))
        self.assertEqual(m.funded, m.raw)
        self.assertEqual((m.d.reason, m.d.net), ("no-gap", 0))
        self.assertEqual((m.b.net, m.b50.net), (F("69.29"),) * 2)
        self.assertEqual(m.origin.contact, m.d.chart.origin.contact)

    def test_shared_parent_rejection_stays_in_all_three_denominators(self):
        # The first bid at the block before T confirmation spends this parent.
        edits = ((ROLLOVER + M5, 1380, 10),)
        panel, tape = fixture(overrides=edits)
        report = compare(panel, tape, "base")
        m, = report.matches
        self.assertEqual(m.origin.reason, "early-return")
        self.assertEqual((m.raw, m.funded, m.depth), ((), (), None))
        self.assertEqual([o.reason for o in (m.b, m.b50, m.d)], ["early-return"] * 3)
        self.assertEqual(report.b_minus_b50, (0, 0, 0))
        self.assertEqual(report.b_minus_d, (0, 0, 0))

    def test_batched_reversal_and_later_touch_never_borrow_the_next_close(self):
        panel, tape = fixture(overrides=((EXIT, 1500, 10),))
        # Withhold only the watermark at 09:45. Both decisions become known
        # at 09:50, after the chart returns to both limits. The original clocks
        # and the missed first visit are still visible.
        events = tuple(e for e in tape if not isinstance(e, Watermark) or e.until_ms != END)
        events = tuple(replace(e, order=i, seq=i) for i, e in enumerate(events, 1))
        report = compare(panel, events, "base")
        m, = report.matches
        self.assertEqual(m.raw, ("TM-B", "TM-B50", "TM-D"))
        for o in (m.b, m.b50, m.d):
            self.assertEqual(o.reason, "missed-entry")
            self.assertEqual(o.signal.watch_ms, END)
            self.assertFalse(o.entry or o.activation or o.net)
        self.assertEqual(m.b.chart.m.published_ms, END + M5 + 100)
        self.assertEqual(m.b.signal.limit, BASE + 1460)
        self.assertEqual(m.b.signal.expires_ms, END + 4 * M15)
