"""Original and shifted clocks on identical inputs, with exact journal recovery."""

import csv
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23 import Quote
from forex_demo_lab.program23.civil import ict_windows
from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.journal import RecoveryError
from forex_demo_lab.program23.silver import POLICIES
from forex_demo_lab.program23.silver_replay import replay
from forex_demo_lab.program23.silver_review import paired

from .ict_tapes import DAY, paired as fixture


SOURCE = "29817f2c9914943105b619335108156c8811de1144be30db36a92c3dc096e4c8"
STUDY = "b7c6ea6e210d6860abdd6d8970b1d785bc958ee27f14764c1c146a88895182ad"
EXPECTED = Path(__file__).resolve().parents[2] / "docs/strategy-program/s12/accounts.csv"


class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study, cls.tape = fixture()
        cls.reports = {s: paired(cls.study, cls.tape, s) for s in ("base", "adverse")}
        with EXPECTED.open(encoding="utf-8", newline="") as stream:
            cls.expected = list(csv.DictReader(stream, strict=True))

    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def test_01_rebuilt_hours_not_shifted_orders(self):
        self.assertEqual((len(self.tape), sum(isinstance(e, Quote) for e in self.tape)), (644, 636))
        self.assertEqual(digest(self.study), STUDY)
        for first, later in self.reports.values():
            self.assertEqual([w.reason for w in first.windows[:3]], ["weekday"] * 3)
            for x, y in zip(first.windows[-3:], later.windows[-3:], strict=True):
                self.assertEqual(y.window.start_ms, x.window.end_ms)
                self.assertEqual(x.plan, y.plan)
                self.assertNotEqual(x.attempt.key, y.attempt.key)
                self.assertNotEqual(x.attempt.gap.bars, y.attempt.gap.bars)
            self.assertEqual([w.attempt.chart_room for w in first.windows[-3:]], [550, 550, 200])
            self.assertEqual([w.attempt.chart_room for w in later.windows[-3:]], [149, 150, 190])
            self.assertEqual([w.remaining_ms // 60000 for w in first.windows[-2:]], [344, 104])
            self.assertEqual([w.remaining_ms // 60000 for w in later.windows[-2:]], [284, 44])
            self.assertEqual(first.windows[-1].exit, later.windows[-1].exit)
            self.assertEqual(first.windows[-1].exit.order, 632)
            self.assertEqual(first.rows[422].execution.vetoes, ("missed-entry",))
            self.assertEqual(later.rows[444].attempts[0].vetoes, ("chart-room",))
        for a, b in zip(self.reports["base"], self.reports["adverse"], strict=True):
            self.assertEqual([w.attempt for w in a.windows], [w.attempt for w in b.windows])

    def test_02_exact_independent_costs_and_daily_closes(self):
        self.assertEqual([(r["policy"], r["profile"]) for r in self.expected],
                         [(p, c) for p in POLICIES for c in ("base", "adverse")])
        for want in self.expected:
            report = self.reports[want["profile"]][POLICIES.index(want["policy"])]
            self.assertEqual(report.source_digest, SOURCE)
            a, b, c = report.windows[-3:]
            self.assertEqual((a.reason, b.reason, c.reason), (want["first"], "stop", "clock"))
            self.assertEqual((a.steps, a.net), (0, 0))
            for w, tag in ((b, "morning"), (c, "afternoon")):
                self.assertEqual((w.steps, w.net), (int(want[tag + "_steps"]), F(want[tag + "_net"])))
                self.assertGreaterEqual(w.room.reward, 2 * w.room.distance)
            s = report.state
            self.assertEqual((s.gross, s.fees, s.carry, s.cash),
                             (F(want["gross"]), F(want["fees"]), 0, F(want["ending"])))
            self.assertEqual([d.day for d in report.days], [11112, 11113, 11114])
            self.assertEqual([d.equity for d in report.days], [10000, 10000, s.cash])
        for profile, delta in (("base", "0.63"), ("adverse", "-0.47")):
            a, b = self.reports[profile]
            self.assertEqual(a.state.cash - b.state.cash, F(delta))

    def test_03_reverse_order(self):
        for profile, expected in self.reports.items():
            self.assertTrue(paired(self.study, self.tape, profile, reverse=True) == expected)

    def test_04_restart_after_miss_claim_activation_protection_and_exit(self):
        for want in self.expected:
            policy, cost = want["policy"], want["profile"]
            report = self.reports[cost][POLICIES.index(policy)]
            args = self.study, self.tape, policy, cost
            folder, tip = self.folder(), None
            cuts = (422, 423, 528, 529, 530, 533) if (policy, cost) == ("ICT-C", "base") else (623,)
            for n in cuts:
                snap = replay(*args, folder=folder, stop=n, expected_tip=tip)
                self.assertFalse(snap.failure or snap.sealed)
                self.assertTrue(snap.rows == report.rows[:n])
                self.assertEqual(snap.state, report.rows[n - 1].update.state)
                tip = snap.tip
                if n == 423:
                    with self.assertRaises(RecoveryError):
                        replay(self.study, self.tape, POLICIES[1], cost, folder=folder,
                               expected_tip=tip)
                    altered = self.tape[:-2] + (replace(self.tape[-2], ask=113000), self.tape[-1])
                    with self.assertRaises(RecoveryError):
                        replay(self.study, altered, policy, cost, folder=folder, expected_tip=tip)
            result = replay(*args, folder=folder, expected_tip=tip)
            self.assertTrue(result.sealed and not result.failure)
            self.assertTrue(result.rows == report.rows)
            self.assertEqual(result.state, report.state)
            self.assertEqual(result.tip, want["seal"])
            with self.assertRaises(RecoveryError):
                replay(*args, folder=folder, expected_tip=tip)

    def test_05_no_borrowing_1615_or_later_quotes_after_restart(self):
        cutoff = ict_windows(DAY)["exit"]
        broken = tuple(replace(e, tradeable=False) if isinstance(e, Quote)
                       and cutoff.start_ms <= e.source_ms < cutoff.end_ms else e for e in self.tape)
        args = self.study, broken, POLICIES[1], "adverse"
        folder = self.folder()
        held = replay(*args, folder=folder, stop=623)
        self.assertEqual(held.state.held, 26)
        result = replay(*args, folder=folder, expected_tip=held.tip)
        self.assertEqual(result.failure, "unresolved-settlement")
        self.assertFalse(result.sealed)
        self.assertEqual((result.state.held, result.state.stop, result.state.equity), (26, 111730, None))
        self.assertEqual(result.rows[-1].update.step.event.receipt_ms, cutoff.end_ms)
        self.assertTrue(replay(*args, folder=folder, expected_tip=result.tip) == result)
