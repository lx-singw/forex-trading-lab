"""S16 execution through the original quotes, price decisions and UTC ledgers."""

from copy import deepcopy
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import Quote
from forex_demo_lab.program23.inter_equity import Candidate
from forex_demo_lab.program23.pilot import _days

from .ie_tapes import BASE, EXIT, H4, O, U, W, at, fixture


@lru_cache(maxsize=4)
def prefix(policy, short):
    """Share only identical, unscored deliveries before the earliest perturbation."""
    panel, tape = fixture(short=short)
    n = next(i for i, e in enumerate(tape) if e.receipt_ms >= O - 6 * H4)
    engine = Candidate(panel, policy, "base")
    return panel, tape[:n], engine, tuple(engine.push(e) for e in tape[:n])


def play(policy="IE-A", *, short=False, profile="base", **kwargs):
    panel, tape = fixture(short=short, **kwargs)
    rows = ()
    if profile == "base":
        original, inputs, shared, rows = prefix(policy, short)
        if panel != original or tape[:len(inputs)] != inputs:
            raise AssertionError("warmup mismatch")
        engine = deepcopy(shared)
    else:
        engine = Candidate(panel, policy, profile)
    rows += tuple(engine.push(e) for e in tape[len(rows):])
    final = engine.finish()
    days = _days(panel, profile, rows, final)
    return rows, final, tuple(d.change for d in days)


def quote(rows, stamp):
    return next(r for r in rows if type(r.update.step.event) is Quote
                and r.update.step.event.source_ms == stamp)


def fills(rows):
    return [(f.kind, f.price - BASE, f.steps) for row in rows for f in row.execution.fills]


class AccountTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_x04_exact_three_r_and_one_point_short(self):
        # Move Y to 945. The slipped buy at 1108 is 164 above the stop.
        # Changing only T from 1600 to 1599 removes one reward point.
        for target in (1600, 1599):
            rows, final, changes = play(overrides=((at(6, 15, 20), 945, 10),
                                                   (O - 6 * H4, target, 10)))
            item = quote(rows, U + 3000)
            self.assertEqual(quote(rows, U).execution.active.signal.target, BASE + target)
            if target == 1600:
                plan = item.execution.active.terms.plan
                self.assertEqual((plan.entry - BASE, plan.stop - BASE), (1108, 944))
                self.assertEqual(BASE + target - plan.entry, 3 * (plan.entry - plan.stop))
                self.assertEqual(fills(rows), [("entry", 1108, 14), ("target", 1600, 14)])
            else:
                self.assertEqual(item.execution.vetoes, ("room",))
                self.assertFalse(item.update.state.occupied)
                self.assertEqual((fills(rows), final.fees, changes), ([], 0, (0, 0, 0)))

    def test_x05_base_decision_quote_and_reflection(self):
        for short, prices in ((False, (1096, 1106, 1108, 999, 1600)),
                              (True, (1504, 1514, 1502, 1611, 1010))):
            rows, final, changes = play(short=short)
            warm = [b.frame for r in rows for b in r.execution.publication.bars
                    if b.published_ms < O]
            self.assertEqual((warm.count("H4"), warm.count("H1"), warm.count("M15")),
                             (128, 531, 2124))
            trigger = quote(rows, U)
            self.assertEqual(trigger.execution.active.ready_ms, U + 2000)
            self.assertEqual(quote(rows, U + 2000).execution.actions, ("wait",))
            item = quote(rows, U + 3000)
            self.assertEqual(item.execution.actions, ("entry", "protect"))
            q, terms = item.update.step.event, item.execution.active.terms
            self.assertEqual((q.bid, q.ask, terms.plan.entry, item.update.protected, terms.target),
                             tuple(BASE + x for x in prices))
            self.assertEqual((item.update.entered, item.update.fees), (21, F("0.735")))
            if not short:
                self.assertEqual(item.update.state.margin, F("2333.268"))
            self.assertEqual((final.fees, changes), (F("1.47"), (F("101.85"), 0, 0)))

    def test_x06_independent_size_after_entry_slippage(self):
        for policy, profile, buy, sell, steps, risk, net in (
            ("IE-A", "base", 1108, 1502, 21, "24.78", "101.85"),
            ("IE-A", "adverse", 1111, 1499, 19, "24.13", "91.01"),
            ("IE-C", "base", 1048, 1562, 43, "24.94", "234.35"),
            ("IE-C", "adverse", 1051, 1559, 37, "24.79", "199.43"),
        ):
            for short in (False, True):
                with self.subTest(policy=policy, profile=profile, short=short):
                    rows, final, changes = play(policy, profile=profile, short=short)
                    stamp = U if policy == "IE-A" else W
                    trade = quote(rows, stamp + 3000)
                    self.assertEqual(trade.update.state.commitment.size.risk, F(risk))
                    self.assertEqual(trade.update.protected, BASE + (1611 if short else 999))
                    self.assertEqual(fills(rows), [("entry", sell if short else buy, steps),
                                                   ("target", 1010 if short else 1600, steps)])
                    self.assertEqual((changes, final.cash), ((F(net), 0, 0), 10000 + F(net)))

    def test_x07_base_stop_and_gap(self):
        for outcome, exit_price, loss in (("stop", 997, "24.78"), ("gap", 898, "45.57")):
            rows, final, changes = play(outcome=outcome)
            self.assertEqual(fills(rows), [("entry", 1108, 21), ("stop", exit_price, 21)])
            self.assertEqual((changes, final.carry), ((-F(loss), 0, 0), 0))

    def test_x08_deeper_entry_gap_loss_and_target_cap(self):
        rows, final, changes = play("IE-C", outcome="gap")
        self.assertEqual(fills(rows), [("entry", 1048, 43), ("stop", 898, 43)])
        self.assertEqual(changes, (-F("67.51"), 0, 0))
        rows, final, changes = play("IE-C", overrides=((EXIT, 1650, 10),))
        self.assertEqual(fills(rows), [("entry", 1048, 43), ("target", 1600, 43)])
        self.assertEqual(changes, (F("234.35"), 0, 0))
        self.assertEqual(final.peak, final.cash)

    def test_x09_short_ask_only_stop_even_above_entry_spread_cap(self):
        for offset, spread in ((1001, 12), (1005, 16)):
            rows, final, changes = play(short=True, overrides=((EXIT - 1000, offset, 10),
                                                               (EXIT, offset, spread)))
            before, after = quote(rows, EXIT - 1000), quote(rows, EXIT)
            self.assertEqual(before.update.state.held, 21)
            self.assertEqual(before.update.step.event.bid, after.update.step.event.bid)
            self.assertLess(after.update.step.event.bid, BASE + 1600)
            self.assertEqual(after.update.step.event.ask, BASE + 1611)
            self.assertEqual(fills(rows), [("entry", 1502, 21), ("stop", 1613, 21)])
            self.assertEqual(changes, (-F("24.78"), 0, 0))

    def test_x10_wednesday_charge_precedes_coincident_stop(self):
        rows, final, changes = play(outcome="carry")
        midnight = quote(rows, at(24))
        self.assertEqual(midnight.execution.actions, ("roll", "stop"))
        self.assertEqual([r.update.carry for r in rows if r.update.carry], [F("1.89")])
        self.assertEqual(fills(rows), [("entry", 1108, 21), ("stop", 997, 21)])
        self.assertEqual((final.carry, final.fees, final.cash), (F("1.89"), F("1.47"), F("9973.33")))
        self.assertEqual(changes, (F("4.83"), -F("31.50"), 0))
