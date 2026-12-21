"""Turtle Soup. Independently priced contact and recovery on invented quotes."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import Quote
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.pilot import _days
from forex_demo_lab.program23.turtle import Candidate

from .turtle_tapes import BASE, CONTACT, EXIT, OPEN, RETURN, at, fixture, midnight


@lru_cache(maxsize=8)
def prefix(policy, profile, short):
    """Snapshot an identical pre-08:30 prefix for suffix perturbations only."""
    study, tape = fixture(short=short)
    prior = tuple(e for e in tape if e.receipt_ms < midnight() + OPEN)
    engine = Candidate(study, policy, profile)
    rows = tuple(engine.push(e) for e in prior)
    return study, prior, engine, rows


def play(policy="ICT-G", profile="base", short=False, **kw):
    study, tape = fixture(short=short, **kw)
    base, prior, original, rows = prefix(policy, profile, short)
    if study != base or tape[:len(prior)] != prior:
        raise AssertionError("different pre-open history")
    engine = deepcopy(original)
    rows += tuple(engine.push(e) for e in tape[len(prior):])
    state = engine.finish()
    changes = tuple(d.change for d in _days(study, profile, rows, state))
    return rows, state, changes


def quote(rows, offset):
    stamp = midnight() + offset
    return next(r for r in rows if type(r.update.step.event) is Quote
                and r.update.step.event.source_ms == stamp)


def fills(rows):
    return [(f.kind, f.price - BASE, f.steps) for r in rows for f in r.execution.fills]


class AccountTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_g08_two_decisions_one_anchor_and_separate_risk(self):
        for policy, start, profile, buy, sell, size, risk, net in (
                ("ICT-G", CONTACT, "base", 1202, 1808, 40, "24.80", "316.40"),
                ("ICT-G-return", RETURN, "base", 1242, 1768, 24, "24.48", "180.24"),
                ("ICT-G", CONTACT, "adverse", 1205, 1805, 35, "24.85", "274.75"),
                ("ICT-G-return", RETURN, "adverse", 1245, 1765, 22, "24.42", "163.90")):
            for short in (False, True):
                with self.subTest(policy=policy, profile=profile, short=short):
                    rows, state, changes = play(policy, profile, short)
                    trigger = quote(rows, start)
                    self.assertEqual(trigger.execution.active.ready_ms, midnight() + start + 2000)
                    self.assertEqual(quote(rows, start + 2000).execution.actions, ("wait",))
                    entry = quote(rows, start + 3000)
                    self.assertEqual(entry.execution.actions, ("entry", "protect"))
                    q = entry.update.step.event
                    bid = 1190 if start == CONTACT else 1230
                    expected = BASE + (3000 - bid if short else bid)
                    self.assertEqual((q.bid, q.ask), (expected, expected + 10))
                    self.assertEqual(entry.update.protected, BASE + (1861 if short else 1149))
                    self.assertEqual(entry.update.state.commitment.size.risk, F(risk))
                    self.assertEqual(fills(rows), [("entry", sell if short else buy, size),
                                                   ("target", 1010 if short else 2000, size)])
                    self.assertEqual(state.fees, F(size * (7 if profile == "base" else 10), 100))
                    self.assertEqual((changes, state.cash, state.carry), ((0, 0, F(net)), 10000 + F(net), 0))

    def test_stop_gap_and_capped_objective(self):
        for policy, steps, stop, gap in (("ICT-G", 40, "24.80", "44.40"),
                                         ("ICT-G-return", 24, "24.48", "36.24")):
            for outcome, price, loss in (("stop", 1147, stop), ("gap", 1098, gap)):
                rows, state, changes = play(policy, outcome=outcome)
                self.assertEqual(fills(rows)[-1], ("stop", price, steps))
                self.assertEqual(changes, (0, 0, -F(loss)))
                self.assertEqual(state.cash, 10000 - F(loss))
            rows, state, _ = play(policy, overrides=((EXIT, 2110, 10),))
            self.assertEqual(fills(rows)[-1], ("target", 2000, steps))
            self.assertEqual(state.peak, state.cash)

    def test_stationary_short_bid_can_stop_on_widened_ask(self):
        for policy, size, loss in (("ICT-G", 40, "24.80"), ("ICT-G-return", 24, "24.48")):
            rows, _, changes = play(policy, short=True,
                                    overrides=((EXIT - 1000, 1155, 10), (EXIT, 1155, 16)))
            before, after = quote(rows, EXIT - 1000), quote(rows, EXIT)
            self.assertEqual(before.update.state.held, size)
            self.assertEqual(before.update.step.event.bid, after.update.step.event.bid)
            self.assertEqual(after.update.step.event.ask, BASE + 1861)
            self.assertEqual(fills(rows)[-1], ("stop", 1863, size))
            self.assertEqual(changes, (0, 0, -F(loss)))

    def test_clock_closes_only_surviving_positions(self):
        for policy, size, net in (("ICT-G", 40, "119.60"), ("ICT-G-return", 24, "62.16")):
            rows, state, changes = play(policy, outcome="clock")
            self.assertEqual(quote(rows, at(16)).execution.actions, ("clock",))
            self.assertEqual(fills(rows)[-1], ("clock", 1508, size))
            self.assertEqual((changes, state.occupied, state.carry), ((0, 0, F(net)), False, 0))
            rows, _, _ = play(policy, outcome="clock", overrides=((at(16), 1100, 10),))
            self.assertEqual(quote(rows, at(16)).execution.actions, ("stop",))
            self.assertEqual(fills(rows)[-1], ("stop", 1098, size))

    def test_no_price_from_1615_for_missing_settlement(self):
        study, tape = fixture(outcome="clock")
        cell = Candidate(study, "ICT-G-return", "base")
        cutoff = midnight() + at(16, 15)
        for event in tape:
            if type(event) is Quote and midnight() + at(16) <= event.source_ms < cutoff:
                event = replace(event, tradeable=False)
            row = cell.push(event)
            if cell.halted:
                break
        self.assertEqual(row.execution.actions, ("unresolved",))
        self.assertEqual(row.update.step.event.receipt_ms, cutoff)
        self.assertEqual((cell.state.held, cell.state.stop, cell.state.equity), (24, BASE + 1149, None))
        with self.assertRaises(InputError):
            cell.finish()
