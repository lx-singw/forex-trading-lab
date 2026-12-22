"""S19. Reconstruct the opening, breach order and all account effects after interruptions."""

from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.journal import RecoveryError
from forex_demo_lab.program23.judas import Candidate
from forex_demo_lab.program23.judas_replay import REVISION, replay

from .judas_tapes import BASE, END, FIRST, SECOND, fixture, midnight


def uninterrupted(study, tape, profile):
    """Independently compute every expected record and seal outside SQLite."""
    run = Candidate(study, profile)
    plan = "ICT-D", study, profile, 0
    start = ("start", REVISION, plan, len(tape), digest(tape), run.fingerprint())
    tips = [digest((0, "", start))]
    rows = []
    for i, event in enumerate(tape, 1):
        row = run.push(event)
        rows.append(row)
        state = None
        if row and (row.events or row.execution.fills or row.update.carry
                    or row.execution.prior != row.execution.active):
            state = run.fingerprint()
        tips.append(digest((i, tips[-1], ("delivery", event, row, state, ""))))
    final = run.finish()
    seal = digest((len(tape) + 1, tips[-1], ("seal", final, run.fingerprint())))
    return tuple(rows), final, tips, seal


class RestartTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def reopen(self, offsets, profile, **options):
        study, original = fixture(**options)
        folder = self.folder()
        tape, stops = [], []
        for event in original:
            tape.append(event)
            if event.receipt_ms - midnight() in offsets:
                stops.append(len(tape))
                tape.append(event)
        self.assertEqual(len(stops), len(offsets))
        args = study, tuple(tape), profile
        rows, final, tips, seal = uninterrupted(*args)
        prior = None
        prefixes = []
        for n in stops:
            part = replay(*args, folder=folder, stop=n, expected_tip=prior)
            self.assertFalse(part.sealed or part.failure)
            self.assertTrue(part.rows == rows[:n])
            self.assertEqual(part.tip, tips[n])
            self.assertEqual(part.state, rows[n - 1].update.state)
            prior = part.tip
            prefixes.append(part)
        result = replay(*args, folder=folder, expected_tip=prior)
        self.assertTrue(result.sealed and not result.failure)
        self.assertTrue(result.rows == rows)
        self.assertEqual((result.tip, result.state), (seal, final))
        self.assertTrue(all(result.rows[n] is None for n in stops))
        self.assertEqual(sum(len(r.execution.signals) for r in rows if r), 1)
        self.assertEqual([f.kind for r in rows if r for f in r.execution.fills], ["entry", "target"])
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=prior)
        return prefixes, result

    def test_midnight_before_proof_then_first_excursion_and_fresh_claim(self):
        (opening, first, claim), result = self.reopen((0, FIRST, END + 1000), "base")
        path, = opening.rows[-1].events
        self.assertEqual(path.opening.bid, BASE + 1380)
        self.assertFalse(path.box)
        self.assertFalse(opening.state.occupied or first.state.occupied)
        self.assertEqual(first.rows[-1].events[0].stage, "first")
        self.assertEqual(claim.rows[-1].execution.active.ready_ms, midnight() + END + 3000)
        self.assertIsNotNone(claim.state.waiting)
        self.assertEqual(result.state.cash, F("10094.56"))

    def test_same_bar_second_breach_then_protected_sale(self):
        changes = ((SECOND + 30000, 1451, 10),)
        (second, filled), result = self.reopen((SECOND + 60000, END + 4000), "adverse",
                                               first=None, short=True, overrides=changes)
        path, = second.rows[-1].events
        self.assertEqual(path.stage, "second")
        self.assertIsNone(path.bar)
        self.assertFalse(second.state.occupied)
        self.assertGreater(path.second.order, path.first.order)
        self.assertEqual((filled.state.held, filled.state.stop), (15, BASE + 1751))
        self.assertEqual(result.state.cash, F("10087.75"))

    def test_opening_bound_profile_tape_and_conflicts_are_bound_to_journal(self):
        study, (q, other, *_) = fixture()
        tape = q, replace(q, ask=q.ask + 1)
        folder = self.folder()
        args = study, tape, "base"
        one = replay(*args, folder=folder, stop=1)
        for t, profile, bound in ((tape, "base", 1), (tape, "adverse", 0), ((q, other), "base", 0)):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(study, t, profile, opening_lag_ms=bound, folder=folder, expected_tip=one.tip)
        failed = replay(*args, folder=folder, expected_tip=one.tip)
        self.assertFalse(failed.sealed)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertEqual(replay(*args, folder=folder, expected_tip=failed.tip), failed)
