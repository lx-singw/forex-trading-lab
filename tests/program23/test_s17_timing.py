"""S17. Source, receipt, publication and expiry are different clocks."""

from copy import deepcopy
from dataclasses import replace
import unittest

from forex_demo_lab.program23.events import InputError, Quote
from forex_demo_lab.program23.turtle_review import run

from .test_s17_accounts import fills, play, prefix, quote
from .turtle_tapes import BREACH, CONTACT, M5, OPEN, RAID, RETURN, at, fixture, midnight


CONTROL = "ICT-G-return"


def suffix(changes, edit):
    """Retain the identical admitted prefix, change only specified quote clocks."""
    study, tape = fixture(overrides=changes)
    reference, prior, original, rows = prefix("ICT-G", "base", False)
    if study != reference or tape[:len(prior)] != prior:
        raise AssertionError("different pre-open history")
    cell = deepcopy(original)
    for event in tape[len(prior):]:
        if type(event) is Quote:
            event = edit(event, event.source_ms - midnight())
        rows += (cell.push(event),)
    cell.finish()
    return rows


def waiting(start):
    return tuple((start + ms, 1220, 10) for ms in (70000, 72000, 73000, 120000, 240000))


class TimingTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_open_quote_can_trigger_before_previous_m5_finality(self):
        changes = ((OPEN, 1195, 10), (OPEN + 2000, 1194, 10), (OPEN + 2001, 1190, 10))
        rows, _, _ = play(overrides=changes)
        start = quote(rows, OPEN)
        self.assertLess(start.update.step.final_before_ms, midnight() + OPEN)
        self.assertEqual([p.stage for p in start.events], ["map", "contact"])
        p = start.events[-1]
        self.assertEqual(p.contact, p.breach)
        self.assertEqual(p.contact, start.update.step.event)
        self.assertEqual(start.execution.active.ready_ms, midnight() + OPEN + 2000)
        self.assertEqual(quote(rows, OPEN + 2000).execution.actions, ("wait",))
        self.assertEqual(quote(rows, OPEN + 2001).execution.actions, ("entry", "protect"))
        self.assertEqual(fills(rows)[0], ("entry", 1202, 40))

    def test_breach_does_not_start_delay_and_both_clocks_must_clear_it(self):
        def lag(q, offset):
            delay = {CONTACT: 1500, CONTACT + 3000: 600, CONTACT + 3500: 150}.get(offset, 0)
            return replace(q, receipt_ms=q.receipt_ms + delay)

        rows = suffix(((CONTACT + 3500, 1189, 10), (CONTACT + 3700, 1188, 10)), lag)
        self.assertFalse(quote(rows, BREACH).execution.signals)
        self.assertEqual(quote(rows, CONTACT).execution.active.ready_ms,
                         midnight() + CONTACT + 3500)
        for delay in (2000, 3000, 3500):
            self.assertEqual(quote(rows, CONTACT + delay).execution.actions, ("wait",))
        self.assertEqual(quote(rows, CONTACT + 3700).execution.actions, ("entry", "protect"))
        self.assertEqual(fills(rows)[0][1], 1200)

    def test_uncertain_actionable_quote_fails_closed(self):
        def ambiguous(q, offset):
            if offset == CONTACT + 2001:
                return replace(q, source_error_ms=1, receipt_ms=q.receipt_ms + 1)
            return q

        with self.assertRaisesRegex(InputError, "ambiguous-readiness"):
            suffix(((CONTACT + 2001, 1190, 10),), ambiguous)

    def test_strict_first_recovery_and_new_processing_delay(self):
        for short in (False, True):
            changes = ((RETURN, 1220, 10), (RETURN + 4000, 1228, 10),
                       (RETURN + 4001, 1230, 10))
            rows, _, _ = play(CONTROL, short=short, overrides=changes)
            self.assertIsNone(quote(rows, RETURN).execution.active)
            cross = quote(rows, RETURN + 2000)
            self.assertEqual(cross.events[0].stage, "recovery")
            self.assertEqual(cross.execution.active.ready_ms, midnight() + RETURN + 4000)
            for delay in (3000, 4000):
                self.assertEqual(quote(rows, RETURN + delay).execution.actions, ("wait",))
            self.assertEqual(quote(rows, RETURN + 4001).execution.actions, ("entry", "protect"))
            self.assertEqual(fills(rows)[0], ("entry", 1768 if short else 1242, 24))

    def test_return_must_hold_without_a_recross_retry(self):
        for short in (False, True):
            for bid, why in ((1220, "lost-recovery"), (1219, "lost-recovery"),
                             (1150, "far-edge"), (1320, "reached-k"), (2000, "target-spent")):
                rows, state, _ = play(CONTROL, short=short, overrides=((RETURN + 1000, bid, 10),))
                self.assertEqual(quote(rows, RETURN + 1000).veto, why)
                self.assertEqual(sum(len(r.execution.signals) for r in rows), 1)
                self.assertEqual((state.occupied, state.cash, fills(rows)), (False, 10000, []))

    def test_contact_and_no_return_are_retained(self):
        rows, _, _ = play(CONTROL, overrides=waiting(RAID))
        end = quote(rows, RAID + M5)
        path, = end.events
        self.assertEqual(path.reason, "no-recovery")
        self.assertEqual(path.contact.source_ms, midnight() + CONTACT)
        self.assertFalse(any(r.execution.signals for r in rows))
        self.assertFalse(fills(rows))

    def test_original_bucket_and_1030_are_exclusive(self):
        for start in (RAID, at(10, 25)):
            end = start + M5
            for lead in (2001, 2002):
                changes = waiting(start) + ((end - lead, 1225, 10), (end - 1, 1230, 10))
                rows, _, _ = play(CONTROL, through=start, overrides=changes)
                trigger = quote(rows, end - lead)
                self.assertEqual(trigger.execution.active.signal.expires_ms, midnight() + end)
                last = quote(rows, end - 1)
                if lead == 2001:
                    self.assertEqual(last.execution.actions, ("wait",))
                    self.assertEqual(quote(rows, end).execution.vetoes, ("deadline",))
                    self.assertFalse(fills(rows))
                else:
                    self.assertEqual(last.execution.actions, ("entry", "protect"))
                    self.assertEqual(fills(rows)[0], ("entry", 1242, 24))

    def test_late_breach_and_contact_cannot_restart_the_clock(self):
        end = RAID + M5
        delayed = tuple((RAID + ms, 1260, 10) for ms in (
            5000, 10000, 12000, 13000, 30000, 70000, 72000, 73000, 120000, 240000))
        changes = delayed + ((end - 1000, 1195, 10),)
        rows, _, _ = play(overrides=changes)
        start = quote(rows, end - 1000)
        self.assertEqual(start.execution.active.ready_ms, midnight() + end + 1000)
        self.assertEqual(quote(rows, end).execution.vetoes, ("deadline",))
        self.assertFalse(fills(rows))

        def late(q, offset):
            return replace(q, receipt_ms=midnight() + end) if offset == end - 1000 else q

        rows = suffix(changes, late)
        missed = quote(rows, end - 1000)
        self.assertEqual(missed.events[0].reason, "late-breach")
        self.assertFalse(any(r.execution.signals for r in rows))
        self.assertFalse(fills(rows))

    def test_earlier_partition_cuts_off_both_before_entry(self):
        study, tape = fixture()
        limit = midnight() + CONTACT + 3000
        study = replace(study, partition=replace(study.partition, last_entry_ms=limit))
        immediate = run(study, tape, "ICT-G", "base").outcomes[-1]
        later = run(study, tape, CONTROL, "base").outcomes[-1]
        self.assertEqual(immediate.path, later.path)
        self.assertEqual((immediate.signal.expires_ms, immediate.decision.source_ms), (limit, limit))
        self.assertEqual((immediate.reason, later.reason), ("deadline", "entry-cutoff"))
        self.assertFalse(immediate.fills or later.trigger)
