"""S04 decision clocks, quote sides, spread vetoes and committed crossings."""

from dataclasses import replace
from datetime import date, time
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote, Watermark
from forex_demo_lab.program23.civil import NY, Session, civil_ms
from forex_demo_lab.program23.simulation import Partition, Signal, Simulator

from .timing import SCENARIOS


DAY = date(2026, 3, 12)
AT = civil_ms(DAY, time(8, 50, 1), NY)
END = AT + 3600000
ALL = ("CL-A", "JEA-A", "IE-A", "TM-B", "ICT-A")


def intent(policy, expiry=AT + 600000):
    if policy == "IE-A":
        return Signal(1, "buy", 111300, 112000, expiry, line=111410)
    return Signal(1, "buy", 111180, 112000, expiry, limit=111340)


def trigger(policy="ICT-A", *, signal=None, profile="base", now=AT, end=END):
    sim = Simulator(policy, profile, sessions=(Session(DAY, now - 1, end),),
                    frames=("M5",), known_ms=now - 2,
                    partition=Partition(end - 200, end - 100, end))
    announced = sim.push(Clock(seq=1, order=1, receipt_ms=now),
                         signals=(signal or intent(policy),))
    assert announced.active.ready_ms == now + 2000
    return sim


def q(n, offset, bid=1400, spread=10, *, source=None, base=AT):
    return Quote(seq=n, order=n + 1, receipt_ms=base + offset,
                 source_ms=base + (offset if source is None else source),
                 bid=110000 + bid, ask=110000 + bid + spread)


