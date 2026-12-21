"""S14. Three consecutive decisions before admission on one common tape."""

from dataclasses import replace
from datetime import date
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import InputError, Watermark
from forex_demo_lab.program23.civil import sessions
from forex_demo_lab.program23.cl_ledger import compare, pair
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.fingerprints import input_digest
from forex_demo_lab.program23.jea_a import Panel

from .cl_tapes import BASE, C, E, HOUR, START, fixture


SOURCE = "09071f04069d7cd9f92b0ad0f1e89a5efb68541ef9d192fa72cf71a7e65ea2d1"
WEEK = 7 * 24 * HOUR


def stream():
    """Keep all quote observations. Batch later proofs at each Friday close."""
    calendar = sessions(date(2000, 5, 1), weeks=8)
    end = calendar[-1].end_ms
    result = []
    cases = (fixture(overrides=((C + 2101, 1140, 16),)),
             fixture("CL-B"), fixture("CL-A", outcome="reject"))
    for i, (panel, tape) in enumerate(cases):
        offset = i * WEEK
        for e in tape:
            if i and e.receipt_ms < panel.sessions[-5].start_ms:
                continue
            receipt = e.receipt_ms + offset
            n = len(result) + 1
            if isinstance(e, Watermark):
                if C + 2 * HOUR < e.until_ms < panel.partition.end_ms:
                    continue
                result.append(replace(e, seq=n, order=n, receipt_ms=receipt,
                                      until_ms=e.until_ms + offset))
            else:
                result.append(replace(e, seq=n, order=n, receipt_ms=receipt,
                                      source_ms=e.source_ms + offset))
    return Panel(calendar, calendar[0].start_ms - 1, START,
                 Partition(end - 1000, end - 1000, end)), tuple(result)


class StreamTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        panel, tape = stream()
        cls.size, cls.source = len(tape), input_digest(tape)
        cls.report = compare(panel, tape, "base")

    @classmethod
    def tearDownClass(cls):
        del cls.report

    def test_three_keys_before_account_filters(self):
        a, b = self.report.a, self.report.b
        self.assertEqual((self.size, self.source), (3986, SOURCE))
        self.assertEqual((a.source_digest, b.source_digest), (SOURCE, SOURCE))
        self.assertEqual(self.report.counts, (("CL-A", 1), ("CL-B", 1), ("neither", 1)))
        decisions = tuple(o.decision for o in a.outcomes)
        self.assertEqual(decisions, tuple(o.decision for o in b.outcomes))
        self.assertEqual(len({d.parent.key for d in decisions}), 3)
        self.assertEqual([d.parent.bar.end_ms for d in decisions], [E, E + WEEK, E + 2 * WEEK])
        self.assertEqual([d.number for d in decisions], [176, 207, 238])
        self.assertEqual([d.choice for d in decisions], ["CL-A", "CL-B", "neither"])
        self.assertEqual([len(d.leg.gaps) for d in decisions], [1, 0, 1])
        self.assertEqual([o.reason for o in a.outcomes], ["spread", "other-branch", "no-block"])
        self.assertEqual([o.reason for o in b.outcomes], ["other-branch", "target", "no-block"])
        # One failed A activation and a later failed A block. Neither
        # supplies B with an additional order.
        for account, number in ((a, 176), (b, 207)):
            self.assertEqual([s.origin for row in account.rows for s in row.execution.signals],
                             [number])
        rejected, = [r for r in a.rows if r.execution.vetoes == ("spread",)]
        q = rejected.update.step.event
        self.assertEqual((q.source_ms, q.ask - q.bid), (C + 2101, 16))
        self.assertFalse(rejected.update.state.occupied)

    def test_equal_exits_and_common_daily_marks(self):
        a, b = self.report.a, self.report.b
        trade = b.outcomes[1]
        self.assertEqual((trade.reserved, trade.touch), (30, "exact"))
        self.assertEqual([(f.kind, f.steps, f.price - BASE) for f in trade.fills],
                         [("entry", 30, 1069), ("first", 15, 1209), ("target", 15, 1450)])
        self.assertEqual((trade.gross, trade.fees, trade.carry, trade.net),
                         (F("78.15"), F("2.10"), 0, F("76.05")))
        self.assertEqual([o.net for o in a.outcomes], [0, 0, 0])
        self.assertEqual([o.net for o in b.outcomes], [0, F("76.05"), 0])
        self.assertEqual((a.state.cash, b.state.cash), (10000, F("10076.05")))
        self.assertEqual(len(a.days), 19)
        self.assertEqual([d.day for d in a.days], [d.day for d in b.days])
        self.assertTrue(all(d.change == 0 for d in a.days))
        self.assertEqual([(d.day, d.change) for d in b.days if d.change],
                         [((C + WEEK) // (24 * HOUR), F("76.05"))])

    def test_withhold_incompatible_evidence(self):
        a, b = self.report.a, self.report.b
        for bad in (replace(b, source_digest="0" * 64), replace(b, profile="adverse"),
                    replace(b, days=b.days[1:]), replace(b, rows=b.rows[:-1])):
            with self.assertRaisesRegex(InputError, "unpaired-cl-input"):
                pair(a, bad)
        rows = list(b.rows)
        i = next(i for i, row in enumerate(rows) if row.events)
        rows[i] = replace(rows[i], events=())
        with self.assertRaisesRegex(InputError, "unpaired-cl-chart"):
            pair(a, replace(b, rows=tuple(rows)))
        with self.assertRaisesRegex(InputError, "unpaired-cl-decisions"):
            pair(a, replace(b, outcomes=b.outcomes[:-1]))
