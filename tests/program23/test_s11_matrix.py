"""Independent checks of the six paths, their paired days and durable receipts."""

import csv
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23 import InputError
from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.journal import RecoveryError
from forex_demo_lab.program23.pilot import CELLS, _days, comparison, difference, run_cell
from forex_demo_lab.program23.pilot_replay import replay

from .jea_tapes import fixture
from .test_s10_comparison import check_frozen
from .test_s11_direct import MISS, panel


EXPECTED = Path(__file__).resolve().parents[2] / "docs/strategy-program/s11/cells.csv"
SOURCE = "3d81626567cacb2d1c501d2068bc81c503d930b2cea5cf760a9e14432f8acce3"
WINDOW = "c31316d8b9a2021e0aec2f6cf84ef53c789d3f23680f6d7576b9559c902bcfff"


class MatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plan, cls.tape = fixture()
        cls.panel = panel(plan)
        with EXPECTED.open(encoding="utf-8", newline="") as file:
            cls.expected = list(csv.DictReader(file, strict=True))
        cls.cells = comparison(cls.panel, cls.tape)

    def test_01_native_sources_and_all_adaptations(self):
        for r in self.cells[2:4]:
            report = r.control
            check_frozen(report)
            self.assertEqual((report.scheduled, report.observed), (69, 69))
            self.assertEqual(report.counts("native"), report.counts("common"))
            self.assertEqual(report.counts("common").fills, 3)
            trades = [p for p in report.pairs if p.decision.reading.side]
            self.assertEqual([p.decision.reading.grid for p in trades], [112, 182, 192])
            self.assertEqual([p.native.attempt.order for p in trades], [683, 704, 743])
            self.assertEqual([p.common.attempt.order for p in trades], [685, 706, 745])
            self.assertEqual([p.common.exit_quote.order for p in trades], [695, 720, 878])
            common = ("timing", "grid", "mark")
            last = common + ("exit_kind",)
            if r.profile == "adverse":
                last = ("timing", "grid", "steps", "margin", "mark", "exit_kind",
                        "fees", "carry", "net")
                self.assertEqual((trades[2].native.steps, trades[2].common.steps), (12, 11))
            self.assertEqual([p.differences for p in trades], [common, common, last])

    def test_02_daily_and_funding(self):
        self.assertEqual(len(self.tape), 879)
        self.assertEqual(digest(self.panel), WINDOW)
        self.assertEqual(tuple((r["policy"], r["profile"]) for r in self.expected), CELLS)
        for cell, want in zip(self.cells, self.expected, strict=True):
            self.assertEqual(cell.source_digest, SOURCE)
            self.assertEqual([d.day for d in cell.days], [11115, 11116, 11117])
            self.assertEqual([d.equity for d in cell.days], [F(want[k]) for k in ("wed", "thu", "fri")])
            s = cell.state
            self.assertEqual((s.gross, s.fees, s.carry, s.cash),
                             tuple(F(want[k]) for k in ("gross", "fees", "carry", "fri")))
            self.assertFalse(s.occupied or s.incidents or s.pauses)
            self.assertEqual(sum(bool(r.update.entered) for r in cell.rows), int(want["fills"]))
            self.assertEqual(sum(bool(r.update.exited) for r in cell.rows), int(want["fills"]))
            if cell.control:
                self.assertEqual(cell.control.final.state.cash, F(want["native_ending"]))
        left, right = self.cells[-2:]
        self.assertEqual([(x.daily, x.origins, x.visits) for x in left.rows],
                         [(x.daily, x.origins, x.visits) for x in right.rows])
        self.assertEqual(left.rows[719].update.state.equity, F("9995.82"))
        self.assertEqual(right.rows[719].update.state.equity, F("9994.75"))

    def test_03_oriented_daily_changes(self):
        for i, loss, vs in ((0, "-41.58", ("31.45", "2.52", "-2.22")),
                            (1, "-40.95", ("30.55", "3.30", "-1.87"))):
            cash, hourly, direct = self.cells[i::2]
            self.assertEqual(difference(direct, cash), (F(loss), 0, 0))
            self.assertEqual(difference(direct, hourly), tuple(map(F, vs)))
            self.assertEqual(sum(difference(hourly, direct)), hourly.state.cash - direct.state.cash)
        for other in (self.cells[1], replace(self.cells[0], source_digest="0" * 64),
                      replace(self.cells[0], days=self.cells[0].days[:-1])):
            with self.assertRaises(InputError):
                difference(self.cells[0], other)

    def test_04_mark_and_fee_tampering_rejected(self):
        cell = self.cells[-2]
        for attr in ("equity", "fees"):
            rows = list(cell.rows)
            u = rows[719].update
            wrong = replace(u.state, **{attr: getattr(u.state, attr) + F("0.01")})
            rows[719] = replace(rows[719], execution=replace(rows[719].execution,
                                                            update=replace(u, state=wrong)))
            with self.assertRaisesRegex(InputError, "unreconciled-pilot"):
                _days(self.panel, "base", tuple(rows), cell.state)

    def test_05_reversed_batch(self):
        reverse = comparison(self.panel, self.tape, reverse=True)
        for a, b in zip(self.cells, reverse, strict=True):
            self.assertTrue(a == b)

    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def test_06_individual_paths_reopened_at_the_visit(self):
        for cell, want in zip(self.cells, self.expected, strict=True):
            with self.subTest(policy=cell.policy, profile=cell.profile):
                args = self.panel, self.tape, cell.policy, cell.profile
                folder = self.folder()
                tip = None
                cuts = (716, 717, 718, 719, 720, 721) if cell is self.cells[4] else (719,)
                for cut in cuts:
                    cp = replay(*args, folder=folder, stop=cut, expected_tip=tip)
                    self.assertFalse(cp.failure or cp.final)
                    self.assertTrue(cp.rows == cell.rows[:cut])
                    self.assertEqual(cp.state, cell.rows[cut - 1].update.state)
                    tip = cp.tip
                    if cut == 719:
                        self.assertEqual(tip, want["visit_receipt"])
                end = replay(*args, folder=folder, expected_tip=tip)
                self.assertFalse(end.failure)
                self.assertEqual(end.tip, want["seal_receipt"])
                self.assertTrue(end.rows == cell.rows)
                self.assertEqual(end.state, cell.state)
                self.assertEqual(end.final, cell.control.final if cell.control else cell.state)

    def test_07_same_prefix_different_terminal_and_recovery_binding(self):
        _, miss = fixture(tail=MISS)
        direct = self.cells[4]
        other = run_cell(self.panel, miss, "JEA-A", "base")
        self.assertTrue(direct.rows[:719] == other.rows[:719])
        self.assertEqual(other.rows[719].execution.vetoes, ("visit-ended",))
        self.assertEqual(direct.rows[719].execution.actions, ("entry", "protect"))
        folder = self.folder()
        args = self.panel, miss, "JEA-A", "base"
        cp = replay(*args, folder=folder, stop=719)
        self.assertTrue(cp.rows == direct.rows[:719])
        self.assertEqual(cp.state.reserved, 22)
        self.assertNotEqual(cp.tip, self.expected[4]["visit_receipt"])
        for tape, profile, tip in ((self.tape, "base", cp.tip), (miss, "adverse", cp.tip),
                                   (miss, "base", "0" * 64)):
            with self.assertRaises(RecoveryError):
                replay(self.panel, tape, "JEA-A", profile, folder=folder, expected_tip=tip)
        end = replay(*args, folder=folder, expected_tip=cp.tip)
        self.assertTrue(end.rows == other.rows)
        self.assertEqual(end.final.cash, 10000)
        with self.assertRaises(RecoveryError):
            replay(*args, folder=folder, expected_tip=cp.tip)

    def test_08_conflict_is_durable(self):
        first = self.tape[0]
        args = self.panel, (first, replace(first, bid=first.bid - 1)), "JEA-A", "base"
        folder = self.folder()
        bad = replay(*args, folder=folder)
        self.assertEqual(len(bad.rows), 1)
        self.assertTrue(bad.failure)
        self.assertIsNone(bad.final)
        self.assertEqual(replay(*args, folder=folder, expected_tip=bad.tip), bad)

    def test_09_failed_liquidation_reopens_without_seal(self):
        _, tape = fixture(tail=((0, 1280, 10), (2101, 1280, 10), (3000, 1070, 10)))
        missing, proof = tape[-2:]
        broken = tape[:-2] + (replace(proof, seq=missing.seq, order=missing.order),)
        args = self.panel, broken, "JEA-A", "adverse"
        folder = self.folder()
        held = replay(*args, folder=folder, stop=719)
        self.assertEqual((held.state.held, held.state.stop), (21, 110979))
        bad = replay(*args, folder=folder, expected_tip=held.tip)
        self.assertIsNone(bad.final)
        self.assertEqual(bad.failure, "unresolved-settlement")
        self.assertIsNone(bad.state.equity)
        self.assertEqual((bad.state.held, bad.state.stop, bad.state.cash), (21, 110979, F("9993.91")))
        self.assertTrue(replay(*args, folder=folder, expected_tip=bad.tip) == bad)
