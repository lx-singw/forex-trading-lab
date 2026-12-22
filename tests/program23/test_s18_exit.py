"""S18. Compare invented London executions against independent cash and UTC examples."""

from copy import deepcopy
from dataclasses import replace
from datetime import date
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23.events import Clock, InputError, Quote
from forex_demo_lab.program23.fourth import Candidate
from forex_demo_lab.program23.pilot import _days

from .london_tapes import (
    BASE, CLOSE, CONFIRM, CUTOFF, DAY, EXIT, OPEN, RECLAIM, at, fixture, midnight,
)


@lru_cache(maxsize=4)
def prefix(policy, short):
    """Only the base-cost June variants share identical pre-07:00 evidence."""
    study, tape = fixture(short=short, history=20)
    prior = tuple(e for e in tape if e.receipt_ms < midnight() + OPEN)
    cell = Candidate(study, policy, "base")
    rows = tuple(cell.push(e) for e in prior)
    return study, prior, cell, rows


def play(policy, profile="base", *, day=DAY, short=False, stale=False, **changes):
    study, tape = fixture(day=day, short=short, history=20, **changes)
    if day == DAY and profile == "base":
        ref, earlier, original, rows = prefix(policy, short)
        if ref != study or earlier != tape[:len(earlier)]:
            raise AssertionError("different pre-open history")
        cell = deepcopy(original)
    else:
        cell, rows = Candidate(study, policy, profile), ()
    suffix = []
    for e in tape[len(rows):]:
        if stale and type(e) is Quote and e.source_ms == midnight(day) + CLOSE:
            # Received at 16:00 but sourced one millisecond too early to liquidate.
            e = replace(e, source_ms=e.source_ms - 1)
        suffix.append(cell.push(e))
        if cell.halted:
            break
    rows += tuple(suffix)
    if not cell.halted:
        final = cell.finish()
        marks = _days(study, profile, rows, final)
        if final.carry or final.occupied or sum(d.change for d in marks) != final.cash - 10000:
            raise AssertionError("unreconciled London settlement")
    return cell, rows


def quote(rows, offset, day=DAY):
    stamp = midnight(day) + offset
    return next(r for r in rows if type(r.update.step.event) is Quote
                and r.update.step.event.receipt_ms == stamp)


def fills(rows):
    return [(f.kind, f.price - BASE, f.steps) for r in rows for f in r.execution.fills]


class LondonExitTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_worked_quotes_costs_sizes_and_mirrored_sales(self):
        for policy, publication, profile, buy, sell, steps, risk, net in (
                ("TM-E", CONFIRM, "base", 1252, 1758, 30, "24.60", "102.30"),
                ("TM-E", CONFIRM, "adverse", 1255, 1755, 27, "24.57", "90.45"),
                ("TM-E0", RECLAIM, "base", 1232, 1778, 40, "24.80", "144.40"),
                ("TM-E0", RECLAIM, "adverse", 1235, 1775, 35, "24.85", "124.25")):
            for short in (False, True):
                with self.subTest(policy=policy, profile=profile, short=short):
                    cell, rows = play(policy, profile, short=short)
                    trigger, = (r for r in rows if r.execution.signals)
                    self.assertEqual(trigger.update.step.event.receipt_ms,
                                     midnight() + publication + 1000)
                    self.assertEqual(trigger.execution.active.ready_ms,
                                     midnight() + publication + 3000)
                    self.assertEqual(quote(rows, publication + 3000).execution.actions, ("wait",))
                    opened = quote(rows, publication + 4000)
                    self.assertEqual(opened.execution.actions, ("entry", "protect"))
                    self.assertEqual(opened.update.protected, BASE + (1831 if short else 1179))
                    self.assertEqual(opened.update.state.commitment.size.risk, F(risk))
                    self.assertEqual(fills(rows), [("entry", sell if short else buy, steps),
                                                   ("target", 1410 if short else 1600, steps)])
                    self.assertEqual(quote(rows, EXIT).execution.actions, ("target",))
                    self.assertEqual(cell.state.fees, F(steps * (7 if profile == "base" else 10), 100))
                    self.assertEqual(cell.state.cash, 10000 + F(net))

    def test_e08_late_confirmation_and_effective_protection_before_clock(self):
        late = ((CONFIRM, at(10) - CONFIRM),)
        for policy, steps, target, gap, clock in (("TM-E", 30, "102.30", "48.30", "71.70"),
                                                  ("TM-E0", 40, "144.40", "56.40", "103.60")):
            cell, rows = play(policy, outcome="clock", proofs=late)
            terminal = [p for r in rows for p in r.events if p.day == DAY][-1]
            self.assertEqual(terminal.reason, "late-turn")
            if policy == "TM-E":
                self.assertFalse(any(r.execution.signals for r in rows))
                self.assertEqual((cell.state.cash, fills(rows)), (10000, []))
            else:
                self.assertEqual(fills(rows)[-1], ("clock", 1498, steps))
                self.assertEqual(cell.state.cash, 10000 + F(clock))

            for bid, kind, price, net in ((1500, "clock", 1498, F(clock)),
                                          (1100, "stop", 1098, -F(gap)),
                                          (1700, "target", 1600, F(target))):
                cell, rows = play(policy, outcome="clock", overrides=((CLOSE, bid, 10),))
                self.assertEqual(quote(rows, CLOSE).execution.actions, (kind,))
                self.assertEqual(fills(rows)[-1], (kind, price, steps))
                self.assertEqual(cell.state.cash, 10000 + net)

    def test_last_millisecond_or_unresolved_settlement(self):
        for policy, size in (("TM-E", 30), ("TM-E0", 40)):
            last = ((CUTOFF - 1, 1450, 10),)
            cell, rows = play(policy, outcome="clock", stale=True, overrides=last)
            self.assertEqual(quote(rows, CLOSE).update.state.held, size)
            self.assertEqual(quote(rows, CUTOFF - 1).execution.actions, ("clock",))
            self.assertEqual(fills(rows)[-1], ("clock", 1448, size))
            self.assertFalse(cell.halted)

            # An apparent winning quote exactly at 16:15 cannot settle the position.
            cell, rows = play(policy, outcome="clock", stale=True, overrides=((CUTOFF, 1700, 10),))
            self.assertTrue(cell.halted)
            final = rows[-1]
            self.assertEqual(final.execution.actions, ("unresolved",))
            self.assertIs(type(final.update.step.event), Clock)
            self.assertEqual(final.update.step.event.receipt_ms, midnight() + CUTOFF)
            self.assertEqual(len(fills(rows)), 1)
            self.assertEqual((cell.state.held, cell.state.stop, cell.state.equity),
                             (size, BASE + 1179, None))
            with self.assertRaises(InputError):
                cell.finish()

    def test_short_spread_shock_on_the_close(self):
        for policy, steps, loss in (("TM-E", 30, "24.60"), ("TM-E0", 40, "24.80")):
            changes = ((CLOSE - 1, 1185, 10), (CLOSE, 1185, 16))
            cell, rows = play(policy, short=True, outcome="clock", overrides=changes)
            before, after = quote(rows, CLOSE - 1), quote(rows, CLOSE)
            self.assertEqual(before.update.state.held, steps)
            self.assertEqual(before.update.step.event.bid, after.update.step.event.bid)
            self.assertEqual(after.update.step.event.ask, BASE + 1831)
            self.assertEqual(fills(rows)[-1], ("stop", 1833, steps))
            self.assertEqual(cell.state.cash, 10000 - F(loss))

    def test_london_and_new_york_offsets_separate_on_both_dst_changes(self):
        # Independent UTC hours for the London close and the NY venue day end.
        for month, day, london, ny, policy in (
                (3, 6, 16, 22, "TM-E"), (3, 13, 16, 21, "TM-E0"), (3, 27, 15, 21, "TM-E"),
                (10, 23, 15, 21, "TM-E0"), (10, 30, 16, 21, "TM-E"), (11, 6, 16, 22, "TM-E0")):
            when = date(2012, month, day)
            zero = (when - date(1970, 1, 1)).days * at(24)
            with self.subTest(day=when, policy=policy):
                cell, rows = play(policy, day=when, outcome="clock", overrides=((CLOSE - 1, 1450, 10),))
                self.assertEqual(rows[-1].update.step.event.until_ms, zero + at(ny))
                before, at_close = quote(rows, CLOSE - 1, when), quote(rows, CLOSE, when)
                ticket = before.execution.active
                expected = zero + at(london)
                self.assertEqual((ticket.liquidate_ms, ticket.end_ms), (expected, expected + at(0, 15)))
                self.assertEqual(at_close.update.step.event.source_ms, expected)
                self.assertEqual(at_close.execution.actions, ("clock",))
                net = F("71.70" if policy == "TM-E" else "103.60")
                self.assertEqual(cell.state.cash, 10000 + net)
