"""S19. Executable Judas Swing entries, spent intervals and New York settlement."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23.events import Clock, InputError, Quote
from forex_demo_lab.program23.judas import Candidate
from forex_demo_lab.program23.pilot import _days

from .judas_tapes import BASE, CLOSE, CUTOFF, END, EXIT, M15, fixture, midnight


@lru_cache(maxsize=4)
def prefix(profile, short):
    """Reuse the exact admitted history up to, but excluding, S's end."""
    study, tape = fixture(short=short)
    earlier = tuple(e for e in tape if e.receipt_ms < midnight() + END)
    cell = Candidate(study, profile)
    rows = tuple(cell.push(e) for e in earlier)
    return study, earlier, cell, rows


def play(profile="base", short=False, *, edit=None, **options):
    study, tape = fixture(short=short, **options)
    if "reference" in options:
        cell, rows = Candidate(study, profile), ()
    else:
        original, earlier, snapshot, rows = prefix(profile, short)
        if study != original or earlier != tape[:len(rows)]:
            raise AssertionError("different Judas prefix")
        cell = deepcopy(snapshot)
    suffix = []
    for event in tape[len(rows):]:
        if edit and type(event) is Quote:
            event = edit(event, event.source_ms - midnight())
        suffix.append(cell.push(event))
        if cell.halted:
            break
    rows += tuple(suffix)
    if not cell.halted:
        state = cell.finish()
        changes = tuple(d.change for d in _days(study, profile, rows, state))
        if state.carry or state.occupied or changes != (0, 0, state.cash - 10000):
            raise AssertionError("unreconciled Judas settlement")
    return cell, rows


def quote(rows, offset):
    return next(r for r in rows if type(r.update.step.event) is Quote
                and r.update.step.event.source_ms == midnight() + offset)


def fills(rows):
    return [(f.kind, f.price - BASE, f.steps) for r in rows for f in r.execution.fills]


class AccountTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_delayed_market_protection_and_mirrored_costs(self):
        for profile, buy, sell, size, risk, cost, net in (
                ("base", 1402, 1608, 16, "24.32", "1.12", "94.56"),
                ("adverse", 1405, 1605, 15, "24.15", "1.50", "87.75")):
            for short in (False, True):
                engine, rows = play(profile, short)
                signal, = (r for r in rows if r.execution.signals)
                self.assertEqual(signal.update.step.event.receipt_ms, midnight() + END + 1000)
                self.assertEqual(signal.execution.active.ready_ms, midnight() + END + 3000)
                self.assertEqual(quote(rows, END + 3000).execution.actions, ("wait",))
                entry = quote(rows, END + 4000)
                q = entry.update.step.event
                self.assertEqual((q.bid - BASE, q.ask - BASE), (1610, 1620) if short else (1390, 1400))
                self.assertEqual(entry.execution.actions, ("entry", "protect"))
                self.assertEqual(entry.update.protected, BASE + (1751 if short else 1259))
                self.assertEqual(entry.update.state.commitment.size.risk, F(risk))
                self.assertEqual(fills(rows), [("entry", sell if short else buy, size),
                                               ("target", 1010 if short else 2000, size)])
                self.assertEqual((engine.state.fees, engine.state.cash), (F(cost), 10000 + F(net)))

    def test_d07_escape_after_s_cancels_before_proof_during_delay_and_at_decision(self):
        # At S end, O and the far Asian edge both become excluded. A return
        # one millisecond after either escape cannot revive the same setup.
        for short in (False, True):
            for delay, bid in ((0, 1380), (500, 1450), (1500, 1379), (3000, 1451),
                               (4000, 1380), (4000, 1450)):
                stamp = END + delay
                changes = ((stamp, bid, 10), (stamp + 1, 1390, 10))
                engine, rows = play(short=short, overrides=changes)
                signals = sum(len(r.execution.signals) for r in rows)
                if delay < 1000:
                    self.assertEqual(signals, 0)
                    self.assertIn("escaped-interval", [p.reason for r in rows for p in r.events])
                else:
                    self.assertEqual(signals, 1)
                    self.assertEqual(quote(rows, stamp).veto, "escaped-interval")
                self.assertFalse(engine.halted or engine.state.occupied or fills(rows))
                self.assertEqual((engine.state.cash, engine.state.fees), (10000, 0))

    def test_spread_and_daily_target_veto_do_not_retry(self):
        for bid, spread, reason in ((1390, 16, "spread"), (2000, 10, "target-spent")):
            changes = ((END + 4000, bid, spread), (END + 4001, 1390, 10))
            engine, rows = play(overrides=changes)
            rejected = quote(rows, END + 4000)
            self.assertEqual(rejected.veto or rejected.execution.vetoes[0], reason)
            self.assertEqual(sum(len(r.execution.signals) for r in rows), 1)
            self.assertEqual((engine.state.cash, fills(rows)), (10000, []))

    def test_two_r_requires_286_points_after_base_slippage(self):
        for target in (1688, 1687):
            engine, rows = play(reference=(target, 800, 1550))
            decision = quote(rows, END + 4000)
            if target == 1688:
                self.assertEqual(fills(rows), [("entry", 1402, 16), ("target", 1688, 16)])
                self.assertEqual(engine.state.cash, F("10044.64"))
            else:
                self.assertEqual(decision.execution.vetoes, ("room",))
                self.assertEqual((engine.state.cash, fills(rows)), (10000, []))

    def test_next_m15_deadline_does_not_follow_late_proof(self):
        cutoff = END + M15
        for lead in (2001, 2002):
            changes = ((cutoff - 1, 1390, 10), (cutoff, 1390, 10))
            engine, rows = play(proofs=((END, M15 - lead),), overrides=changes)
            trigger, = (r for r in rows if r.execution.signals)
            self.assertEqual(trigger.execution.active.signal.expires_ms, midnight() + cutoff)
            last = quote(rows, cutoff - 1)
            if lead == 2001:
                self.assertEqual(last.execution.actions, ("wait",))
                self.assertEqual(quote(rows, cutoff).execution.vetoes, ("deadline",))
                self.assertEqual((engine.state.cash, fills(rows)), (10000, []))
            else:
                self.assertEqual(last.execution.actions, ("entry", "protect"))
                self.assertEqual(engine.state.cash, F("10094.56"))

    def test_stop_gap_capped_target_and_stationary_bid(self):
        for profile, size, stop, gap, regular_loss, gap_loss in (
                ("base", 16, 1257, 1198, "24.32", "33.76"),
                ("adverse", 15, 1254, 1195, "24.15", "33.00")):
            for outcome, price, loss in (("stop", stop, regular_loss), ("gap", gap, gap_loss)):
                engine, rows = play(profile, outcome=outcome)
                self.assertEqual(fills(rows)[-1], ("stop", price, size))
                self.assertEqual(engine.state.cash, 10000 - F(loss))
        engine, rows = play(overrides=((EXIT, 2120, 10),))
        self.assertEqual(fills(rows)[-1], ("target", 2000, 16))
        self.assertEqual((engine.state.peak, engine.state.cash), (F("10094.56"), F("10094.56")))
        changes = ((EXIT - 1, 1265, 10), (EXIT, 1265, 16))
        engine, rows = play(short=True, overrides=changes)
        before, after = quote(rows, EXIT - 1), quote(rows, EXIT)
        self.assertEqual(before.update.state.held, 16)
        self.assertEqual(before.update.step.event.bid, after.update.step.event.bid)
        self.assertEqual(after.update.step.event.ask, BASE + 1751)
        self.assertEqual(fills(rows)[-1], ("stop", 1753, 16))
        self.assertEqual(engine.state.cash, 10000 - F("24.32"))

    def test_new_york_protection_then_clock_for_survivors(self):
        for bid, kind, price, net in ((1500, "clock", 1498, "14.24"),
                                     (1200, "stop", 1198, "-33.76"),
                                     (2100, "target", 2000, "94.56")):
            engine, rows = play(outcome="clock", overrides=((CLOSE, bid, 10),))
            self.assertEqual(quote(rows, CLOSE).execution.actions, (kind,))
            self.assertEqual(fills(rows)[-1], (kind, price, 16))
            self.assertEqual(engine.state.cash, 10000 + F(net))

    def test_source_and_receipt_both_required_before_1615(self):
        def stale(q, stamp):
            return replace(q, source_ms=q.source_ms - 1) if stamp == CLOSE else q

        engine, rows = play(outcome="clock", overrides=((CLOSE + 1, 1510, 10),), edit=stale)
        self.assertEqual(quote(rows, CLOSE - 1).update.state.held, 16)
        self.assertEqual(quote(rows, CLOSE + 1).execution.actions, ("clock",))
        self.assertEqual(engine.state.cash, F("10015.84"))

        def absent(q, stamp):
            return replace(q, tradeable=False) if CLOSE <= stamp < CUTOFF else q

        engine, rows = play(outcome="clock", overrides=((CUTOFF, 2100, 10),), edit=absent)
        self.assertTrue(engine.halted)
        self.assertEqual(rows[-1].execution.actions, ("unresolved",))
        self.assertIs(type(rows[-1].update.step.event), Clock)
        self.assertEqual(rows[-1].update.step.event.receipt_ms, midnight() + CUTOFF)
        self.assertEqual((engine.state.held, engine.state.stop, engine.state.equity),
                         (16, BASE + 1259, None))
        self.assertEqual(fills(rows), [("entry", 1402, 16)])
        with self.assertRaises(InputError):
            engine.finish()
