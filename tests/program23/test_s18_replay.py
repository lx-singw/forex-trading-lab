"""S18. Reopen the weekly claim and both London paths on immutable prefixes."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.fourth import Candidate
from forex_demo_lab.program23.fourth_replay import REVISION, replay
from forex_demo_lab.program23.journal import RecoveryError

from . import london_tapes as london
from . import week_tapes as weekly


def uninterrupted(study, tape, policy, profile):
    """Compute a direct chain independently of the S09 journal writer."""
    run = Candidate(study, policy, profile)
    start = ("start", REVISION, (study, policy, profile), len(tape), digest(tape), run.fingerprint())
    tips = [digest((0, "", start))]
    rows = []
    for index, event in enumerate(tape, 1):
        row = run.push(event)
        rows.append(row)
        state = None
        if row and (any(not p.reason for p in row.events) or row.update.carry
                    or row.execution.fills or row.execution.prior != row.execution.active):
            state = run.fingerprint()
        tips.append(digest((index, tips[-1], ("delivery", event, row, state, ""))))
    final = run.finish()
    return tuple(rows), final, tips, digest((len(tape) + 1, tips[-1],
                                            ("seal", final, run.fingerprint())))


class RestartTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def reopen(self, study, original, policy, profile, stamps, exit_kind="target"):
        folder = self.folder()
        tape, stops = [], []
        for event in original:
            tape.append(event)
            if event.receipt_ms in stamps:
                stops.append(len(tape))
                tape.append(event)
        self.assertEqual(len(stops), len(stamps))
        args = study, tuple(tape), policy, profile
        rows, final, tips, seal = uninterrupted(*args)
        prefixes = []
        prior = None
        for stop in stops:
            snapshot = replay(*args, folder=folder, stop=stop, expected_tip=prior)
            self.assertFalse(snapshot.sealed or snapshot.failure)
            self.assertEqual(snapshot.tip, tips[stop])
            self.assertTrue(snapshot.rows == rows[:stop])
            self.assertEqual(snapshot.state, rows[stop - 1].update.state)
            prefixes.append(snapshot)
            prior = snapshot.tip
        result = replay(*args, folder=folder, expected_tip=prior)
        self.assertTrue(result.sealed and not result.failure)
        self.assertEqual((result.tip, result.state), (seal, final))
        self.assertTrue(result.rows == rows)
        self.assertTrue(all(result.rows[stop] is None for stop in stops))
        self.assertEqual([f.kind for r in rows if r for f in r.execution.fills], ["entry", exit_kind])
        self.assertEqual(sum(len(r.execution.signals) for r in rows if r), 1)
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=prior)
        return prefixes

    def test_friday_claim_reopens_once_then_survives_a_weekend_gap(self):
        study, tape = weekly.fixture(extra=1, outcome="gap", exit_ms=7 * 24 * weekly.HOUR)
        friday = next(s.end_ms for s in study.sessions if s.start_ms >= study.funded_ms
                      and s.day.weekday() == 4)
        waiting, held = self.reopen(study, tape, "TM-A", "base",
                                    (friday + 1000, weekly.reopen()), "stop")
        self.assertIsNotNone(waiting.state.waiting)
        self.assertFalse(waiting.state.held)
        self.assertEqual((held.state.held, held.state.stop), (22, weekly.BASE + 1049))

    def test_london_reclaim_preserved_before_later_confirmation(self):
        stop = london.midnight() + london.RECLAIM + 1000
        prefix, = self.reopen(*london.fixture(history=20), "TM-E", "base", (stop,))
        self.assertFalse(prefix.state.occupied)
        self.assertEqual(prefix.rows[-1].events[-1].stage, "reclaim")

    def test_control_protected_while_confirmation_is_unknown(self):
        stop = london.midnight() + london.RECLAIM + 4000
        prefix, = self.reopen(*london.fixture(history=20, short=True, outcome="clock"),
                              "TM-E0", "adverse", (stop,), "clock")
        self.assertEqual((prefix.state.held, prefix.state.stop), (35, london.BASE + 1831))

    def test_changed_provenance_and_conflicting_identity(self):
        study, (first, other, *_) = weekly.fixture()
        tape = first, replace(first, ask=first.ask + 1)
        folder = self.folder()
        args = study, tape, "TM-A", "base"
        one = replay(*args, folder=folder, stop=1)
        for changed in ((study, tape, "TM-A", "adverse"), (study, (first, other), "TM-A", "base"),
                        (replace(study, known_ms=study.known_ms - 1), tape, "TM-A", "base")):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(*changed, folder=folder, expected_tip=one.tip)
        with self.assertRaisesRegex(RecoveryError, "invalid-f4-replay"):
            replay(study, tape, "TM-B", "base", folder=folder, expected_tip=one.tip)
        failed = replay(*args, folder=folder, expected_tip=one.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        self.assertEqual(replay(*args, folder=folder, expected_tip=failed.tip), failed)
