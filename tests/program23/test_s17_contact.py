"""S17. First breach, admissible contact and permanent pre-contact misses."""

import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.turtle import Candidate
from forex_demo_lab.program23.turtle_path import POLICIES, Register

from .test_s17_gap import EARLY
from .turtle_tapes import BASE, BREACH, CONTACT, M5, RAID, fixture, midnight


def play(changes, short=False, policy="ICT-G"):
    study, tape = fixture(short=short, overrides=tuple((t, b, 10) for t, b in changes))
    engine = Candidate(study, policy, "base")
    rows = tuple(engine.push(e) for e in tape)
    return rows, engine.finish()


def chart_path(changes, short):
    """Mirror boundary variants on the same publications without an account."""
    study, tape = fixture(short=short, overrides=tuple((t, b, 10) for t, b in changes))
    chart = Chart(study.sessions, ("D1", "H1", "M5"), known_ms=study.known_ms)
    register = Register(study)
    return tuple(p for e in tape for p in register.observe(chart.push(e)) if p.selection)


def quote(rows, offset):
    stamp = midnight() + offset
    return next(r for r in rows if getattr(r.update.step.event, "source_ms", None) == stamp)


class ContactTests(unittest.TestCase):
    def assert_miss(self, paths, reason):
        self.assertEqual(paths[-1].reason, reason)
        self.assertTrue(paths[-1].terminal)
        self.assertIsNone(paths[-1].contact)
        self.assertFalse(any(p.proposal(policy) for p in paths for policy in POLICIES))

    def replay_miss(self, changes, reason, short=False, policy="ICT-G"):
        rows, state = play(changes, short, policy)
        self.assertFalse(any(r.execution.selected is not None or r.execution.fills for r in rows))
        self.assertEqual((state.occupied, state.cash, state.fees), (False, 10000, 0))
        paths = [p for r in rows for p in r.events if p.selection]
        self.assert_miss(paths, reason)
        return paths

    def test_g03_direct_breach_starts_processing_without_boundary_fill(self):
        for short, contact, decision, price in ((False, 1200, 1200, 1212),
                                                (True, 1165, 1190, 1808)):
            # K equality before the raid is safe. J equality is not a breach.
            changes = ((RAID, 1320), (BREACH - 1, 1220), (BREACH, contact),
                       (BREACH + 2000, 1190), (BREACH + 3000, decision))
            rows, _ = play(changes, short)
            start = quote(rows, BREACH)
            path, = start.events
            q = start.update.step.event
            self.assertEqual((path.stage, path.breach, path.contact), ("contact", q, q))
            self.assertEqual((quote(rows, RAID).update.step.event.bid,
                              quote(rows, BREACH - 1).update.step.event.bid),
                             (path.selection.morning.k, path.selection.morning.j))
            self.assertIsNone(path.recovery)
            self.assertEqual(start.execution.selected, path.number)
            self.assertEqual(start.execution.active.ready_ms, q.receipt_ms + 2000)
            self.assertEqual(quote(rows, BREACH + 2000).execution.actions, ("wait",))
            entry, = (r for r in rows if any(f.kind == "entry" for f in r.execution.fills))
            self.assertIs(entry, quote(rows, BREACH + 3000))
            self.assertEqual(entry.execution.actions, ("entry", "protect"))
            fill, = entry.execution.fills
            self.assertEqual(fill.price, BASE + price)
            if not short:
                # The bid remains admissible even though ask and slipped fill
                # are outside the area. Never fill at the chart boundary.
                bid = entry.update.step.event.bid
                self.assertEqual(bid, path.selection.gap.near)
                self.assertGreater(fill.price, bid)
            else:
                self.assertLess(path.selection.gap.near, q.bid)
                self.assertLess(q.bid, path.selection.gap.far)

    def test_g04_jump_through_frozen_gap_cannot_substitute(self):
        for short in (False, True):
            changes = EARLY + ((BREACH, 1030),)
            first, retired = self.replay_miss(changes, "far-edge", short)
            self.assertEqual(first.selection, retired.selection)
            self.assertEqual(retired.breach, retired.witness)
            self.assertEqual(retired.breach.source_ms, midnight() + BREACH)
            chosen, bid = first.selection.gap, retired.breach.bid
            self.assertLess(retired.sign * (bid - chosen.far), 0)
            # A farther fresh area really contains the rejected quote. Even
            # the later valid 1195 contact cannot revive the original raid.
            farther, = (c.gap for c in first.selection.candidates
                        if not c.reason and c.gap.end_ms == midnight())
            self.assertLess(retired.sign * (bid - farther.near), 0)
            self.assertGreater(retired.sign * (bid - farther.far), 0)
            for offset, level in ((BREACH, 1150), (CONTACT, 1150), (CONTACT, 1149)):
                paths = chart_path(((offset, level),), short)
                self.assert_miss(paths, "far-edge")
                self.assertEqual(paths[-1].witness.source_ms, midnight() + offset)
                self.assertEqual(abs(paths[-1].witness.bid - paths[0].selection.gap.far),
                                 1150 - level)

    def test_g05_recovery_or_later_bucket_ends_first_raid(self):
        # All bids after the breach stay between J and the gap up to S end.
        late = tuple((RAID + ms, 1210) for ms in (10000, 12000, 13000, 30000,
                                                 70000, 72000, 73000, 120000, 240000))
        late += ((RAID + M5, 1195), (RAID + M5 + 3000, 1190))
        for short in (False, True):
            for bid in (1220, 1221):
                changes = ((BREACH + 1, bid),)
                if not short and bid == 1220:
                    paths = self.replay_miss(changes, "returned-before-contact")
                else:
                    paths = chart_path(changes, short)
                    self.assert_miss(paths, "returned-before-contact")
                self.assertEqual(paths[-1].witness.source_ms, midnight() + BREACH + 1)
                self.assertEqual(paths[-1].breach.source_ms, midnight() + BREACH)
            if short:
                paths = self.replay_miss(late, "no-contact", short, "ICT-G-return")
            else:
                paths = chart_path(late, short)
                self.assert_miss(paths, "no-contact")
            first, breach, retired = paths
            self.assertEqual((first.stage, breach.stage, retired.stage), ("map", "breach", "retire"))
            self.assertEqual(breach.breach.source_ms, midnight() + BREACH)
            self.assertEqual(retired.deadline_ms, midnight() + RAID + M5)
            self.assertEqual(retired.breach, breach.breach)

    def test_strict_k_before_breach_but_equality_afterwards(self):
        for short in (False, True):
            for stamp, bid, reason in ((RAID, 1321, "prior-k-break"),
                                       (BREACH + 1, 1320, "reached-k")):
                paths = chart_path(((stamp, bid),), short)
                self.assert_miss(paths, reason)
                last = paths[-1]
                self.assertEqual(last.breach is None, stamp == RAID)
                self.assertEqual(last.witness.source_ms, midnight() + stamp)
                self.assertEqual(last.sign * (last.witness.bid - last.selection.morning.k),
                                 bid - 1320)
