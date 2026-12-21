"""Exact invented execution witnesses beginning with the complete raw context."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import InputError
from forex_demo_lab.program23.jea_a import Direct, Panel
from forex_demo_lab.program23.pilot import run_cell

from .jea_tapes import BASE, E, HOUR, fixture


ARM = ((0, 1280, 10), (2101, 1280, 10))
TAP = ARM + ((3000, 1080, 10),)
MISS = TAP + ((4000, 1081, 10), (5000, 1050, 10))


def panel(plan):
    return Panel(plan.sessions, plan.known_ms, plan.funded_ms, plan.partition, plan.max_gap_ms)


class DirectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plan, tape = fixture()
        cls.prefix = tuple(e for e in tape if e.receipt_ms < E)
        cls.start = Direct(panel(plan), "base")
        for e in cls.prefix:
            cls.start.push(e)

    def path(self, tail):
        _, tape = fixture(tail=tail)
        self.assertEqual(tape[:len(self.prefix)], self.prefix)
        cell = deepcopy(self.start)
        rows = {e.receipt_ms - E: cell.push(e) for e in tape[len(self.prefix):]}
        cell.finish()
        return rows

    def test_a01_context_and_readiness(self):
        rows = self.path(((0, 1280, 10), (2099, 1280, 10), (2100, 1280, 10), (2101, 1280, 10)))
        self.assertEqual(self.start.warmup, (27, 157))
        self.assertFalse(rows[0].origins)
        origin, = rows[100].origins
        self.assertEqual([x.level - BASE for x in origin.parent.points], [1150, 850, 1200, 930])
        self.assertEqual([x.order for x in origin.parent.zone.bars], [681, 693, 705, 717])
        self.assertEqual([x.order for x in origin.target.bars], [605] * 4)
        self.assertEqual((origin.mark.bid - BASE, origin.deadline_ms), (1280, E + 32 * HOUR))
        for offset in (100, 2099, 2100):
            r = rows[offset].execution
            self.assertEqual(r.active.ready_ms, E + 2100)
            self.assertEqual(r.update.state.waiting, origin.number)
            self.assertIsNone(r.active.terms)
        armed = rows[2101].execution
        t = armed.active.terms
        self.assertEqual((t.plan.entry - BASE, t.plan.stop - BASE, t.target - BASE),
                         (1080, 979, 1600))
        self.assertEqual((armed.actions, armed.update.state.reserved), (("reserve",), 22))
        self.assertEqual((armed.update.state.margin, armed.update.state.reserved_risk,
                          armed.update.state.reserved_fee), (F("2443.76"), F("24.20"), F(".77")))

    def test_a02_short_mirror(self):
        for cost, qty, net in (("base", 20, "100.60"), ("adverse", 19, "95.00")):
            plan, tape = fixture(short=True, tail=(
                (0, 1120, 10), (2101, 1120, 10), (3000, 1320, 10),
                (4000, 800, 11), (5000, 800, 10)))
            cell = run_cell(panel(plan), tape, "JEA-A", cost)
            rows = {r.update.step.event.receipt_ms - E: r.execution for r in cell.rows}
            t = rows[2101].active.terms
            self.assertEqual((t.plan.side, t.plan.entry - BASE, t.plan.stop - BASE, t.target - BASE),
                             ("sell", 1320, 1431, 810))
            self.assertEqual(t.plan.stop - t.plan.entry, 111)
            self.assertEqual(rows[3000].update.entered, qty)
            self.assertFalse(rows[4000].fills)
            self.assertEqual(rows[5000].fills[0].price, BASE + 810)
            self.assertEqual(cell.state.cash, 10000 + F(net))

    def test_a03_continuous_visit(self):
        rows = self.path(TAP + ((4000, 1072, 10), (5000, 1070, 10), (6000, 1610, 10)))
        self.assertEqual(len(rows[3000].visits), 1)
        for offset in (3000, 4000):
            self.assertTrue(rows[offset].execution.active.visited)
            self.assertFalse(rows[offset].execution.fills)
        self.assertEqual(rows[5000].execution.actions, ("entry", "protect"))
        self.assertEqual(rows[5000].execution.fills[0].price, BASE + 1080)
        self.assertEqual(rows[6000].execution.fills[0].price, BASE + 1600)
        self.assertEqual(rows[6000].update.state.cash, F("10112.86"))

    def test_a04_no_second_visit(self):
        rows = self.path(MISS)
        self.assertEqual(rows[3000].execution.actions, ("visit",))
        self.assertEqual(rows[4000].execution.vetoes, ("visit-ended",))
        self.assertFalse(rows[4000].update.state.occupied)
        self.assertFalse(any(r.execution.fills for r in rows.values()))
        self.assertEqual(sum(len(r.visits) for r in rows.values()), 1)

    def test_a05_commitment_changes_priority(self):
        for ms in (101, 2100, 2101):
            rows = self.path(((0, 1280, 10), (ms, 1080, 10), (4000, 970, 10)))
            self.assertEqual(rows[ms].execution.vetoes, ("missed-entry",))
            self.assertFalse(any(r.execution.fills for r in rows.values()))
        gap = self.path(ARM + ((3000, 970, 10),))[3000]
        self.assertTrue(gap.visits[0].through)
        self.assertEqual(gap.execution.actions, ("entry", "protect", "stop"))
        self.assertEqual([f.price - BASE for f in gap.execution.fills], [1080, 968])

    def test_a06_expiry_and_vetoes(self):
        end = 32 * HOUR
        for tail in (ARM, ARM + ((end, 1070, 10),)):
            rows = self.path(tail)
            self.assertEqual(rows[end].execution.vetoes, ("deadline",))
            self.assertFalse(any(r.execution.fills or r.visits for r in rows.values()))
        self.assertEqual(self.path(ARM + ((end - 1, 1070, 10),))[end - 1].update.entered, 22)
        for tail, reason in ((ARM + ((3000, 1600, 10),), "target-spent"),
                             (((0, 1280, 10), (2101, 1280, 16)), "spread")):
            rows = self.path(tail + ((4000, 1280, 10), (5000, 1070, 10)))
            self.assertEqual(rows[tail[-1][0]].execution.vetoes, (reason,))
            self.assertFalse(any(r.execution.fills for r in rows.values()))

    def test_x05_gap_exceeds_planned_loss(self):
        for cost, qty, stop, risk, loss in (("base", 22, 898, "24.20", "41.58"),
                                           ("adverse", 21, 895, "24.36", "40.95")):
            plan, tape = fixture(tail=ARM + ((3000, 900, 15),))
            cell = run_cell(panel(plan), tape, "JEA-A", cost)
            r, = (r.execution for r in cell.rows if r.execution.fills)
            self.assertEqual([(f.price - BASE, f.steps) for f in r.fills], [(1080, qty), (stop, qty)])
            self.assertEqual(r.update.protected, BASE + 979)
            self.assertEqual(r.before.reserved_risk, F(risk))
            self.assertEqual(cell.state.cash, 10000 - F(loss))
            self.assertGreater(F(loss), F(risk))

    def test_escape_requires_strict_breach_and_nonexecution(self):
        for prefix in (ARM, TAP):
            rows = self.path(prefix + ((4000, 979, 102), (5000, 1070, 10)))
            self.assertTrue(rows[4000].execution.price_veto)
            self.assertFalse(any(r.execution.fills for r in rows.values()))
        rows = self.path(TAP + ((4000, 980, 101), (5000, 979, 101)))
        self.assertTrue(rows[4000].update.state.reserved)
        self.assertEqual(rows[5000].execution.actions, ("entry", "protect", "stop"))

    def test_duplicate_changed_future_and_detached_receipts(self):
        cell = deepcopy(self.start)
        _, tape = fixture()
        _, other = fixture(tail=MISS)
        self.assertEqual(tape[:719], other[:719])
        for e in tape[715:719]:
            r = cell.push(e)
            self.assertIsNone(cell.push(e))
            if r.origins:
                object.__setattr__(r.origins[0].parent.zone, "near", 1)
        self.assertEqual(cell.active.signal.limit, BASE + 1080)
        with self.assertRaises(InputError):
            cell.push(replace(tape[718], bid=BASE + 1079))
        self.assertTrue(cell.halted)

    def test_held_survives_deadline_and_pays_carry(self):
        plan, tape = fixture(tail=ARM + ((3000, 1070, 10),))
        cell = run_cell(panel(plan), tape, "JEA-A", "base")
        self.assertEqual(cell.state.carry, F("2.64"))
        self.assertEqual(cell.state.cash, F("9988.78"))
        self.assertEqual([f.kind for r in cell.rows for f in r.execution.fills], ["entry", "clock"])
        self.assertEqual([d.equity for d in cell.days], list(map(F, ("9995.82", "9993.84", "9988.78"))))
