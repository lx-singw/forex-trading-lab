"""S24. Restore a frozen T2 or a single reservation after competing failures."""

from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.failure_replay import replay
from forex_demo_lab.program23.failure_review import run
from forex_demo_lab.program23.journal import RecoveryError
from forex_demo_lab.program23.mayne_failure import Failure

from . import failure_tapes as ft, rival_tapes as rt


class RestartTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def resume(self, source, stamp):
        panel, tape = source
        index = next(i for i, e in enumerate(tape, 1) if e.receipt_ms == stamp)
        tape = tape[:index] + (tape[index - 1],) + tape[index:]
        args = panel, tape, "base"
        reference = run(*args)
        folder = self.folder()
        prefix = replay(*args, folder=folder, stop=index)
        self.assertFalse(prefix.failure or prefix.sealed)
        self.assertTrue(prefix.rows == reference.rows[:index])
        self.assertEqual(prefix.state, reference.rows[index - 1].update.state)
        final = replay(*args, folder=folder, expected_tip=prefix.tip)
        self.assertTrue(final.sealed and not final.failure)
        self.assertIsNone(final.rows[index])
        self.assertTrue(final.rows == reference.rows)
        self.assertEqual(final.state, reference.state)
        return prefix, reference

    def test_reopen_at_first_visit_keeps_the_frozen_low_and_subsequent_gap_loss(self):
        part, book = self.resume(ft.fixture(outcome="gap"), ft.F + 2 * ft.HOUR)
        frozen, = (e for e in part.rows[-1].events if isinstance(e, Failure))
        self.assertFalse(frozen.f or frozen.terminal or part.state.occupied)
        self.assertEqual((frozen.target, frozen.origin.target), (ft.BASE + 500, ft.BASE + 2500))
        o, = book.outcomes
        self.assertEqual((o.chart.origin, o.chart.t2), (frozen.origin, frozen.t2))
        self.assertEqual(o.entry, o.exit)
        self.assertEqual((o.fills[-1].price - ft.BASE, o.net), (1572, F("-42.90")))

    def test_reopen_after_competition_restores_only_one_working_order(self):
        part, book = self.resume(rt.fixture(), rt.ACTIVATE)
        self.assertEqual((part.state.reserved, part.state.held, part.state.reserved_risk), (10, 0, 25))
        self.assertEqual(part.state.commitment.plan.origin, 87)
        by_id = {o.chart.number: o for o in book.outcomes}
        self.assertEqual((by_id[103].reason, by_id[103].net), ("priority", 0))
        self.assertEqual((by_id[87].entry.source_ms, by_id[87].net), (rt.FILL, F("63.30")))
        self.assertEqual(sum(r.update.entered for r in book.rows if r), 10)
        self.assertEqual(book.state.cash, F("10063.30"))

    def test_reject_changed_plan_input_profile_duplicate_and_stale_tip(self):
        panel, tape = ft.fixture()
        folder = self.folder()
        bad = tape[0], replace(tape[0], ask=tape[0].ask + 1)
        args = panel, bad, "base"
        first = replay(*args, folder=folder, stop=1)
        for other in ((panel, bad, "adverse"), (panel, tape[:2], "base"),
                      (replace(panel, known_ms=panel.known_ms - 1), bad, "base")):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(*other, folder=folder, expected_tip=first.tip)
        failed = replay(*args, folder=folder, expected_tip=first.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=first.tip)
