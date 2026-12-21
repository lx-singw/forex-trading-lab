"""Injected publication ties, capacity and competition at the price interface.

P03 and P04 supply a same-event invalidation to test dispatch. Those probes
do not assert that every strategy can generate that chart collision. The
P05 witness separately requires a real S06 watermark and completed M15.
"""

from dataclasses import replace
from datetime import date
import unittest

from forex_demo_lab.program23 import Clock, Quote, Watermark
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.intents import Signal
from forex_demo_lab.program23.simulation import Simulator

from .timing import SCENARIOS


HOUR = 3600000
START, END = 7 * HOUR, 12 * HOUR
NOW = 9 * HOUR + 14 * 60000
BASE = 110000
COMPETING = ("CL-A", "JEA-A", "IE-A", "TM-B")


def simulator(policy, profile="base", *, start=START):
    return Simulator(policy, profile, sessions=(Session(date(1970, 1, 1), start, END),),
                     frames=("M15",), known_ms=start - 1,
                     partition=Partition(END - 60000, END - 30000, END))


def signal(policy, origin=1):
    if policy == "C00":
        return Signal(origin, "buy", 100, 0, 11 * HOUR)
    if policy == "IE-A":
        return Signal(origin, "buy", 111000, 111600, NOW + 900000, line=111100)
    if policy in ("TM-A", "ICT-D"):
        return Signal(origin, "buy", 111000, 111600, 11 * HOUR)
    if policy == "CL-A":
        return Signal(origin, "buy", 111000, 111450, 11 * HOUR, limit=111085)
    return Signal(origin, "buy", 110980, 111600, 11 * HOUR, limit=111080)


def tick(n, t, bid, spread=10, *, order=None):
    return Quote(seq=n, order=n if order is None else order, source_ms=t, receipt_ms=t,
                 bid=BASE + bid, ask=BASE + bid + spread)


def armed(sim, origin, t):
    return sim.push(Clock(seq=1, order=1, receipt_ms=t), signals=(origin,))


