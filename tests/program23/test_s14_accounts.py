"""CL-A and CL-B full quote paths, independent cash oracles and rejection tests."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import InputError, Quote
from forex_demo_lab.program23.cl_ledger import compare, pair, reconcile
from forex_demo_lab.program23.comlucro import Candidate, POLICIES

from .cl_tapes import BASE, C, E, HOUR, M15, T, fixture


@lru_cache(maxsize=8)
def prefix(policy, profile, short):
    panel, tape = fixture(short=short)
    n = next(i for i, e in enumerate(tape) if e.receipt_ms >= T)
    run = Candidate(panel, policy, profile)
    return panel, tape[:n], run, tuple(run.push(e) for e in tape[:n])


def account(policy, *, profile="base", short=False, branch=None, outcome="target", overrides=()):
    panel, tape = fixture(branch or policy, short=short, outcome=outcome, overrides=overrides)
    original, shared, run, first = prefix(policy, profile, short)
    if panel != original or shared != tape[:len(shared)]:
        raise AssertionError("prefix differs")
    engine = deepcopy(run)
    rows = first + tuple(engine.push(e) for e in tape[len(first):])
    return reconcile(panel, policy, profile, tape, rows, engine.finish())


def at(run, stamp):
    return next(row for row in run.rows if row and row.update.step.event.receipt_ms == stamp)


class AccountTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def check_card(self, policy, short, profile, quotes, steps, risk, gross, commission, net):
        run = account(policy, short=short, profile=profile)
        item, = run.outcomes
        decision = item.decision
        self.assertEqual((decision.choice, decision.turn.sweep), (policy, "present"))
        self.assertEqual((decision.parent.bar.end_ms, decision.turn.start_ms,
                          decision.turn.confirmation.end_ms), (E, T, C))
        self.assertEqual(decision.turn.k - BASE, 1290 if short else 1110)
        self.assertEqual(item.activation.source_ms, C + 2101)
        self.assertEqual(at(run, C + 2100).update.state.waiting, decision.number)
        opening = at(run, C + 2101)
        self.assertEqual((opening.update.state.reserved, opening.update.state.held), (steps, 0))
        self.assertEqual((item.reserved, item.risk), (steps, F(risk)))
        self.assertEqual(opening.execution.active.signal.expires_ms, C + 4 * M15)
        terms = item.terms
        self.assertEqual((terms.plan.entry, terms.plan.stop, terms.first, terms.target),
                         tuple(BASE + price for price in quotes))
        self.assertTrue(terms.plan.split)
        self.assertEqual(item.touch, "through" if policy == "CL-A" else "exact")
        self.assertEqual(item.exposure_ms, 2000)
        self.assertEqual([(f.kind, f.steps, f.price - BASE) for f in item.fills],
                         [("entry", steps, quotes[0]), ("first", steps // 2, quotes[2]),
                          ("target", steps // 2, quotes[3])])
        entry = at(run, C + 3000)
        partial = at(run, C + 4000)
        self.assertEqual(entry.execution.actions, ("entry", "protect"))
        self.assertEqual(entry.update.protected, BASE + quotes[1])
        self.assertEqual((partial.update.state.held, partial.update.state.stop),
                         (steps // 2, entry.update.protected))
        self.assertEqual(partial.update.state.margin * 2, entry.update.state.margin)
        self.assertEqual((item.gross, item.fees, item.carry, item.net),
                         (F(gross), F(commission), 0, F(net)))
        self.assertEqual(tuple(d.change for d in run.days), (0, 0, 0, F(net), 0))
        self.assertEqual(run.state.cash, 10000 + F(net))
        return item

    def test_a01_block_and_mirror_equal_exits(self):
        for short, quotes in ((False, (1095, 999, 1287, 1450)), (True, (1315, 1411, 1123, 960))):
            for profile, risk, fee, net in (("base", "23.10", "1.54", "58.63"),
                                            ("adverse", "24.42", "2.20", "57.97")):
                item = self.check_card("CL-A", short, profile, quotes, 22, risk, "60.17", fee, net)
                leg = item.decision.leg
                self.assertEqual(len(leg.gaps), 1)
                self.assertEqual(leg.block.start_ms, T)
                self.assertEqual(leg.limit - BASE, 1315 if short else 1085)

    def test_b01_retracement_and_mirror_equal_exits(self):
        for short, quotes in ((False, (1069, 999, 1209, 1450)), (True, (1341, 1411, 1201, 960))):
            for profile, steps, risk, gross, fee, net in (
                    ("base", 30, "23.70", "78.15", "2.10", "76.05"),
                    ("adverse", 28, "23.80", "72.94", "2.80", "70.14")):
                item = self.check_card("CL-B", short, profile, quotes, steps, risk, gross, fee, net)
                leg = item.decision.leg
                self.assertFalse(leg.gaps)
                self.assertEqual(leg.raw - BASE, F("1340.4") if short else F("1059.6"))
                self.assertEqual(leg.limit - BASE, 1341 if short else 1059)
                self.assertEqual(leg.v, BASE + 1200)

    def test_b02_one_tick_switch_on_same_origin(self):
        branches = []
        for low, choice in ((1085, "CL-B"), (1086, "CL-A")):
            values = dict(branch="CL-B", overrides=((C - M15 + 10000, low, 10),))
            report = pair(*(account(policy, **values) for policy in POLICIES))
            a, b = report.a.outcomes[0], report.b.outcomes[0]
            branches.append(a.decision)
            self.assertEqual(a.decision, b.decision)
            self.assertEqual(a.decision.choice, choice)
            self.assertEqual(len(a.decision.leg.gaps), int(low == 1086))
            self.assertEqual(dict(report.counts)[choice], 1)
            self.assertEqual((bool(a.fills), bool(b.fills)), (choice == "CL-A", choice == "CL-B"))
            self.assertEqual((b if choice == "CL-A" else a).reason, "other-branch")
        self.assertEqual(branches[0].parent.key, branches[1].parent.key)
        self.assertEqual(branches[0].turn.quote, branches[1].turn.quote)

    def test_a02_neither_means_no_attempt_in_either_book(self):
        for branch, reason in (("CL-A", "no-block"), ("CL-B", "spent-entry")):
            report = pair(*(account(p, branch=branch, outcome="reject") for p in POLICIES))
            self.assertEqual(dict(report.counts), {"CL-A": 0, "CL-B": 0, "neither": 1})
            for cell in (report.a, report.b):
                item, = cell.outcomes
                self.assertEqual((item.decision.leg.branch, item.reason), (branch, reason))
                self.assertFalse(any(row.execution.signals or row.update.state.occupied
                                     for row in cell.rows))
                self.assertEqual(cell.state.cash, 10000)

    def test_admission_cannot_reclassify_a_valid_leg(self):
        for branch in POLICIES:
            settings = dict(branch=branch, overrides=((C + 2101, 1140, 16),))
            a, b = (account(p, **settings) for p in POLICIES)
            report = pair(a, b)
            self.assertEqual(dict(report.counts)[branch], 1)
            for cell in (a, b):
                item, = cell.outcomes
                self.assertEqual(item.reason, "spread" if branch == cell.policy else "other-branch")
                self.assertEqual((item.net, item.fills), (0, ()))
        # Scale chart distances until only 0.01 lot fits. No rounding up.
        panel, tape = fixture()
        tape = tuple(replace(e, bid=BASE + 16 * (e.bid - BASE),
                             ask=BASE + 16 * (e.bid - BASE) + 10)
                     if type(e) is Quote else e for e in tape)
        engine = Candidate(panel, "CL-A", "base")
        rows = tuple(engine.push(e) for e in tape)
        item, = reconcile(panel, "CL-A", "base", tape, rows, engine.finish()).outcomes
        self.assertEqual((item.decision.choice, item.reason, item.reserved),
                         ("CL-A", "below-minimum", 0))

    def test_strict_room_uses_translated_prices(self):
        # Entry 1096, stop 919, 2R = 1450. One point of extra room passes.
        for u, spread, reason in ((920, 11, "room"), (922, 12, "target")):
            cell = account("CL-A", overrides=((T + 11000, u, 10), (C + 2101, 1140, spread)))
            item, = cell.outcomes
            self.assertEqual(item.decision.choice, "CL-A")
            self.assertEqual(item.reason, reason)
            if item.terms:
                self.assertEqual(item.terms.target - item.terms.first, 1)
            else:
                self.assertFalse(item.fills)

    def test_equal_legs_on_overshoot_and_original_stop_on_remainder(self):
        for policy, steps, gain, stopped in (("CL-A", 11, "58.63", "8.80"),
                                             ("CL-B", 15, "76.05", "8.10")):
            cell = account(policy, outcome="both")
            first, last = at(cell, C + 4000).execution.fills
            item, = cell.outcomes
            self.assertEqual((first.steps, last.steps), (steps, steps))
            self.assertEqual((first.price, last.price), (item.terms.first, item.terms.target))
            self.assertEqual(item.net, F(gain))
            cell = account(policy, outcome="stop")
            item, = cell.outcomes
            self.assertEqual(at(cell, C + 4000).update.state.stop, BASE + 999)
            self.assertEqual((item.fills[-1].kind, item.fills[-1].price), ("stop", BASE + 997))
            self.assertEqual(item.net, F(stopped))

    def test_first_half_only_financed_at_rollover(self):
        midnight = E + 16 * HOUR
        cell = account("CL-A", overrides=((C + 5000, 1300, 10), (midnight, 1450, 10)))
        item, = cell.outcomes
        self.assertEqual((item.carry, item.net), (F("0.33"), F("58.30")))
        self.assertEqual(at(cell, midnight).update.boundaries[-1].held, 11)
        self.assertEqual(sum(d.change for d in cell.days), F("58.30"))

    def test_gap_fill_and_immediate_loss(self):
        cell = account("CL-A", overrides=((C + 3000, 900, 60),))
        item, = cell.outcomes
        self.assertEqual([(f.kind, f.steps, f.price - BASE) for f in item.fills],
                         [("entry", 22, 1095), ("stop", 22, 898)])
        self.assertEqual(item.exposure_ms, 0)
        self.assertEqual(item.net, F("-44.88"))
        self.assertGreater(-item.net, item.risk)
        self.assertEqual(at(cell, C + 3000).execution.actions, ("entry", "protect", "stop"))

    def test_pre_activation_touch_and_exclusive_fourth_close(self):
        for delta in (0, 50, 2100, 2101):
            item, = account("CL-B", overrides=((C + delta, 1059, 11),)).outcomes
            self.assertEqual((item.reason, item.net), ("missed-entry", 0))
        for delta in (-1, 0):
            boundary = C + 4 * M15
            cell = account("CL-B", outcome="miss", overrides=((C + 3000, 1059, 20),
                           (boundary + delta, 1059, 10), (boundary + 2000, 1450, 10)))
            item, = cell.outcomes
            self.assertEqual(item.reason, "target" if delta < 0 else "deadline")
            self.assertEqual(bool(item.fills), delta < 0)

    def test_independent_order_and_account_evidence(self):
        panel, tape = fixture()
        report = compare(panel, tape, "base", reverse=True)
        direct = pair(*(account(p, branch="CL-A") for p in POLICIES))
        self.assertTrue(report == direct)
        with self.assertRaisesRegex(InputError, "unpaired-cl-input"):
            pair(report.a, replace(report.b, profile="adverse"))
        cell = report.a
        with self.assertRaisesRegex(InputError, "missing-cl-receipt"):
            reconcile(panel, cell.policy, cell.profile, tape, cell.rows[:-1] + (None,), cell.state)
        with self.assertRaisesRegex(InputError, "unreconciled-cl-account"):
            reconcile(panel, cell.policy, cell.profile, tape, cell.rows,
                      replace(cell.state, gross=cell.state.gross + 1))
