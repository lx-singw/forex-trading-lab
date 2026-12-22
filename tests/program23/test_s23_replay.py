"""S23. Reopen from a published shelf and a protected box trade."""

from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.expansion_replay import replay
from forex_demo_lab.program23.expansion_review import run
from forex_demo_lab.program23.journal import RecoveryError

from . import box_tapes as box, slow_tapes as slow


class RestartTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def resume(self, source, policy, stamp):
        panel, tape = source
        index = next(i for i, e in enumerate(tape, 1) if e.receipt_ms == stamp)
        tape = tape[:index] + (tape[index - 1],) + tape[index:]
        args = panel, tape, policy, "base"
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

    def test_restart_on_sweep_proof_keeps_the_shelf_and_waits_for_c(self):
        part, book = self.resume(slow.fixture(), "JEA-C", slow.T + slow.M10 + 100)
        sweep, = part.rows[-1].events
        self.assertFalse(sweep.c or part.state.occupied)
        self.assertEqual((sweep.shelf.e, sweep.shelf.f, sweep.shelf.w), (140, 20, 42))
        trade, = book.outcomes
        self.assertEqual((trade.path.shelf, trade.path.t), (sweep.shelf, sweep.t))
        self.assertEqual((trade.entry.source_ms, trade.net), (slow.ENTRY, F("65.76")))
        self.assertEqual(sum(r.update.entered for r in book.rows if r), 16)

    def test_restart_on_entry_preserves_protection_through_a_gap(self):
        part, book = self.resume(box.fixture(outcome="gap"), "ICT-E",
                                 box.midnight(box.DAY) + box.ATTEMPT)
        self.assertEqual((part.state.held, part.state.stop), (9, box.BASE + 1149))
        trade = book.outcomes[-1]
        self.assertEqual([f.price - box.BASE for f in trade.fills], [1412, 998])
        self.assertEqual((trade.fees, trade.net), (F(".63"), F("-37.89")))
        self.assertFalse(book.state.occupied)

    def test_tape_opening_bound_plan_profile_conflict_and_stale_tip(self):
        panel, tape = box.fixture()
        folder = self.folder()
        bad = tape[0], replace(tape[0], ask=tape[0].ask + 1)
        args = panel, bad, "ICT-E", "base"
        first = replay(*args, folder=folder, stop=1)
        for other, lag in ((args, 1), ((*args[:3], "adverse"), 0),
                           ((panel, tape[:2], *args[2:]), 0),
                           ((replace(panel, known_ms=panel.known_ms - 1), *args[1:]), 0)):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(*other, folder=folder, opening_lag_ms=lag, expected_tip=first.tip)
        with self.assertRaisesRegex(RecoveryError, "invalid-expansion-replay"):
            replay(panel, bad, "ICT-D", "base", folder=folder, expected_tip=first.tip)
        failed = replay(*args, folder=folder, expected_tip=first.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=first.tip)