class PriorityTests(unittest.TestCase):
    def test_publish_first_parent_loss(self):
        # P03. A generic H4 invalidation defeats an otherwise ready activation.
        witness, = SCENARIOS["publish-first"].tape
        at = 8 * HOUR
        for policy in ("CL-A", "JEA-B"):
            for invalid in (False, True):
                sim = simulator(policy)
                origin = replace(signal(policy), limit=111300, anchor=111200, target=111700)
                start = armed(sim, origin, at - 3000)
                self.assertIn("claim", start.actions)
                step = sim.push(tick(1, at, witness.bid, witness.ask - witness.bid, order=2),
                                invalidated=invalid)
                self.assertFalse(step.fills)
                if invalid:
                    self.assertLess(step.actions.index("publish"), step.actions.index("retire"))
                    self.assertNotIn("reserve", step.actions)
                    self.assertFalse(sim.state.occupied)
                    self.assertIsNone(step.active)
                else:
                    self.assertIn("reserve", step.actions)
                    self.assertGreater(sim.state.reserved, 0)

    def test_attempt_first_before_publication(self):
        # P04. IE-A uses prior I. Test the same interface order on TM and ICT.
        witness, = SCENARIOS["attempt-first"].tape
        at = NOW + 60000
        for policy in ("IE-A", "TM-A", "ICT-D"):
            for profile, entry in (("base", 1111), ("adverse", 1114)):
                sim = simulator(policy, profile)
                armed(sim, signal(policy), at - 3000)
                step = sim.push(tick(1, at, witness.bid, witness.ask - witness.bid, order=2),
                                invalidated=True)
                self.assertLess(step.actions.index("entry"), step.actions.index("protect"))
                self.assertLess(step.actions.index("protect"), step.actions.index("publish"))
                fill, = step.fills
                self.assertEqual((fill.price, sim.state.stop), (BASE + entry, 110999))
                self.assertGreater(sim.state.held, 0)

    def test_confirmation_has_no_same_event_right(self):
        # P04/P05. A boundary crossing with no prior eligible origin takes no
        # trade. A genuinely new decision requires a later quote through both clocks.
        at = NOW + 60000
        crossing, = SCENARIOS["no-retroactive-cross"].tape
        sim = simulator("IE-A", start=at - 900000)
        sim.push(tick(1, at - 1000, 1101))
        step = sim.push(tick(2, at, crossing.bid), invalidated=True)
        self.assertIn("publish", step.actions)
        self.assertFalse(step.fills)
        self.assertFalse(sim.push(tick(3, at + 3000, 1099)).fills)
        self.assertFalse(sim.state.occupied)

        sim = simulator("IE-A", start=at - 900000)
        sim.push(tick(1, at - 1, 1099))
        publication = Watermark(seq=2, order=2, receipt_ms=at, until_ms=at)
        fresh = replace(signal("IE-A"), frame="M15")
        confirmed = sim.push(publication, signals=(fresh,))
        self.assertEqual([(b.frame, b.end_ms) for b in confirmed.publication.bars], [("M15", at)])
        self.assertLess(confirmed.actions.index("publish-M15"), confirmed.actions.index("claim"))
        self.assertEqual(confirmed.update.state.waiting, fresh.origin)
        self.assertFalse(confirmed.fills)
        self.assertFalse(sim.push(tick(3, at + 2000, 1099)).fills)
        self.assertEqual(sim.push(tick(4, at + 2001, 1099)).fills[0].price, 111111)

    def test_price_veto_precedes_either_order(self):
        # P06. The price invalidation survives even if an unrelated bar is late.
        for policy, bid, why in (("IE-A", 1100, "lost-line"), ("CL-A", 1085, "missed-entry")):
            for after in (1000, 2001):
                sim = simulator(policy)
                armed(sim, signal(policy), NOW)
                denied = sim.push(tick(1, NOW + after, bid, order=2))
                self.assertIn(why, denied.vetoes)
                self.assertFalse(denied.fills)
                self.assertFalse(sim.state.occupied)
                sim.push(tick(2, NOW + 3000, 1099, order=3))
                self.assertFalse(sim.state.occupied)
            sim = simulator(policy)
            armed(sim, signal(policy), NOW)
            denied = sim.push(tick(1, NOW + 2001, 1099, order=2),
                              price_veto=True, invalidated=True)
            self.assertFalse(denied.fills)
            self.assertFalse(sim.state.occupied)

    def test_claim_reservation_partial_and_release(self):
        # P07 / CL/E10. Block rivals in every capacity state. Exact delivery
        # replay after a slot changes state cannot create another transaction.
        sim = simulator("CL-A")
        first = tick(1, NOW, 1140)
        initial = sim.push(first, signals=(signal("CL-A"),))
        self.assertEqual(initial.selected, 1)
        self.assertIsNone(sim.push(first, signals=(signal("CL-A"),)))
        rows = (
            (2, 1000, 1140, 1, 0, 0),
            (3, 2001, 1140, None, 22, 0),
            (4, 2100, 1130, None, 22, 0),
            (5, 2200, 1085, None, 0, 22),
            (6, 2300, 1287, None, 0, 11),
            (7, 2400, 1288, None, 0, 11),
            (8, 2500, 999, None, 0, 0),
        )
        for n, delta, bid, waiting, reserved, held in rows:
            step = sim.push(tick(n, NOW + delta, bid), signals=(signal("CL-A", n),))
            self.assertEqual(step.blocked, (n,))
            self.assertEqual((sim.state.waiting, sim.state.reserved, sim.state.held),
                             (waiting, reserved, held))
        before = sim.state
        self.assertIsNone(sim.push(first, signals=(signal("CL-A"),)))
        self.assertEqual(sim.state, before)
        self.assertFalse(sim.push(tick(9, NOW + 5000, 1140)).fills)
        self.assertFalse(sim.state.occupied)

    def test_next_hour_opening_occupied_or_free(self):
        # P10. A second opening decision cannot take an exiting control's slot.
        at = 10 * HOUR
        sim = simulator("C00")
        armed(sim, signal("C00"), at - 60000)
        entry = sim.push(tick(1, at - 50000, 1099, order=2))
        self.assertEqual(entry.fills[0].price, 111111)
        next_signal = signal("C00", 2)
        exited = sim.push(tick(2, at, 1311, order=3), signals=(next_signal,))
        self.assertEqual((exited.fills[0].kind, exited.blocked), ("target", (2,)))
        self.assertFalse(sim.state.occupied)
        self.assertFalse(sim.push(tick(3, at + 2001, 1100, order=4)).fills)

        free = simulator("C00")
        self.assertFalse(free.push(tick(1, at, 1311), signals=(next_signal,)).fills)
        self.assertFalse(free.push(tick(2, at + 2000, 1100)).fills)
        self.assertEqual(free.push(tick(3, at + 2001, 1100)).fills[0].kind, "entry")

    def test_deterministic_competition(self):
        # P12. Earlier parent first. Center breaks an origin tie for IE and
        # TM only. A remaining tie orders lexical identities ("10" before "2").
        for policy in COMPETING:
            one = replace(signal(policy, 10), parent_ms=NOW - 1, center_ms=NOW - 4)
            for parent, center, preferred in (
                (NOW - 2, NOW - 2, 2),
                (NOW - 1, NOW - 5, 2 if policy in ("IE-A", "TM-B") else 10),
                (NOW - 1, NOW - 4, 10),
            ):
                two = replace(one, origin=2, parent_ms=parent, center_ms=center)
                for pair in ((one, two), (two, one)):
                    sim = simulator(policy)
                    step = sim.push(tick(1, NOW, 1099), signals=pair)
                    self.assertEqual(step.signals, pair)
                    self.assertEqual((step.selected, sim.state.waiting), (preferred, preferred))
                    self.assertEqual(step.blocked, (2 if preferred == 10 else 10,))
                    self.assertEqual(step.actions.count("claim"), 1)
                    self.assertEqual((sim.state.reserved, sim.state.held), (0, 0))

    def test_no_promotion_after_spread_or_size_failure(self):
        # P12 and S04 no-promotion. A tighter deposit ceiling can reject
        # even the one-step minimum. A later quote cannot retry either origin.
        witness = SCENARIOS["no-promotion"].tape
        for policy in COMPETING:
            for reason in ("spread", "insufficient-margin", "below-minimum"):
                sim = simulator(policy)
                preferred = replace(signal(policy, 2), parent_ms=NOW - 100)
                other = signal(policy, 1)
                if reason == "below-minimum":
                    # Only the preferred origin has a stop too distant to size.
                    # The otherwise affordable runner-up must stay blocked.
                    preferred = replace(preferred, anchor=107000, target=125000)
                first, wide, narrow = witness
                row = sim.push(tick(1, NOW, first.bid), signals=(other, preferred))
                self.assertEqual((row.selected, row.blocked), (2, (1,)))
                next_price = wide if reason == "spread" else narrow
                rejection = sim.push(tick(2, NOW + 2001, next_price.bid,
                                          next_price.ask - next_price.bid),
                                     free=1 if reason == "insufficient-margin" else None,
                                     signals=(signal(policy, 3),))
                self.assertEqual(rejection.blocked, (3,))
                self.assertIn(reason, rejection.vetoes)
                self.assertFalse(sim.state.occupied)
                self.assertFalse(rejection.fills)
                retry = sim.push(tick(3, NOW + 2002, narrow.bid),
                                 signals=(other, preferred, signal(policy, 3)))
                self.assertIsNone(retry.selected)
                self.assertCountEqual(retry.blocked, (1, 2, 3))
                self.assertFalse(sim.state.occupied)
                self.assertEqual(sim.state.cash, 10000)

    def test_release_and_rejection_keep_losers_spent(self):
        # P07. A waiting rival and an origin arriving on the releasing
        # observation are both consumed. A later, independent one can compete.
        for policy in ("IE-A", "TM-B", "JEA-A"):
            sim = simulator(policy)
            first, rival, arrival, fresh = (signal(policy, i) for i in range(1, 5))
            armed(sim, first, NOW)
            early = sim.push(tick(1, NOW + 1000, 1099, order=2), signals=(rival,))
            self.assertEqual(early.blocked, (2,))
            sim.push(tick(2, NOW + 2001, 1099, order=3))
            if policy != "IE-A":
                self.assertTrue(sim.state.reserved)
            sim.push(tick(3, NOW + 2100, 1070, order=4))
            self.assertGreater(sim.state.held, 0)
            ended = sim.push(tick(4, NOW + 2200, 900, order=5), signals=(arrival,))
            self.assertEqual((ended.blocked, ended.fills[0].kind), ((3,), "stop"))
            self.assertFalse(sim.state.occupied)
            after = sim.push(tick(5, NOW + 2300, 1099, order=6),
                             signals=(first, rival, arrival, fresh))
            self.assertEqual(after.selected, 4)
            self.assertCountEqual(after.blocked, (1, 2, 3))
            self.assertEqual(sim.state.waiting, 4)