class ExecutionTests(unittest.TestCase):
    def test_s04_strict_readiness_and_bid_only(self):
        # ICT/X01–03. Feed each delivered observation from the S04 time slice.
        sim = trigger()
        steps = []
        for n, tick in enumerate(SCENARIOS["strict-readiness"].tape[1:], 1):
            steps.append(sim.push(q(n, tick.receipt_ms, tick.bid, tick.ask - tick.bid,
                                    source=tick.source_ms)))
        self.assertEqual([r.actions for r in steps], [("wait",)] * 3 + [
            ("reserve",), ("wait",), ("entry", "protect")])
        self.assertEqual([r.update.state.reserved for r in steps], [0, 0, 0, 14, 14, 0])
        self.assertEqual((steps[-1].fills[0].price, sim.state.stop), (111340, 111179))
        self.assertEqual(steps[1].update.step.event.receipt_ms, civil_ms(DAY, time(8, 50, 3), NY))

    def test_both_clocks_must_be_strictly_later(self):
        for policy in ALL:
            sim = trigger(policy)
            for n, (stamp, arrival) in enumerate(((1999, 1999), (2000, 2000), (2000, 2010)), 1):
                waiting = sim.push(q(n, arrival, source=stamp))
                self.assertEqual((waiting.actions, sim.state.waiting), (("wait",), 1))
                self.assertFalse(waiting.fills)
            success = sim.push(q(4, 2011, source=2001))
            self.assertEqual(success.actions, ("entry", "protect") if policy == "IE-A"
                             else ("reserve",))

    def test_overlapping_clock_is_unknown(self):
        for policy in ALL:
            sim = trigger(policy)
            before = sim.state
            ambiguous = replace(q(1, 2004, source=2001), source_error_ms=2)
            with self.assertRaisesRegex(InputError, "ambiguous-readiness"):
                sim.push(ambiguous)
            self.assertTrue(sim.halted)
            self.assertEqual(sim.state, before)
            with self.assertRaisesRegex(InputError, "halted"):
                sim.push(q(2, 2005))

    def test_first_decision_spread_cap_no_retry(self):
        for policy in ALL:
            for spread in (15, 16):
                sim = trigger(policy)
                decision = sim.push(q(1, 2001, spread=spread))
                if spread == 15:
                    self.assertEqual(decision.vetoes, ())
                    self.assertTrue(sim.state.reserved or sim.state.held)
                else:
                    self.assertEqual(decision.vetoes, ("spread",))
                    self.assertFalse(sim.state.occupied)
                    later = sim.push(q(2, 2002), signals=(intent(policy),))
                    self.assertFalse(later.fills)
                    self.assertFalse(sim.state.occupied)
                    self.assertEqual(later.blocked, (1,))

    def test_bid_or_ask_only_then_exact_or_cross(self):
        for side in ("buy", "sell"):
            for cross in (0, 1):
                signal = intent("CL-A") if side == "buy" else Signal(
                    1, "sell", 111520, 110700, AT + 600000, limit=111340)
                sim = trigger("CL-A", signal=signal)
                admission = sim.push(q(1, 2001, 1400 if side == "buy" else 1300))
                self.assertFalse(admission.fills)
                self.assertEqual(admission.actions, ("reserve",))
                # New events at the same millisecond still have distinct identities.
                if side == "buy":
                    before, touch, level = q(2, 2001, 1340, 11), q(3, 2001, 1340 - cross), 111350
                else:
                    before, touch, level = q(2, 2001, 1330), q(3, 2001, 1340 + cross), 111340
                self.assertFalse(sim.push(before).fills)
                filled = sim.push(touch)
                self.assertEqual([(f.kind, f.price) for f in filled.fills], [("entry", level)])
                self.assertIsNone(sim.push(touch))
                self.assertEqual(sim.state.held, filled.fills[0].steps)

    def test_missed_entry_target_and_early_clock(self):
        for policy in ("CL-A", "JEA-A", "TM-B", "ICT-A"):
            for bid, reason in ((1340, "missed-entry"), (2000, "target-spent")):
                sim = trigger(policy)
                hit = sim.push(q(1, 1500, bid))
                self.assertEqual(hit.vetoes, (reason,))
                self.assertFalse(sim.push(q(2, 2001)).fills)
                self.assertFalse(sim.state.occupied)
            sim = trigger(policy)
            sim.push(q(1, 2001))
            spent = sim.push(q(2, 2010, 2000))
            self.assertEqual((spent.vetoes, spent.fills), (("target-spent",), ()))
            self.assertFalse(sim.push(q(3, 2011, 1300)).fills)
            self.assertEqual(sim.state.cash, 10000)

    def test_wide_crossing_and_immediate_stop(self):
        for policy in ("CL-A", "JEA-A", "TM-B", "ICT-A"):
            for profile, exit_price in (("base", 110998), ("adverse", 110995)):
                sim = trigger(policy, profile=profile)
                size = sim.push(q(1, 2001)).update.state.reserved
                step = sim.push(q(2, 2010, 1000, 40), price_veto=True, invalidated=True)
                self.assertEqual(step.actions, ("entry", "protect", "stop", "publish"))
                paid = 111350 if policy == "CL-A" else 111340
                self.assertEqual([(f.price, f.steps) for f in step.fills],
                                 [(paid, size), (exit_price, size)])
                self.assertEqual(step.update.protected, 111179)
                self.assertFalse(sim.state.occupied)
                self.assertLess(sim.state.cash, 9975)

    def test_p02_active_before_parent_loss_or_unarmed_miss(self):
        signal = Signal(1, "buy", 110980, 111600, AT + 50000, limit=111080)
        for profile, price in (("base", 110968), ("adverse", 110965)):
            sim = trigger("JEA-A", signal=signal, profile=profile)
            sim.push(q(1, 2001, 1280))
            step = sim.push(q(2, 2002, 970), invalidated=True)
            self.assertEqual([f.price for f in step.fills], [111080, price])
            sim = trigger("JEA-A", signal=signal, profile=profile)
            step = sim.push(q(1, 2002, 970), invalidated=True)
            self.assertFalse(step.fills)
            self.assertEqual(sim.state.cash, 10000)
            self.assertIn("missed-entry", step.vetoes)

    def test_activation_cannot_backdate_to_an_old_source(self):
        sim = trigger("TM-B")
        sim.push(q(1, 4000, source=2003))
        with self.assertRaisesRegex(InputError, "unproven-execution-order"):
            sim.push(q(2, 4001, bid=1300, source=2004))
        self.assertTrue(sim.halted)
        self.assertEqual(sim.state.cash, 10000)
        # If the cutoff is already due, no crossing can matter.
        sim = trigger("TM-B", signal=intent("TM-B", expiry=AT + 4001))
        sim.push(q(1, 4000, source=2003))
        self.assertEqual(sim.push(q(2, 4001, bid=1300, source=2004)).actions, ("expire",))

    def test_original_chart_boundary_survives_delayed_publication(self):
        end = AT - AT % 300000
        for bid in (1340, 1400):
            sim = Simulator("ICT-A", "base", sessions=(Session(DAY, end - 300000, END),),
                            frames=("M5",), known_ms=end - 300001,
                            partition=Partition(END - 2, END - 1, END))
            sim.push(Quote(seq=1, order=1, receipt_ms=end - 1, source_ms=end - 1,
                           bid=111400, ask=111410))
            sim.push(Quote(seq=2, order=2, receipt_ms=end, source_ms=end,
                           bid=110000 + bid, ask=110010 + bid))
            proof = Watermark(seq=3, order=3, until_ms=end, receipt_ms=end + 1000)
            result = sim.push(proof, signals=(replace(intent("ICT-A"), frame="M5"),))
            self.assertEqual(result.publication.bars[0].low, 111400)
            self.assertEqual(result.vetoes, ("missed-entry",) if bid == 1340 else ())
            self.assertEqual(sim.state.occupied, bid == 1400)
            if sim.active:
                self.assertEqual(sim.active.ready_ms, end + 3000)

    def test_overshoot_only_books_capped_exit_prices(self):
        for policy, caps, cash in (("ICT-A", [112000], "10091.42"),
                                   ("CL-A", [111692, 112000], "10058.68")):
            sim = trigger(policy)
            sim.push(q(1, 2001))
            opened = sim.push(q(2, 2002, 1330))
            step = sim.push(q(3, 2003, 5000))
            self.assertEqual(step.prior, opened.active)
            self.assertEqual(step.before, opened.update.state)
            self.assertEqual([f.price for f in step.fills], caps)
            self.assertEqual((sim.state.peak, sim.state.cash), (F(cash), F(cash)))
            self.assertIsNone(step.active)

    def test_room_one_point_short_cannot_retry_with_a_farther_target(self):
        for target in (111661, 111662, 111663):
            signal = replace(intent("TM-B"), target=target)
            sim = trigger("TM-B", signal=signal)
            result = sim.push(q(1, 2001))
            if target == 111661:
                self.assertEqual(result.vetoes, ("room",))
                farther = replace(signal, target=112500)
                self.assertEqual(sim.push(q(2, 5000), signals=(farther,)).blocked, (1,))
                self.assertFalse(sim.state.occupied)
            else:
                self.assertEqual(result.active.terms.target, target)
                self.assertEqual(result.active.terms.plan.stop, 111179)

    def test_conflicting_redelivery_cannot_rewrite_a_fill(self):
        for conflict in ("price", "veto", "signal", "funds"):
            sim = trigger()
            sim.push(q(1, 2001))
            event = q(2, 2002, 1330)
            report = sim.push(event)
            self.assertIsNone(sim.push(event))
            self.assertEqual(sim.state, report.update.state)
            changed = replace(event, bid=111329) if conflict == "price" else event
            kwargs = {"price": {}, "veto": {"invalidated": True},
                      "signal": {"signals": (replace(intent("ICT-A"), origin=2),)},
                      "funds": {"free": 0}}[conflict]
            with self.assertRaisesRegex(InputError, "conflicting-delivery"):
                sim.push(changed, **kwargs)
            self.assertTrue(sim.halted)
            self.assertEqual(sim.state, report.update.state)

    def test_caller_cannot_rewrite_pending_or_protected_terms(self):
        signal = intent("ICT-A")
        sim = trigger(signal=signal)
        object.__setattr__(signal, "limit", 111390)
        step = sim.push(q(1, 2001))
        object.__setattr__(step.active.terms.plan, "stop", 111300)
        object.__setattr__(step.active, "end_ms", -1)
        opened = sim.push(q(2, 2010, 1330))
        self.assertEqual((opened.fills[0].price, sim.state.stop), (111340, 111179))

    def test_short_side_only_widening_uses_frozen_stop(self):
        signal = Signal(1, "sell", 111520, 110700, AT + 60000, limit=111340)
        sim = trigger("JEA-A", signal=signal)
        sim.push(q(1, 2001, 1300))
        opened = sim.push(q(2, 2002, 1340))
        self.assertEqual(opened.update.protected, 111531)
        hit = sim.push(q(3, 2003, 1340, 191))
        self.assertEqual([(f.kind, f.price) for f in hit.fills], [("stop", 111533)])
        self.assertFalse(sim.state.occupied)

    def test_unprovable_or_malformed_decisions_fail_closed(self):
        original = intent("ICT-A")
        for kwargs in (dict(covered=False), dict(signals=(original, original)),
                       dict(signals=(replace(original, parent_ms=AT + 5000),)),
                       dict(signals=(replace(original, frame="H4"),)),
                       dict(signals=(replace(original, limit=None),)),
                       dict(free=1.0), dict(price_veto=1)):
            sim = trigger()
            with self.assertRaises(InputError):
                sim.push(q(1, 2001), **kwargs)
            self.assertTrue(sim.halted)
            self.assertEqual((sim.state.cash, sim.state.held), (10000, 0))
