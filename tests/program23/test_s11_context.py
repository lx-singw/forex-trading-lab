"""Raw quote changes challenge the JEA-A chart, funding and settlement clocks."""

from dataclasses import replace
from fractions import Fraction
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote
from forex_demo_lab.program23.jea_a import Direct, Panel
from forex_demo_lab.program23.pivots import trend

from .jea_tapes import BASE, E, HOUR, START, fixture


def direct(plan):
    return Direct(Panel(plan.sessions, plan.known_ms, plan.funded_ms, plan.partition),
                  plan.profile)


def replay(plan, tape):
    cell = direct(plan)
    rows = tuple(cell.push(event) for event in tape)
    return rows, cell.finish()


class ContextTests(unittest.TestCase):
    def test_mixed_h4_releases_a_resting_order_but_observation_continues(self):
        rows, state = replay(*fixture(tail=(
            (0, 1280, 10), (2101, 1280, 10), (4 * HOUR, 1100, 10),
            (8 * HOUR, 1310, 10), (12 * HOUR, 1160, 10), (16 * HOUR, 1120, 10),
            (21 * HOUR, 1070, 10))))
        retired, = (r.execution for r in rows if r.execution.invalidated)
        stamp = retired.publication.step.event.receipt_ms
        self.assertEqual(stamp, E + 20 * HOUR + 100)
        bars = tuple(bar for r in rows for bar in r.execution.publication.bars
                     if bar.frame == "H4")
        self.assertEqual(trend(bars, "JEA", before_ms=stamp).direction, "up")
        mixed = trend(bars, "JEA", before_ms=stamp + 1)
        self.assertEqual(mixed.reason, "mixed-or-flat")
        self.assertEqual([p.level - BASE for p in mixed.points], [930, 1340, 1100, 1310])
        self.assertEqual(retired.actions, ("publish-H4", "retire"))
        self.assertEqual(retired.vetoes, ("invalidated",))
        self.assertEqual((retired.before.reserved, retired.update.state.reserved), (22, 0))
        visit, = (v for r in rows for v in r.visits)
        self.assertEqual(visit.number, retired.prior.signal.origin)
        self.assertEqual(visit.quote.source_ms, E + 21 * HOUR)
        self.assertFalse(any(r.execution.fills for r in rows))
        self.assertEqual(state.cash, 10000)

    def test_daily_target_spent_during_warmup_before_its_own_publication(self):
        plan, tape = fixture()
        friday = plan.sessions[-6].start_ms
        changed = tuple(replace(q, bid=BASE + 1600, ask=BASE + 1610)
                        if isinstance(q, Quote) and q.source_ms == friday else q for q in tape)
        rows, state = replay(plan, changed)
        target, = (zone for r in rows for zone in r.daily)
        self.assertEqual((target.near, target.end_ms), (BASE + 1600, friday))
        self.assertLess(friday, target.bars[-1].published_ms)
        self.assertLess(target.bars[-1].published_ms, START)
        origin, = (o for r in rows for o in r.origins)
        self.assertEqual(origin.vetoes, ("no-target",))
        self.assertIsNone(origin.target)
        self.assertFalse(any(r.execution.signals or r.update.state.occupied for r in rows))
        self.assertEqual(state.cash, 10000)

    def test_elapsed_unpublished_history_cannot_qualify_the_funded_open(self):
        plan, tape = fixture()
        # Monday adds five complete UTC H4 buckets. Its proof is still missing.
        opening = plan.sessions[20].end_ms
        cell = direct(replace(plan, funded_ms=opening))
        for event in tape:
            if event.receipt_ms >= opening:
                break
            cell.push(event)
        self.assertEqual(event.receipt_ms, opening)
        self.assertEqual(cell.warmup, (20, 116))
        with self.assertRaisesRegex(InputError, "insufficient-direct-history"):
            cell.push(event)
        self.assertTrue(cell.halted)
        self.assertFalse(cell.state.occupied)

    def test_all_four_parent_bars_must_originate_in_partition(self):
        plan, tape = fixture()
        for start in (START + 4 * HOUR, E + HOUR):
            with self.subTest(start=start):
                rows, state = replay(replace(plan, funded_ms=start), tape)
                self.assertTrue(any(r.daily for r in rows))
                self.assertFalse(any(r.origins or r.visits or r.update.state.occupied
                                     for r in rows))
                self.assertEqual(state.cash, 10000)

    def test_contact_at_proof_time_precedes_proof_in_delivery_order(self):
        for bid in (1080, 1120):
            with self.subTest(bid=bid):
                rows, state = replay(*fixture(tail=(
                    (0, 1280, 10), (100, bid, 10), (2101, 1280, 10),
                    (3000, 1070, 10), (4000, 1600, 10))))
                proof, = (r for r in rows if r.origins)
                origin, = proof.origins
                event = proof.execution.publication.step.event
                self.assertEqual(origin.mark.receipt_ms, event.receipt_ms)
                self.assertEqual(origin.mark.order + 1, event.order)
                visit, = (v for r in rows for v in r.visits)
                fills = [(f.kind, f.price - BASE) for r in rows for f in r.execution.fills]
                if bid == 1080:
                    self.assertEqual(origin.vetoes, ("spent",))
                    self.assertEqual(visit.quote, origin.mark)
                    self.assertFalse(proof.execution.signals or fills)
                    self.assertEqual(state.cash, 10000)
                else:
                    self.assertEqual(origin.vetoes, ())
                    self.assertEqual(proof.execution.selected, origin.number)
                    self.assertEqual(visit.quote.receipt_ms, E + 3000)
                    self.assertEqual(fills, [("entry", 1080), ("target", 1600)])
                    self.assertEqual(state.cash, 10000 + Fraction(22 * (520 - 7), 100))

    def test_flat_but_missing_final_proof_cannot_finish(self):
        plan, tape = fixture()
        cell = direct(plan)
        for event in tape[:-1]:
            cell.push(event)
        self.assertFalse(cell.state.occupied)
        with self.assertRaisesRegex(InputError, "incomplete-chart"):
            cell.finish()
        self.assertTrue(cell.halted)

    def test_missing_liquidation_keeps_liability_and_rejects_the_seal(self):
        plan, tape = fixture(tail=((0, 1280, 10), (2101, 1280, 10), (3000, 1070, 10)))
        cell = direct(plan)
        for event in tape[:-2]:
            cell.push(event)
        self.assertEqual(cell.state.held, 22)
        omitted, proof = tape[-2:]
        self.assertEqual(omitted.source_ms, plan.partition.liquidate_ms)
        last = cell.push(replace(proof, seq=omitted.seq, order=omitted.order))
        self.assertIsInstance(last.execution.publication.step.event, Clock)
        self.assertEqual(last.execution.actions, ("unresolved",))
        self.assertTrue(cell.halted)
        self.assertEqual(cell.state.held, 22)
        self.assertIsNone(cell.state.equity)
        with self.assertRaisesRegex(InputError, "inactive-direct"):
            cell.finish()
