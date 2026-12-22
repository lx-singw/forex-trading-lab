"""S20. Order lifetime, funding and settlement on the original EURUSD tape."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23.balances import mark
from forex_demo_lab.program23.events import Clock, InputError, Quote
from forex_demo_lab.program23.pilot import _days
from forex_demo_lab.program23.postings import reserve
from forex_demo_lab.program23.raid import Candidate
from forex_demo_lab.program23.sizing import budget
from forex_demo_lab.program23.turtle import Candidate as Turtle

from . import turtle_tapes
from .raid_tapes import BASE, CLOSE, END, EXIT, FILL, M, M5, at, fixture, midnight


@lru_cache(maxsize=4)
def prefix(short, profile):
    """Only reuse identical history before N ends, with no pending instruction."""
    study, tape = fixture(short=short)
    earlier = tuple(e for e in tape if e.receipt_ms < midnight() + END)
    cell = Candidate(study, "ICT-A", profile)
    rows = tuple(cell.push(e) for e in earlier)
    return study, earlier, cell, rows


def play(profile="base", short=False, *, policy="ICT-A", source=fixture, edit=None, **options):
    study, tape = source(short=short, **options)
    if policy == "ICT-A" and source is fixture:
        original, earlier, snapshot, rows = prefix(short, profile)
        if original == study and tape[:len(earlier)] == earlier:
            cell = deepcopy(snapshot)
        else:
            cell, rows = Candidate(study, policy, profile), ()
    else:
        cls = Turtle if policy == "ICT-G" else Candidate
        cell, rows = cls(study, policy, profile), ()
    later = []
    for event in tape[len(rows):]:
        if edit and type(event) is Quote:
            event = edit(event, event.source_ms - midnight())
        later.append(cell.push(event))
        if cell.halted:
            break
    rows += tuple(later)
    if not cell.halted:
        final = cell.finish()
        net = tuple(d.change for d in _days(study, profile, rows, final))
        if final.occupied or final.carry or net != (0, 0, final.cash - 10000):
            raise AssertionError("unreconciled raid")
    return cell, rows


def quote(rows, stamp):
    return next(r for r in rows if type(r.update.step.event) is Quote
                and r.update.step.event.source_ms == midnight() + stamp)


def fills(rows):
    return [(f.kind, f.price - BASE, f.steps) for r in rows for f in r.execution.fills]


class AccountTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_both_profiles_readiness_reservation_protection_and_capped_target(self):
        for profile, short, qty, risk, net in (
                ("base", False, 14, "23.80", "91.42"), ("adverse", False, 14, "24.64", "91.00"),
                ("base", True, 13, "23.40", "83.59"), ("adverse", True, 13, "24.18", "83.20")):
            engine, rows = play(profile, short, overrides=((EXIT, 2100, 10),))
            claim, = (r.execution for r in rows if r.execution.signals)
            self.assertEqual(claim.update.step.event.receipt_ms, midnight() + END + 1000)
            self.assertEqual(claim.active.ready_ms, midnight() + END + 3000)
            self.assertEqual(claim.active.signal.expires_ms, midnight() + EXIT)
            self.assertEqual(quote(rows, END + 3000).execution.actions, ("wait",))
            reserved = quote(rows, END + 4000).update.state
            self.assertEqual((reserved.reserved, reserved.held, reserved.reserved_risk),
                             (qty, 0, F(risk)))
            early = quote(rows, END + 60000)
            if not short:
                self.assertEqual(early.update.step.event.bid, BASE + 1338)
                self.assertEqual(early.update.step.event.ask, BASE + 1348)
                self.assertEqual(early.update.state.reserved, qty)
            entry = early if short else quote(rows, FILL)
            self.assertEqual(entry.execution.actions, ("entry", "protect"))
            self.assertEqual(entry.update.protected, BASE + (1831 if short else 1179))
            self.assertEqual(entry.update.state.commitment.size, reserved.commitment.size)
            self.assertEqual(fills(rows), [("entry", 1660 if short else 1340, qty),
                                           ("target", 1010 if short else 2000, qty)])
            self.assertEqual(engine.state.cash, 10000 + F(net))

    def test_x08_stationary_sale_bid_and_wider_ask(self):
        updates = ((EXIT - 1, 1185, 10), (EXIT, 1185, 20))
        engine, rows = play(short=True, overrides=updates)
        before, after = quote(rows, EXIT - 1).update, quote(rows, EXIT).update
        self.assertEqual((before.state.stop, before.state.held), (BASE + 1831, 13))
        self.assertEqual([r.step.event.bid - BASE for r in (before, after)], [1815, 1815])
        self.assertEqual([r.step.event.ask - BASE for r in (before, after)], [1825, 1835])
        self.assertEqual(fills(rows), [("entry", 1660, 13), ("stop", 1837, 13)])
        self.assertEqual(engine.state.cash, 10000 - F("23.92"))

    def test_x09_same_gap_after_two_distinct_entries_exceeds_both_budgets(self):
        # Give S17's actual old gap and contact to both. A has to wait
        # through M and N, activate, and receive a later return to its limit.
        changes = ((END, 1400, 10), (END + 4000, 1400, 10), (FILL, 1330, 10))
        runs = [play(policy=p, source=turtle_tapes.fixture, outcome="gap", overrides=changes)
                for p in ("ICT-A", "ICT-G")]
        self.assertEqual([r.update.step.event for r in runs[0][1]],
                         [r.update.step.event for r in runs[1][1]])
        for (engine, rows), entry, qty, loss in (
                (runs[0], 1340, 14, "34.86"), (runs[1], 1202, 40, "44.40")):
            self.assertEqual(quote(rows, turtle_tapes.EXIT).update.step.event.bid, BASE + 1100)
            self.assertEqual(fills(rows), [("entry", entry, qty), ("stop", 1098, qty)])
            self.assertGreater(10000 - engine.state.cash, 25)
            self.assertEqual(engine.state.cash, 10000 - F(loss))

    def test_x11_one_dollar_of_remaining_room_declines_minimum_lot(self):
        _, rows = play()
        activation = quote(rows, END + 4000).execution
        plan = activation.active.terms.plan
        self.assertEqual((plan.entry - BASE, plan.stop - BASE), (1340, 1179))
        # Exercise only admission at this prescribed loss. No invented trade
        # is inserted into A's chart, returns or ledger.
        for equity, steps, reason in ((F(9901), 0, "below-minimum"), (F("9901.70"), 1, "")):
            q = activation.update.step.event
            state = mark(replace(activation.before, gross=equity - 10000), q.receipt_ms, equity)
            self.assertEqual((state.reference, state.paused), (10000, False))
            self.assertEqual(budget(equity, state.reference), equity - 9900)
            admitted, veto = reserve(state, "base", q, plan, False, None)
            self.assertEqual((admitted.reserved, veto), (steps, reason))
            self.assertEqual(admitted.reserved_risk, F("1.70") * steps)

    def test_preactivation_touches_and_rejected_spread_never_retry(self):
        for lag, bid, spread, reason in ((0, 1340, 10, "missed-entry"),
                                         (500, 2000, 10, "target-spent"),
                                         (2000, 2000, 10, "target-spent"),
                                         (3000, 1340, 10, "missed-entry"),
                                         (4000, 1330, 10, "missed-entry"),
                                         (4000, 1400, 16, "spread")):
            t = END + lag
            engine, rows = play(overrides=((t, bid, spread), (t + 1, 1400, 10)))
            self.assertEqual([v for r in rows for v in r.execution.vetoes], [reason])
            self.assertEqual((engine.state.cash, fills(rows)), (10000, []))

    def test_working_order_target_touch_cancels_but_adverse_gap_fills_and_stops(self):
        for bid, expected in ((2000, ()), (1100, ("entry", "protect", "stop"))):
            engine, rows = play(overrides=((FILL - 1, bid, 25),))
            r = quote(rows, FILL - 1)
            self.assertEqual(r.execution.before.reserved, 14)
            if expected:
                self.assertEqual(r.execution.actions, expected)
                self.assertEqual((r.update.entered, r.update.protected), (14, BASE + 1179))
                self.assertEqual(engine.state.cash, 10000 - F("34.86"))
            else:
                self.assertEqual(r.execution.vetoes, ("target-spent",))
                self.assertEqual((engine.state.cash, fills(rows)), (10000, []))

    def test_delayed_proof_preserves_the_four_bucket_deadline(self):
        for earlier in (0, 1):
            changes = ((END + 60000, 1400, 10), (FILL, 1400, 10), (END + M5 + 4000, 1400, 10),
                       (EXIT - earlier, 1330, 10), (EXIT + 1, 2000, 10))
            engine, rows = play(delay=M5 + 1000, overrides=changes)
            activation = quote(rows, END + M5 + 4000)
            self.assertEqual(activation.execution.active.signal.expires_ms, midnight() + EXIT)
            if earlier:
                self.assertEqual(quote(rows, EXIT - 1).update.entered, 14)
                self.assertEqual(engine.state.cash, F("10091.42"))
            else:
                self.assertEqual(quote(rows, EXIT).execution.vetoes, ("deadline",))
                self.assertEqual((engine.state.cash, fills(rows)), (10000, []))

    def test_eleven_new_york_shortens_the_limit_lifetime(self):
        cutoff = at(11)
        for earlier in (0, 1):
            changes = ((at(10, 46), 1400, 10), (at(10, 47), 1400, 10),
                       (cutoff - earlier, 1330, 10))
            engine, rows = play(raid=at(10, 25), shift=at(10, 35), overrides=changes)
            activation = quote(rows, at(10, 45, 4000))
            self.assertEqual(activation.execution.active.signal.expires_ms, midnight() + cutoff)
            self.assertEqual(quote(rows, cutoff - earlier).update.entered, earlier * 14)
            self.assertEqual(engine.state.cash, 10000 + earlier * F("91.42"))

    def test_exact_two_r_after_all_price_translations(self):
        for target in (1662, 1661):
            engine, rows = play(target=target)
            activation = quote(rows, END + 4000)
            if target == 1662:
                self.assertEqual(fills(rows), [("entry", 1340, 14), ("target", 1662, 14)])
                self.assertEqual(engine.state.cash, F("10044.10"))
            else:
                self.assertEqual(activation.execution.vetoes, ("room",))
                self.assertEqual((engine.state.cash, fills(rows)), (10000, []))

    def test_weak_shift_is_funded_only_by_the_body_screen_control(self):
        changes = ((M + 180000, 1500, 10),)
        for policy in ("ICT-A", "ICT-A0"):
            engine, rows = play(policy=policy, overrides=changes)
            if policy == "ICT-A":
                self.assertFalse(any(r.execution.signals for r in rows))
                self.assertEqual((engine.state.cash, fills(rows)), (10000, []))
            else:
                self.assertEqual(fills(rows), [("entry", 1340, 14), ("target", 2000, 14)])
                self.assertEqual(engine.state.cash, F("10091.42"))

    def test_clock_observes_prior_protection_and_unresolved_liabilities(self):
        for bid, kind, exit_price, result in ((1350, "clock", 1348, "0.14"),
                                              (1179, "stop", 1177, "-23.80"),
                                              (2100, "target", 2000, "91.42")):
            engine, rows = play(outcome="clock", overrides=((CLOSE, bid, 10),))
            self.assertEqual(fills(rows)[-1], (kind, exit_price, 14))
            self.assertEqual(engine.state.cash, 10000 + F(result))

        def missing(event, stamp):
            return replace(event, tradeable=False) if CLOSE <= stamp < at(16, 15) else event

        engine, rows = play(outcome="clock", edit=missing, overrides=((at(16, 15), 2100, 10),))
        self.assertTrue(engine.halted)
        self.assertEqual(rows[-1].execution.actions, ("unresolved",))
        self.assertIs(type(rows[-1].update.step.event), Clock)
        self.assertEqual((engine.state.held, engine.state.stop, engine.state.equity),
                         (14, BASE + 1179, None))
        with self.assertRaises(InputError):
            engine.finish()
