"""S21 CL-C. Quote-side and cash checks from chart proof through the last half."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23.cl_ledger import _days
from forex_demo_lab.program23.events import Clock, InputError, Quote
from forex_demo_lab.program23.turn import Candidate

from .cameron_tapes import ACTIVATE, BASE, C, EXIT, FILL, FIRST, M5, T, fixture


@lru_cache(maxsize=4)
def prefix(short, profile):
    """Preserve each independently admitted history only up to the start of t."""
    panel, tape = fixture(short=short)
    history = tuple(e for e in tape if e.receipt_ms < T)
    cell = Candidate(panel, "CL-C", profile)
    rows = tuple(cell.push(e) for e in history)
    return panel, history, cell, rows


def account(*, short=True, profile="base", outcome="target", overrides=(), missing=False):
    panel, tape = fixture(short=short, outcome=outcome, overrides=overrides)
    before, history, initial, rows = prefix(short, profile)
    if before != panel or history != tape[:len(rows)]:
        raise AssertionError("different CL-C history")
    engine = deepcopy(initial)
    tail = []
    for event in tape[len(rows):]:
        if missing and type(event) is Quote and event.source_ms >= panel.partition.liquidate_ms:
            event = replace(event, tradeable=False)
        tail.append(engine.push(event))
        if engine.halted:
            break
    rows += tuple(tail)
    if not missing:
        final = engine.finish()
        days = _days(panel, profile, rows, final)
        if final.carry or tuple(d.change for d in days) != (0, final.cash - 10000):
            raise AssertionError("unreconciled CL-C settlement")
    return engine, rows


def at(rows, instant):
    return next(r for r in rows if r.update.step.event.receipt_ms == instant)


def fills(rows):
    return [(f.kind, f.price - BASE, f.steps) for r in rows for f in r.execution.fills]


class SplitTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_c01_midpoint_limit_stops_and_two_exact_target_halves(self):
        for short, prices in ((False, (1100, 999, 1302, 1450)), (True, (1310, 1411, 1108, 960))):
            for profile, qty, risk, gross, fee, net in (
                    ("base", 22, "24.20", "60.72", "1.54", "59.18"),
                    ("adverse", 20, "23.20", "55.20", "2.00", "53.20")):
                engine, rows = account(short=short, profile=profile)
                proof, = (r for r in rows if r.execution.signals)
                self.assertEqual(proof.update.step.event.receipt_ms, C + 100)
                claim = proof.execution.active
                self.assertEqual(claim.signal.limit, BASE + (1310 if short else 1090))
                self.assertEqual((claim.ready_ms, claim.signal.expires_ms), (C + 2100, C + 4 * M5))
                self.assertEqual(at(rows, C + 2100).execution.actions, ("wait",))
                activation = at(rows, ACTIVATE)
                terms = activation.execution.active.terms
                self.assertEqual((terms.plan.entry, terms.plan.stop, terms.first, terms.target),
                                 tuple(BASE + p for p in prices))
                self.assertTrue(terms.plan.split)
                self.assertEqual(activation.update.state.reserved_risk, F(risk))
                miss = at(rows, C + 2500)
                quote = miss.update.step.event
                self.assertEqual((quote.bid - BASE, quote.ask - BASE),
                                 (1309, 1319) if short else (1090, 1101))
                self.assertEqual((miss.update.state.reserved, miss.update.state.held), (qty, 0))
                entry, partial, last = (at(rows, t) for t in (FILL, FIRST, EXIT))
                self.assertEqual(entry.execution.actions, ("entry", "protect"))
                self.assertEqual(entry.update.protected, BASE + prices[1])
                self.assertEqual((partial.update.state.held, partial.update.state.stop),
                                 (qty // 2, entry.update.protected))
                self.assertEqual(2 * partial.update.state.margin, entry.update.state.margin)
                self.assertFalse(last.update.state.occupied)
                self.assertEqual((entry.update.fees, partial.update.fees, last.update.fees),
                                 (F(fee) / 2, F(fee) / 4, F(fee) / 4))
                self.assertEqual(fills(rows), [("entry", prices[0], qty),
                                               ("first", prices[2], qty // 2),
                                               ("target", prices[3], qty // 2)])
                self.assertEqual((engine.state.gross, engine.state.fees, engine.state.cash),
                                 (F(gross), F(fee), 10000 + F(net)))

    def test_stationary_sale_bid_wider_ask_stops_only_the_protected_remainder(self):
        # Bid 1390 stays below the chart stop. Ask alone crosses 1411.
        changes = ((EXIT - 1, 1010, 10), (EXIT, 1010, 21), (EXIT + 1, 1450, 10))
        for profile, qty, cover, net in (("base", 11, 1413, "9.35"),
                                         ("adverse", 10, 1416, "7.60")):
            engine, rows = account(profile=profile, overrides=changes)
            prior, hit = at(rows, EXIT - 1), at(rows, EXIT)
            before, after = prior.update.step.event, hit.update.step.event
            self.assertEqual((before.bid - BASE, after.bid), (1390, before.bid))
            self.assertEqual((before.ask - BASE, after.ask - BASE), (1400, 1411))
            self.assertEqual((prior.update.state.held, prior.update.state.stop), (qty, BASE + 1411))
            self.assertEqual(hit.execution.actions, ("stop",))
            self.assertEqual(fills(rows), [("entry", 1310, qty * 2), ("first", 1108, qty),
                                           ("stop", cover, qty)])
            self.assertEqual(engine.state.cash, 10000 + F(net))

    def test_sale_cost_translation_is_frozen_at_activation(self):
        # A 12-point activation spread sets 1413, 1104 and 962. Neither a
        # later 20-point ask nor a 10-point spread can redefine these levels.
        changes = ((ACTIVATE, 1140, 12), (FILL, 1089, 20),
                   (FIRST, 1306, 20), (FIRST + 1, 1306, 10),
                   (EXIT, 1450, 13), (EXIT + 1, 1450, 12))
        engine, rows = account(overrides=changes)
        terms = at(rows, ACTIVATE).execution.active.terms
        self.assertEqual((terms.spread, terms.plan.stop - BASE, terms.first - BASE,
                          terms.target - BASE), (12, 1413, 1104, 962))
        self.assertEqual(at(rows, FILL).update.entered, 22)
        for stamp, qty in ((FIRST, 22), (EXIT, 11)):
            self.assertEqual(at(rows, stamp).execution.active.terms, terms)
            self.assertEqual(at(rows, stamp).update.state.held, qty)
            self.assertFalse(at(rows, stamp).execution.fills)
        self.assertEqual(fills(rows), [("entry", 1310, 22), ("first", 1104, 11),
                                       ("target", 962, 11)])
        self.assertEqual(engine.state.cash, F("10059.40"))

    def test_sale_gap_through_limit_and_stop_fills_then_covers_all(self):
        for profile, qty, cover, loss in (("base", 22, 1512, "45.98"),
                                          ("adverse", 20, 1515, "43.00")):
            engine, rows = account(profile=profile, outcome="gap")
            gap = at(rows, FILL)
            self.assertEqual(gap.update.step.event.ask, BASE + 1510)
            self.assertEqual(gap.execution.actions, ("entry", "protect", "stop"))
            self.assertEqual(gap.update.protected, BASE + 1411)
            self.assertEqual(fills(rows), [("entry", 1310, qty), ("stop", cover, qty)])
            self.assertEqual(engine.state.cash, 10000 - F(loss))
            self.assertGreater(F(loss), at(rows, ACTIVATE).update.state.reserved_risk)

    def test_gap_after_the_first_target_covers_only_the_remainder_at_the_observed_ask(self):
        for profile, half, cover, loss in (("base", 11, 1622, "13.64"),
                                            ("adverse", 10, 1625, "13.30")):
            engine, rows = account(profile=profile, overrides=((EXIT, 800, 20),))
            partial = at(rows, FIRST).update.state
            self.assertEqual((partial.stop, partial.held), (BASE + 1411, half))
            self.assertEqual(at(rows, EXIT).update.step.event.ask, BASE + 1620)
            self.assertEqual(fills(rows), [("entry", 1310, 2 * half), ("first", 1108, half),
                                           ("stop", cover, half)])
            self.assertEqual(engine.state.cash, 10000 - F(loss))

    def test_sale_overshoot_pays_two_distinct_limits_in_one_delivery(self):
        engine, rows = account(outcome="both")
        crossed = at(rows, FIRST)
        self.assertEqual(crossed.update.step.event.ask, BASE + 950)
        self.assertEqual(crossed.update.exited, (11, 11))
        self.assertEqual(crossed.execution.actions, ("first", "target"))
        self.assertEqual(fills(rows), [("entry", 1310, 22), ("first", 1108, 11),
                                       ("target", 960, 11)])
        self.assertEqual(engine.state.cash, F("10059.18"))

    def test_distinct_final_objective_requires_strictly_more_than_two_r(self):
        for short in (False, True):
            for low in (926, 927):
                engine, rows = account(short=short, overrides=((T + 10000, low, 10),))
                activation = at(rows, ACTIVATE).execution
                if low == 926:
                    self.assertEqual(activation.vetoes, ("room",))
                    self.assertEqual((fills(rows), engine.state.cash), ([], 10000))
                else:
                    terms = activation.active.terms
                    self.assertEqual(abs(terms.first - terms.target), 2)
                    self.assertEqual([f[0] for f in fills(rows)], ["entry", "first", "target"])

    def test_premature_visit_or_rejected_spread_never_gets_another_attempt(self):
        for stamp, price, spread, reason in (
                (C + 1, 1090, 10, "missed-entry"), (ACTIVATE, 1090, 10, "missed-entry"),
                (ACTIVATE, 1140, 16, "spread")):
            engine, rows = account(overrides=((stamp, price, spread),))
            self.assertEqual([v for r in rows for v in r.execution.vetoes], [reason])
            self.assertEqual(sum(len(r.execution.signals) for r in rows), 1)
            self.assertEqual((fills(rows), engine.state.cash), ([], 10000))

    def test_sale_limit_expires_before_the_quote_at_the_fourth_bucket_end(self):
        end = C + 4 * M5
        for offset in (-1, 0):
            changes = ((end + offset, 1090, 10), (end + 1, 1450, 10))
            engine, rows = account(outcome="miss", overrides=changes)
            self.assertEqual(at(rows, ACTIVATE).execution.active.signal.expires_ms, end)
            if offset == 0:
                self.assertEqual(at(rows, end).execution.vetoes, ("deadline",))
                self.assertEqual((fills(rows), engine.state.cash), ([], 10000))
            else:
                self.assertEqual(at(rows, end - 1).update.entered, 22)
                self.assertEqual(engine.state.cash, F("10059.18"))

    def test_partition_clock_can_only_close_the_remaining_half_with_a_real_quote(self):
        partial = ((EXIT, 1140, 10),)
        engine, rows = account(overrides=partial)
        self.assertEqual(fills(rows), [("entry", 1310, 22), ("first", 1108, 11),
                                       ("clock", 1272, 11)])
        self.assertEqual(engine.state.cash, F("10024.86"))
        unresolved, broken = account(overrides=partial, missing=True)
        self.assertTrue(unresolved.halted)
        self.assertEqual(broken[-1].execution.actions, ("unresolved",))
        self.assertIs(type(broken[-1].update.step.event), Clock)
        self.assertEqual((unresolved.state.held, unresolved.state.stop, unresolved.state.equity),
                         (11, BASE + 1411, None))
        with self.assertRaises(InputError):
            unresolved.finish()
