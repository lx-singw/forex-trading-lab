"""TM-D. One raw Mayne visit, executable prices, expiry and exact account days."""

from copy import deepcopy
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.five_minute import Candidate
from forex_demo_lab.program23.mayne_shift import Shift
from forex_demo_lab.program23.pilot import _days

from .mayne_tapes import BASE, END, M5, N, V, fixture


@lru_cache(maxsize=1)
def prefix():
    panel, tape = fixture(proof=1000)
    n = next(i for i, e in enumerate(tape) if e.receipt_ms >= V)
    engine = Candidate(panel, "TM-D", "base")
    return panel, tape[:n], engine, tuple(engine.push(e) for e in tape[:n])


def play(*, short=False, profile="base", outcome="target", overrides=()):
    panel, tape = fixture(short=short, proof=1000, outcome=outcome, overrides=overrides)
    rows = ()
    if not short and profile == "base":
        original, inputs, shared, rows = prefix()
        if original != panel or tape[:len(inputs)] != inputs:
            raise AssertionError("prefix differs")
        engine = deepcopy(shared)
    else:
        engine = Candidate(panel, "TM-D", profile)
    rows += tuple(engine.push(e) for e in tape[len(rows):])
    final = engine.finish()
    days = _days(panel, profile, rows, final)
    return rows, final, tuple(d.change for d in days)


def at(rows, stamp, kind=Quote):
    return next(r for r in rows if isinstance(r.update.step.event, kind)
                and r.update.step.event.receipt_ms == stamp)


def fills(rows):
    return [(f.kind, f.price - BASE, f.steps) for r in rows for f in r.execution.fills]


class MayneTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_both_sides_and_cost_profiles_on_walkthrough_clock(self):
        for short, profile, risk, fee, net in (
                (False, "base", "23.80", "1.19", "97.41"),
                (False, "adverse", "24.82", "1.70", "96.90"),
                (True, "base", "24.00", "1.12", "90.08"),
                (True, "adverse", "24.96", "1.60", "89.60")):
            with self.subTest(short=short, profile=profile):
                rows, final, changes = play(short=short, profile=profile)
                x, stop, objective, steps = (1580, 1721, 1010, 16) if short else (1420, 1289, 2000, 17)
                self.assertFalse(at(rows, N + 1000, Watermark).update.state.occupied)
                self.assertFalse(at(rows, END + 1000).update.state.occupied)
                proof = at(rows, END + 1000, Watermark)
                self.assertEqual(proof.execution.actions, ("publish-M15", "publish-M5", "claim"))
                signal, = (s for r in rows for s in r.execution.signals)
                self.assertEqual((signal.limit, signal.watch_ms, signal.expires_ms),
                                 (BASE + x, END, END + 6 * M5))
                self.assertEqual(at(rows, END + 3000).update.state.waiting, signal.origin)
                reserved = at(rows, END + 4000)
                self.assertEqual(reserved.execution.actions, ("reserve",))
                self.assertEqual((reserved.update.state.reserved, reserved.update.state.reserved_risk),
                                 (steps, F(risk)))
                terms = reserved.execution.active.terms
                self.assertEqual((terms.plan.entry, terms.plan.stop, terms.target),
                                 (BASE + x, BASE + stop, BASE + objective))
                touch = at(rows, END + 120000)
                self.assertEqual(touch.update.state.held, steps if short else 0)
                entry = touch if short else at(rows, END + 124000)
                self.assertEqual(entry.execution.actions, ("entry", "protect"))
                self.assertEqual(entry.update.protected, BASE + stop)
                self.assertEqual(fills(rows), [("entry", x, steps), ("target", objective, steps)])
                self.assertEqual((final.gross, final.fees, final.carry),
                                 (F("91.20" if short else "98.60"), F(fee), 0))
                self.assertEqual(changes, (0, F(net), 0))
                self.assertEqual(final.cash, 10000 + F(net))

    def test_old_touch_during_finality_is_a_miss(self):
        rows, final, changes = play(overrides=((END + 1000, 1420, 10),))
        proof = at(rows, END + 1000, Watermark)
        self.assertEqual(proof.execution.vetoes, ("missed-entry",))
        self.assertIsNone(proof.execution.active)
        self.assertEqual((fills(rows), final.cash, changes), ([], 10000, (0, 0, 0)))

    def test_no_fill_on_sixth_bucket_end(self):
        deadline = END + 6 * M5
        rows, final, changes = play(outcome="miss", overrides=((deadline, 1410, 10),))
        due = at(rows, deadline)
        self.assertEqual(due.execution.before.reserved, 17)
        self.assertEqual((due.execution.actions, due.execution.vetoes), (("expire",), ("deadline",)))
        self.assertEqual((fills(rows), final.cash, changes), ([], 10000, (0, 0, 0)))

    def test_intrabar_block_or_target_loss_before_gap_proof(self):
        for bid, reason in ((1149, "lost-block"), (2000, "target-spent")):
            rows, final, changes = play(overrides=((N + 40000, bid, 10),))
            lost, = (s for s in at(rows, N + 40000).events if isinstance(s, Shift))
            self.assertEqual(lost.reason, reason)
            self.assertFalse(any(r.execution.signals for r in rows))
            self.assertEqual((fills(rows), final.cash, changes), ([], 10000, (0, 0, 0)))

    def test_committed_jump_fills_and_stops_beyond_estimate(self):
        rows, final, changes = play(overrides=((END + 124000, 1100, 10),))
        crash = at(rows, END + 124000)
        self.assertEqual(crash.execution.before.reserved_risk, F("23.80"))
        self.assertEqual(crash.execution.actions, ("entry", "protect", "stop"))
        self.assertEqual(fills(rows), [("entry", 1420, 17), ("stop", 1098, 17)])
        self.assertEqual((final.gross, final.fees, final.cash),
                         (F("-54.74"), F("1.19"), F("9944.07")))
        self.assertEqual(changes, (0, F("-55.93"), 0))
