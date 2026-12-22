"""S19. Original daily objective, exclusive New York cutoffs and causal evidence."""

from dataclasses import replace
from datetime import timedelta
import unittest

from forex_demo_lab.program23.events import InputError, Quote
from forex_demo_lab.program23.judas_review import contrast, run

from .judas_tapes import ASIA, BASE, DAY, END, M15, at, fixture, midnight
from .test_s19_chart import paths


class TimingTests(unittest.TestCase):
    def test_d08_five_is_too_late_and_asian_edge_cannot_replace_daily_target(self):
        for short in (False, True):
            for second, proofs in ((at(4, 30), ((at(4, 45), M15),)), (at(4, 45), ())):
                events = paths(short=short, second=second, proofs=proofs)
                self.assertEqual(events[-1].reason, "late-publication")
                self.assertFalse(any(p.proposal() for p in events))
            item = run(*fixture(short=short), "base").outcomes[-1]
            edge = item.path.low if short else item.path.high
            self.assertEqual(item.signal.target, BASE + (1000 if short else 2000))
            self.assertNotEqual(item.signal.target, edge)
            self.assertEqual(item.terms.target, BASE + (1010 if short else 2000))
            spent = paths(short=short, reference=(1450, 800, 1350))[-1]
            self.assertEqual(spent.reason, "target-spent")
            self.assertEqual(spent.witness.source_ms, midnight() + ASIA + M15)
            self.assertEqual(spent.witness.bid, spent.plan.target)
            self.assertIsNone(spent.proposal())

    def test_last_millisecond_must_also_clear_the_delay(self):
        cutoff = at(5)
        ticks = ((cutoff - 1, 1390, 10), (cutoff, 1390, 10))
        for lead in (2001, 2002):
            tape = fixture(second=at(4, 30), proofs=((at(4, 45), M15 - lead),),
                           overrides=ticks)
            result = run(*tape, "base").outcomes[-1]
            self.assertEqual(result.signal.expires_ms, midnight() + cutoff)
            self.assertEqual(result.ready_ms, midnight() + cutoff - lead + 2000)
            if lead == 2001:
                self.assertEqual(result.reason, "deadline")
                self.assertFalse(result.fills)
            else:
                self.assertEqual(result.entry.receipt_ms, midnight() + cutoff - 1)
                self.assertEqual(result.reason, "target")

    def test_partition_can_expire_a_waiting_decision_or_prevent_publication(self):
        study, tape = fixture()
        for lag, reason in ((1000, "entry-cutoff"), (4000, "deadline")):
            cutoff = midnight() + END + lag
            early = replace(study, partition=replace(study.partition, last_entry_ms=cutoff))
            item = run(early, tape, "base").outcomes[-1]
            self.assertEqual(item.reason, reason)
            self.assertEqual(bool(item.signal), lag == 4000)
            self.assertFalse(item.fills)

    def test_expiry_precedes_new_prices_while_s_is_unpublished(self):
        cutoff = END + M15
        for bid in (1390, 1450, 2000):
            item = paths(proofs=((END, M15 + 1000),), overrides=((cutoff, bid, 10),))[-1]
            self.assertEqual(item.reason, "late-publication")
            self.assertIsNone(item.witness)
            self.assertIsNone(item.proposal())

        def overlap(q):
            if type(q) is Quote and q.source_ms == midnight() + cutoff:
                return replace(q, source_ms=q.source_ms - 1, receipt_error_ms=1)
            return q

        with self.assertRaisesRegex(InputError, "ambiguous-deadline"):
            paths(proofs=((END, M15 + 1000),), edit=overlap)

    def test_unknown_opening_cannot_be_resolved_by_the_same_bid_hitting_t(self):
        with self.assertRaisesRegex(InputError, "unsupported-midnight-open"):
            paths(opening_lag=1, opening=2000)

    def test_only_future_receipts_change_when_outcome_changes(self):
        win, loss = (run(*fixture(outcome=o), "adverse") for o in ("target", "gap"))
        a, b = win.outcomes[-1], loss.outcomes[-1]
        self.assertNotEqual(win.source_digest, loss.source_digest)
        self.assertEqual(a.entry, b.entry)
        self.assertTrue(win.rows[:a.entry.order] == loss.rows[:b.entry.order])
        self.assertGreater(a.net, 0)
        self.assertLess(b.net, 0)

    def test_shared_leading_holiday_is_kept_in_both_accounts(self):
        study, tape = fixture(day=DAY + timedelta(days=1))
        holiday = DAY - timedelta(days=1)
        panel = replace(study, holidays=(holiday,))
        report = contrast(panel, tape, panel, tape, "base")
        self.assertEqual([m.day for m in report.matches], [holiday, DAY, DAY + timedelta(days=1)])
        self.assertEqual(report.matches[0].funded, "neither")
        self.assertEqual(report.matches[1].judas.reason, "prior-holiday")
        with self.assertRaisesRegex(InputError, "incompatible-contrast"):
            contrast(panel, tape, study, tape, "base")
