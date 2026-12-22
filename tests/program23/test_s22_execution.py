"""S22. Independently charged M15 breaker orders on actual delivery sequences."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.breaker import Candidate
from forex_demo_lab.program23.civil import UTC, local_at
from forex_demo_lab.program23.events import Clock, InputError
from forex_demo_lab.program23.five_minute import Candidate as MayneD
from forex_demo_lab.program23.pilot import _days

from .breaker_tapes import ACTIVATE, BASE, DAY, END, EXIT, FILL, M5, M15, ROLLOVER, V, fixture


@lru_cache(maxsize=6)
def prefix(policy, profile, short, proof):
    panel, tape = fixture(short=short, proof=proof)
    initial = tuple(e for e in tape if e.receipt_ms < V)
    engine = Candidate(panel, policy, profile)
    return panel, initial, engine, tuple(engine.push(e) for e in initial)


def execute(policy="TM-B", profile="base", *, short=False, proof=100, outcome="target",
            overrides=(), missing=False):
    panel, tape = fixture(short=short, proof=proof, outcome=outcome, overrides=overrides)
    rows = ()
    if policy == "TM-D" or outcome == "wednesday":
        engine = (MayneD if policy == "TM-D" else Candidate)(panel, policy, profile)
    else:
        before, initial, engine, rows = prefix(policy, profile, short, proof)
        if before != panel or initial != tape[:len(rows)]:
            raise AssertionError("different pre-contact history")
        engine = deepcopy(engine)
    tail = []
    for e in tape[len(rows):]:
        if missing and isinstance(e, Quote) and e.source_ms >= panel.partition.liquidate_ms:
            e = replace(e, tradeable=False)
        tail.append(engine.push(e))
        if engine.halted:
            break
    rows += tuple(tail)
    days = ()
    if not missing:
        days = _days(panel, profile, rows, engine.finish())
    return engine, rows, tuple(day.change for day in days)


def at(rows, stamp, kind=Quote):
    event, = (r for r in rows if isinstance(r.update.step.event, kind)
              and r.update.step.event.receipt_ms == stamp)
    return event


def fills(rows):
    return [(f.kind, f.price - BASE, f.steps) for r in rows for f in r.execution.fills]


class ExecutionTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_x04_published_limit_waits_for_ask_on_both_breaker_accounts(self):
        for policy in ("TM-B", "TM-B50"):
            engine, rows, changes = execute(policy, proof=1000)
            claim = at(rows, END + 1000, Watermark)
            signal, = claim.execution.signals
            self.assertEqual((signal.limit, signal.watch_ms, signal.expires_ms),
                             (BASE + 1460, END, END + 4 * M15))
            self.assertFalse(at(rows, END + 1000).update.state.occupied)
            self.assertEqual(at(rows, END + 3000).execution.actions, ("wait",))
            reservation = at(rows, END + 4000)
            self.assertEqual(reservation.execution.actions, ("reserve",))
            self.assertEqual(reservation.update.state.reserved_risk, F("23.40"))
            touch, entry = (at(rows, t) for t in (END + 60000, FILL))
            for r, bid in ((touch, 1460), (entry, 1450)):
                q = r.update.step.event
                self.assertEqual((q.bid, q.ask), (BASE + bid, BASE + bid + 10))
            self.assertEqual((touch.update.state.reserved, touch.update.state.held), (13, 0))
            self.assertFalse(touch.execution.fills)
            self.assertEqual(entry.execution.actions, ("entry", "protect"))
            self.assertEqual(entry.update.protected, BASE + 1289)
            self.assertEqual((entry.update.state.margin, entry.update.fees),
                             (F("1448.98"), F("0.455")))
            self.assertEqual(fills(rows), [("entry", 1460, 13), ("target", 2000, 13)])
            self.assertEqual(changes, (0, F("69.29"), 0))
            self.assertEqual(engine.state.cash, F("10069.29"))

    def test_x11_common_gap_stops_two_separately_funded_buys_on_entry(self):
        witnesses = []
        for policy, limit, qty, risk, loss in (("TM-B", 1460, 13, "23.40", "34.97"),
                                               ("TM-D", 1420, 17, "23.80", "38.93")):
            engine, rows, changes = execute(policy, outcome="gap")
            gap = at(rows, FILL)
            q = gap.update.step.event
            origin, = (p for r in rows for p in r.events if getattr(p, "stage", "") == "visit")
            witnesses.append((origin, q))
            self.assertEqual((q.bid - BASE, q.ask - BASE), (1200, 1210))
            self.assertEqual(gap.execution.before.reserved_risk, F(risk))
            self.assertEqual(gap.execution.actions, ("entry", "protect", "stop"))
            self.assertEqual(gap.update.protected, BASE + 1289)
            self.assertEqual(fills(rows), [("entry", limit, qty), ("stop", 1198, qty)])
            self.assertGreater(F(loss), F(risk))
            self.assertEqual(changes, (0, -F(loss), 0))
            self.assertEqual(engine.state.cash, 10000 - F(loss))
            self.assertFalse(engine.state.occupied)
        self.assertEqual(witnesses[0], witnesses[1])

    def test_x13_wednesday_triple_debit_precedes_regular_stop(self):
        engine, rows, changes = execute(outcome="wednesday")
        self.assertEqual(local_at(FILL - DAY, UTC).weekday(), 2)
        self.assertEqual(at(rows, FILL - DAY).update.entered, 13)
        debit, = (r for r in rows if r.update.carry)
        self.assertEqual(debit.update.step.event.receipt_ms, ROLLOVER)
        boundary, = debit.update.boundaries
        self.assertEqual((boundary.held, boundary.reference, boundary.carry, boundary.equity),
                         (13, F("10004.03"), F("1.17"), F("10002.86")))
        self.assertEqual(at(rows, ROLLOVER + M5).update.exited, (13,))
        self.assertEqual(fills(rows), [("entry", 1460, 13), ("stop", 1287, 13)])
        self.assertEqual((engine.state.gross, engine.state.fees, engine.state.carry),
                         (F("-22.49"), F("0.91"), F("1.17")))
        self.assertEqual(changes, (0, F("4.03"), F("-28.60"), 0))
        self.assertEqual(engine.state.cash, F("9975.43"))

    def test_canonical_target_amounts_both_directions_and_costs(self):
        for short, profile, qty, risk, fee, net in (
                (False, "base", 13, "23.40", "0.91", "69.29"),
                (False, "adverse", 13, "24.18", "1.30", "68.90"),
                (True, "base", 13, "24.70", "0.91", "67.99"),
                (True, "adverse", 12, "23.52", "1.20", "62.40")):
            engine, rows, changes = execute(short=short, profile=profile)
            limit, stop, target = (1540, 1721, 1010) if short else (1460, 1289, 2000)
            self.assertEqual(at(rows, ACTIVATE).update.state.reserved_risk, F(risk))
            trade = at(rows, END + 60000 if short else FILL)
            self.assertEqual((trade.update.entered, trade.update.protected), (qty, BASE + stop))
            self.assertEqual(fills(rows), [("entry", limit, qty), ("target", target, qty)])
            self.assertEqual(changes, (0, F(net), 0))
            self.assertEqual((engine.state.cash, engine.state.fees), (10000 + F(net), F(fee)))

    def test_sale_spread_alone_can_trigger_the_frozen_ask_stop(self):
        changes = ((EXIT - 1, 1300, 10), (EXIT, 1300, 21))
        for profile, qty, cover, loss in (("base", 13, 1723, "24.70"),
                                          ("adverse", 12, 1726, "23.52")):
            engine, rows, _ = execute(short=True, profile=profile, overrides=changes)
            before, after = at(rows, EXIT - 1), at(rows, EXIT)
            q, r = before.update.step.event, after.update.step.event
            self.assertEqual((q.bid - BASE, r.bid), (1700, q.bid))
            self.assertEqual((q.ask - BASE, r.ask - BASE), (1710, 1721))
            self.assertEqual(before.update.state.stop, BASE + 1721)
            self.assertEqual(fills(rows), [("entry", 1540, qty), ("stop", cover, qty)])
            self.assertEqual(engine.state.cash, 10000 - F(loss))

    def test_missed_or_rejected_attempt_has_no_retry(self):
        for stamp, bid, spread, reason in (
                (END + 1, 1460, 10, "missed-entry"),
                (ACTIVATE, 1460, 10, "missed-entry"),
                (ACTIVATE, 1504, 16, "spread"),
                (ACTIVATE + 1, 2000, 10, "target-spent")):
            engine, rows, changes = execute(overrides=((stamp, bid, spread),))
            self.assertEqual(sum(len(r.execution.signals) for r in rows), 1)
            self.assertEqual([v for r in rows for v in r.execution.vetoes], [reason])
            self.assertEqual((fills(rows), engine.state.cash, changes), ([], 10000, (0, 0, 0)))

    def test_broad_order_requires_two_r_at_k_even_for_a_valid_deep_sweep(self):
        for low in (1190, 1191):
            engine, rows, _ = execute("TM-B50", overrides=((V + 2 * M5 + 10000, low, 10),))
            signal, = (s for r in rows for s in r.execution.signals)
            self.assertEqual((signal.anchor, signal.limit), (BASE + low, BASE + 1460))
            attempt = at(rows, ACTIVATE).execution
            if low == 1190:
                self.assertEqual(attempt.vetoes, ("room",))
                self.assertEqual((fills(rows), engine.state.cash), ([], 10000))
            else:
                terms = attempt.active.terms
                self.assertEqual(terms.target - terms.plan.entry,
                                 2 * (terms.plan.entry - terms.plan.stop))
                self.assertEqual(fills(rows), [("entry", 1460, 8), ("target", 2000, 8)])

    def test_fourth_following_quarter_expires_before_a_tied_return(self):
        deadline = END + 4 * M15
        for delay in (-1, 0):
            edits = ((deadline + delay, 1450, 10), (deadline + 1, 2000, 10))
            engine, rows, _ = execute(outcome="miss", overrides=edits)
            returned = at(rows, deadline + delay)
            self.assertEqual(returned.execution.before.reserved, 13)
            if delay == 0:
                self.assertEqual(returned.execution.vetoes, ("deadline",))
                self.assertEqual((fills(rows), engine.state.cash), ([], 10000))
            else:
                self.assertEqual(returned.update.entered, 13)
                self.assertEqual(engine.state.cash, F("10069.29"))

    def test_unresolved_exit_keeps_quantity_and_protection(self):
        edits = ((FILL, 1450, 10),)
        engine, rows, _ = execute(outcome="miss", overrides=edits)
        self.assertEqual(fills(rows), [("entry", 1460, 13), ("clock", 1498, 13)])
        self.assertEqual((engine.state.carry, engine.state.cash), (F("0.39"), F("10003.64")))
        pending, unpaid, _ = execute(outcome="miss", overrides=edits, missing=True)
        self.assertTrue(pending.halted)
        self.assertIsInstance(unpaid[-1].update.step.event, Clock)
        self.assertEqual(unpaid[-1].execution.actions, ("unresolved",))
        self.assertEqual((pending.state.held, pending.state.stop, pending.state.equity),
                         (13, BASE + 1289, None))
        with self.assertRaises(InputError):
            pending.finish()
