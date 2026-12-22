"""S24. An H4 closing failure authorizes a future passive retest only."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.failure import Candidate
from forex_demo_lab.program23.failure_review import Geometry, _outcomes
from forex_demo_lab.program23.pilot import _days

from .failure_tapes import (ACTIVATE, BASE, END, EXIT, EXPIRY, FILL, H4, INSIDE,
                            TOUCH, fixture)


@lru_cache(maxsize=5)
def prefix(short, wide, profile):
    panel, tape = fixture(short=short, wide=wide)
    history = tuple(e for e in tape if e.receipt_ms < END)
    cell = Candidate(panel, profile)
    rows = tuple(cell.push(e) for e in history)
    return panel, history, cell, rows


def execute(*, short=True, wide=True, profile="base", missing=False, **kwargs):
    panel, tape = fixture(short=short, wide=wide, **kwargs)
    original, initial, previous, rows = prefix(short, wide, profile)
    if panel != original or tape[:len(initial)] != initial:
        raise AssertionError("changed failure prefix")
    cell, rest = deepcopy(previous), []
    for e in tape[len(initial):]:
        if missing and type(e) is Quote and e.source_ms >= panel.partition.liquidate_ms:
            e = replace(e, tradeable=False)
        rest.append(cell.push(e))
        if cell.halted:
            break
    rows += tuple(rest)
    if missing:
        return cell, rows
    final = cell.finish()
    days = _days(panel, profile, rows, final)
    outcome, = _outcomes(rows, final)
    if sum(d.change for d in days) != outcome.net or final.cash != 10000 + outcome.net:
        raise AssertionError("unreconciled retest")
    return outcome, rows


def at(rows, stamp, kind=Quote):
    row, = (r for r in rows if isinstance(r.update.step.event, kind)
            and r.update.step.event.receipt_ms == stamp)
    return row


class RetestTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_c06_nearest_frozen_low_has_too_little_room(self):
        o, rows = execute(wide=False)
        self.assertEqual(o.chart.t2, o.chart.origin.r)
        self.assertEqual((o.chart.target, o.chart.origin.target), (BASE + 1000, BASE + 2000))
        self.assertEqual((o.chart.strength.median, o.chart.strength.body), (170, 450))
        self.assertEqual(o.geometry, Geometry(BASE + 1150, BASE + 1391, BASE + 1010))
        self.assertEqual((o.geometry.reward, o.geometry.distance, o.geometry.surplus), (140, 241, -342))
        self.assertEqual((o.decision.receipt_ms, o.reason), (ACTIVATE, "room"))
        self.assertFalse(o.activation or o.fills or o.net or o.fees)
        self.assertFalse(any(r.update.state.reserved or r.update.entered for r in rows))

    def test_c07_wider_origin_activates_a_sale_after_proof_and_processing(self):
        o, rows = execute()
        self.assertEqual(o.chart.t2, o.chart.origin.r)
        self.assertEqual((o.chart.target, o.chart.origin.target), (BASE + 500, BASE + 2500))
        self.assertEqual((o.chart.strength.median, o.chart.strength.body), (170, 540))
        self.assertEqual(o.geometry, Geometry(BASE + 1150, BASE + 1391, BASE + 510))
        self.assertEqual((o.geometry.reward, o.geometry.distance), (640, 241))
        self.assertEqual((o.signal.frame, o.signal.watch_ms, o.signal.expires_ms), ("H4", END, EXPIRY))
        proof = at(rows, END + 100, Watermark)
        self.assertEqual(proof.execution.signals, (o.signal,))
        self.assertEqual(o.ready_ms, ACTIVATE - 1)
        self.assertEqual(at(rows, o.ready_ms).execution.actions, ("wait",))
        activation = at(rows, ACTIVATE)
        self.assertEqual(activation.execution.actions, ("reserve",))
        self.assertEqual((o.activation.source_ms, activation.update.state.reserved_risk), (ACTIVATE, 25))
        self.assertEqual(o.size.margin, F("1111.50"))
        self.assertEqual((o.entry.source_ms, o.entry.bid), (TOUCH, BASE + 1150))
        self.assertEqual(at(rows, TOUCH).execution.actions, ("entry", "protect"))
        self.assertEqual(at(rows, TOUCH).update.protected, BASE + 1391)
        self.assertEqual((o.exit.source_ms, o.gross, o.fees, o.net), (EXIT, 64, F(".70"), F("63.30")))

    def test_c08_in_bar_return_cannot_fill_and_sixth_end_expires_first(self):
        for delta in (-1, 0):
            o, rows = execute(outcome="expiry", overrides=((EXPIRY + delta, 1150, 10),
                                                          (EXPIRY + 1, 500, 10)))
            early = at(rows, INSIDE)
            self.assertEqual(early.update.step.event.bid, o.signal.limit)
            self.assertFalse(early.update.state.occupied or early.execution.fills)
            returned = at(rows, EXPIRY + delta)
            self.assertEqual(returned.execution.before.reserved, 10)
            if delta < 0:
                self.assertEqual((o.entry.source_ms, o.reason), (EXPIRY - 1, "target"))
            else:
                self.assertEqual((o.reason, o.net, o.fills), ("deadline", 0, ()))
                self.assertFalse(returned.update.state.occupied)

    def test_purchase_waits_for_ask_and_stays_working_through_a_bid_touch(self):
        o, rows = execute(short=False)
        self.assertEqual(o.geometry, Geometry(BASE + 1850, BASE + 1619, BASE + 2500))
        self.assertEqual((o.geometry.reward, o.geometry.distance), (650, 231))
        early = at(rows, TOUCH)
        q = early.update.step.event
        self.assertEqual((q.bid - BASE, q.ask - BASE), (1850, 1860))
        self.assertEqual((early.update.state.reserved, early.update.state.held), (10, 0))
        self.assertEqual((o.entry.source_ms, o.entry.ask - BASE), (FILL, 1850))
        self.assertEqual((at(rows, FILL).update.protected, o.size.risk), (BASE + 1619, 24))
        self.assertEqual((o.gross, o.fees, o.net), (65, F(".70"), F("64.30")))

    def test_x10_ask_stops_the_sale_at_the_frozen_price(self):
        o, rows = execute(outcome="stop")
        before = at(rows, EXIT - 1)
        prior = before.update.step.event
        self.assertEqual((prior.bid - BASE, prior.ask - BASE), (1378, 1388))
        self.assertEqual((before.update.state.held, before.update.state.stop), (10, BASE + 1391))
        stop = at(rows, EXIT)
        self.assertEqual((o.exit.bid - BASE, o.exit.ask - BASE), (1378, 1391))
        self.assertEqual((o.fills[-1].kind, o.fills[-1].price - BASE), ("stop", 1393))
        self.assertEqual((o.net, o.size.risk), (-25, 25))
        self.assertFalse(stop.execution.vetoes or stop.update.state.occupied)
        # Identical ask, above the opening spread ceiling. No exit veto.
        wide, _ = execute(outcome="stop", overrides=((EXIT, 1371, 20),))
        self.assertEqual((wide.terms, wide.fills, wide.net), (o.terms, o.fills, o.net))

    def test_both_gap_directions_fill_and_stop_even_with_excess_spread(self):
        for short, price, stop, cover, net in ((True, 1150, 1391, 1572, "-42.90"),
                                                (False, 1850, 1619, 1448, "-40.90")):
            o, rows = execute(short=short, outcome="gap")
            row = at(rows, TOUCH)
            self.assertEqual(o.entry, o.exit)
            self.assertEqual(row.execution.actions, ("entry", "protect", "stop"))
            self.assertEqual(row.update.protected, BASE + stop)
            self.assertEqual([(f.price - BASE, f.steps) for f in o.fills], [(price, 10), (cover, 10)])
            self.assertEqual(o.net, F(net))
            self.assertGreater(-o.net, o.size.risk)
            self.assertFalse(row.update.state.occupied)

    def test_adverse_costs_resize_at_activation_without_moving_the_limit(self):
        for short, price, steps, risk, net in ((True, 1150, 9, "23.04", "56.70"),
                                               (False, 1850, 10, "24.60", "64")):
            o, _ = execute(short=short, profile="adverse")
            self.assertEqual((o.fills[0].price - BASE, o.size.steps), (price, steps))
            self.assertEqual((o.size.risk, o.fees, o.net), (F(risk), F(steps, 10), F(net)))

    def test_visits_during_finality_processing_and_activation_consume_the_offer(self):
        for t in (END, END + 1, ACTIVATE - 1, ACTIVATE):
            o, rows = execute(overrides=((t, 1150, 10),))
            self.assertEqual(o.reason, "missed-entry")
            self.assertFalse(o.activation or o.fills or o.net)
            self.assertEqual(sum(len(r.execution.signals) for r in rows), 1)
        delayed, _ = execute(proof=TOUCH - END)
        self.assertEqual(delayed.reason, "missed-entry")
        self.assertFalse(delayed.activation or delayed.entry)

    def test_objective_and_spread_rejections_cannot_be_repaired(self):
        for stamp in (END + 1, ACTIVATE - 1, ACTIVATE + 1):
            o, _ = execute(short=False, overrides=((stamp, 500, 10),))
            self.assertEqual(o.reason, "target-spent")
            self.assertEqual(bool(o.activation), stamp > ACTIVATE)
            self.assertFalse(o.fills or o.net)
        o, _ = execute(overrides=((ACTIVATE, 1040, 16), (ACTIVATE + 1, 1040, 10)))
        self.assertEqual(o.reason, "spread")
        self.assertFalse(o.activation or o.fills or o.net)

    def test_overnight_debit_and_unavailable_liquidation(self):
        o, _ = execute(outcome="clock")
        self.assertEqual((o.reason, o.fills[-1].price - BASE), ("clock", 1052))
        self.assertEqual((o.carry, o.net), (F(".15"), F("8.95")))
        cell, rows = execute(outcome="clock", missing=True)
        self.assertTrue(cell.halted)
        self.assertEqual(rows[-1].execution.actions, ("unresolved",))
        self.assertEqual((cell.state.held, cell.state.stop, cell.state.equity), (10, BASE + 1391, None))
        with self.assertRaisesRegex(InputError, "inactive-failure"):
            cell.finish()
