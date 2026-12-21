"""S02 R01–R06 and injected account marks, independent of any execution engine."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.balances import (
    DAY_MS, Account, Commitment, Plan, advance, mark,
)
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.sizing import budget, costs, size


# Days since the Unix epoch. 1970-01-07 is Wednesday.
WED, THU, FRI, SAT, SUN, MON = range(6, 12)
BASE = costs("base")


def opening(day):
    return Account(day=day, peak_ms=day * DAY_MS)


def holding(day, plan, steps, profile="base"):
    """Inject an already protected holding with a supported USD 10,000 mark."""
    volume = size(10000, 10000, plan.entry, plan.stop, profile, split=plan.split,
                  cap_steps=plan.cap_steps)
    return replace(opening(day), commitment=Commitment(plan, volume, held=steps))


class BalanceTests(unittest.TestCase):
    def test_r01_precharge_reference(self):
        # S02 injection only. Force a USD 10 debit on a 0.10 lot Thursday hold.
        state = holding(THU, Plan(1, "buy", 111108, 110999, cap_steps=10), 10)
        injected = replace(BASE, long=F(100))
        new, (row,) = advance(state, FRI, injected)
        self.assertEqual((row.reference, row.carry, row.equity), (10000, 10, 9990))
        self.assertFalse(new.paused)
        observed = mark(new, FRI * DAY_MS + 1, F(9895))
        self.assertTrue(observed.paused)
        self.assertEqual(observed.reference, 10000)
        self.assertGreater(observed.equity, row.equity * F(99, 100))

    def test_r02_wednesday_long(self):
        state = holding(WED, Plan(2, "buy", 111108, 110999), 21)
        new, (row,) = advance(state, THU, BASE)
        self.assertEqual((row.day, row.origin, row.held), (THU, 2, 21))
        self.assertEqual((new.reference, new.carry, new.equity),
                         (10000, F("1.89"), F("9998.11")))
        self.assertEqual(new.stop, 110999)
        self.assertTrue(mark(new, THU * DAY_MS + 1, F(9899)).paused)
        self.assertEqual(row.equity * F(99, 100), F("9898.1289"))

    def test_r03_residual_charge_once(self):
        plan = Plan(3, "buy", 111095, 110999, split=True)
        for profile, expected in (("base", "0.99"), ("adverse", "1.98")):
            with self.subTest(profile=profile):
                state = holding(WED, plan, 11, profile)
                self.assertEqual(state.commitment.size.steps, 22)
                self.assertEqual(state.margin, F("1222.045"))
                new, (row,) = advance(state, THU, costs(profile))
                self.assertEqual((row.held, row.carry), (11, F(expected)))
                self.assertEqual((new.held, new.stop, new.carry), (11, 110999, F(expected)))
                self.assertEqual(advance(replace(new), THU, costs(profile)), (new, ()))
                # Inject a completed exit. Clearing exposure cannot reverse a posted debit.
                flat = replace(new, commitment=None)
                self.assertEqual(advance(flat, FRI, costs(profile))[0].carry, F(expected))

    def test_r04_daily_room_and_pause(self):
        state = opening(WED)
        for i, (cash, steps, count) in enumerate(
                ((9906, 3, 0), (9901, 0, 0), (9900, 0, 1), (10010, 0, 1)), 1):
            # Inject successive flat balances to isolate daily headroom from fill rules.
            state = mark(replace(state, gross=F(cash - 10000)), WED * DAY_MS + i, F(cash))
            decision = size(state.cash, state.reference, 111460, 111289, "base",
                            paused=state.paused)
            self.assertEqual((decision.steps, state.pauses, state.paused),
                             (steps, count, bool(count)))
        self.assertEqual(decision.budget, 0)
        self.assertEqual(advance(state, WED, BASE), (state, ()))
        fresh, (row,) = advance(state, THU, BASE)
        self.assertEqual((fresh.reference, fresh.paused, row.carry), (10010, False, 0))
        self.assertEqual(budget(fresh.equity, fresh.reference), F("25.025"))

    def test_r05_closed_weekend_and_reopening(self):
        friday = holding(FRI, Plan(5, "sell", 111315, 111411, cap_steps=10), 10)
        monday, rows = advance(friday, MON, BASE)
        self.assertEqual([(b.day, b.reference, b.carry) for b in rows], [
            (SAT, 10000, F("0.15")), (SUN, F("9999.85"), 0), (MON, F("9999.85"), 0),
        ])
        self.assertEqual((monday.cash, monday.equity, monday.carry),
                         (F("9999.85"), F("9999.85"), F("0.15")))
        # Compare catching up all missed observations to advancing one midnight at a time.
        state = friday
        for row in rows:
            state, recorded = advance(replace(state), row.day, BASE)
            self.assertEqual(recorded, (row,))
            self.assertEqual(advance(state, row.day, BASE), (state, ()))
        self.assertEqual(state, monday)
        at = MON * DAY_MS + 1
        self.assertFalse(mark(state, at, F("9899.8516")).paused)
        gap = mark(state, at, F("9899.8515"))
        self.assertEqual((gap.reference, gap.paused, gap.held), (F("9999.85"), True, 10))
        self.assertEqual(advance(gap, MON, BASE), (gap, ()))

    def test_r06_flat_or_unresolved_close(self):
        # Two alternatives for the ICT-A close. Only a proven settlement is flat.
        settled = mark(replace(opening(WED), gross=F("7.14")), WED * DAY_MS + 1, F("10007.14"))
        new, (row,) = advance(settled, THU, BASE)
        self.assertEqual((row.held, row.carry, row.origin), (0, 0, None))
        self.assertEqual(new.reference, new.equity)
        self.assertEqual(new.equity, F("10007.14"))
        unresolved = replace(holding(WED, Plan(6, "buy", 111340, 111179), 14), equity=None)
        with self.assertRaisesRegex(InputError, "unsupported-day-transition"):
            advance(unresolved, THU, BASE)
        self.assertEqual((unresolved.held, unresolved.equity, unresolved.carry), (14, None, 0))

    def test_pause_releases_only_unfilled_capacity(self):
        held = holding(WED, Plan(7, "buy", 111340, 111179), 14)
        pending = replace(held, commitment=replace(held.commitment, held=0))
        waiting = replace(opening(WED), waiting=8)
        at = WED * DAY_MS + 1
        for state in (pending, waiting, held):
            self.assertTrue(state.occupied)
            # Inject a threshold loss in each state, independently of its cause.
            hit = mark(state, at, F(9900))
            again = mark(hit, at + 1, F(9899))
            recovered = mark(again, at + 2, F(10001))
            for snapshot in (hit, again, recovered):
                self.assertEqual((snapshot.paused, snapshot.pauses), (True, 1))
                self.assertEqual((snapshot.waiting, snapshot.reserved, snapshot.reserved_fee),
                                 (None, 0, 0))
                self.assertEqual(snapshot.occupied, bool(state.held))
                if state.held:
                    self.assertEqual((snapshot.stop, snapshot.held), (111179, 14))
                    self.assertEqual(snapshot.margin, state.margin)
                else:
                    self.assertEqual(snapshot.free, snapshot.equity)
                    self.assertEqual(budget(snapshot.equity, snapshot.reference,
                                            paused=snapshot.paused), 0)

    def test_mark_fee_and_rollover_pause_boundaries(self):
        # G1 boundary probes. Only this injection varies the debit schedule.
        # The configured financing rates remain fixed in the book.
        base = holding(THU, Plan(8, "buy", 111108, 110999, cap_steps=10), 10)
        for offset in (F(-1, 1000), F(0), F(1, 1000)):
            equity = 9900 + offset
            expected = offset <= 0
            debit = F(10000) - equity
            observed = mark(base, THU * DAY_MS + 1, equity)
            charged = replace(opening(THU), fees=debit)
            fee = mark(charged, THU * DAY_MS + 1, charged.cash)
            rolled, (row,) = advance(base, FRI, replace(BASE, long=debit * 10))
            self.assertEqual((row.reference, row.carry), (10000, debit))
            for state in (observed, fee, rolled):
                self.assertEqual((state.equity, state.paused), (equity, expected))
                later = mark(state, state.day * DAY_MS + 2, F(10005))
                self.assertEqual(later.paused, expected)
                self.assertEqual(later.stop, state.stop)

    def test_exact_drawdown_and_recovery(self):
        state = mark(opening(0), 3, F(9999))
        self.assertEqual((state.drawdown, state.max_drawdown_ms), (F(1, 10000), 3))
        state = mark(state, 5, F("10100.125"))
        self.assertEqual((state.peak_ms, state.last_recovery_ms, state.drawdown), (5, 5, 0))
        trough = mark(state, 19, F(10000))
        with self.assertRaisesRegex(InputError, "invalid-mark"):
            mark(trough, 18, F(10001))
        self.assertEqual((trough.max_drawdown, trough.max_drawdown_ms), (F(801, 80801), 19))
        self.assertEqual((trough.longest_drawdown_ms, trough.last_recovery_ms), (14, 5))
        recovered = mark(trough, 33, F("10100.125"))
        self.assertEqual((recovered.longest_drawdown_ms, recovered.last_recovery_ms), (28, 33))
        self.assertEqual((recovered.drawdown, recovered.max_drawdown), (0, F(801, 80801)))
        self.assertIsNone(replace(trough, equity=None).drawdown)

    def test_distress_preserves_exposure(self):
        state = holding(WED, Plan(9, "buy", 111108, 110999), 21)
        at = WED * DAY_MS + 1
        deficit = mark(state, at, state.margin - F(1, 1000))
        self.assertEqual(deficit.incidents, ("margin-deficit",))
        exhausted = mark(deficit, at + 1, F(0))
        self.assertEqual(exhausted.incidents, ("margin-deficit", "nonpositive-equity"))
        self.assertEqual((exhausted.held, exhausted.stop, exhausted.drawdown), (21, 110999, 1))
        self.assertEqual(mark(exhausted, at + 2, F(-1)).drawdown, F(10001, 10000))

    def test_unknown_or_regressing_marks(self):
        state = opening(WED)
        for unsupported in (WED - 1, WED + 4097):
            with self.assertRaisesRegex(InputError, "unsupported-day-transition"):
                advance(state, unsupported, BASE)
        for account, at, value in ((state, state.peak_ms - 1, F(9999)),
                                   (state, state.peak_ms, 9999.0),
                                   (replace(state, equity=None), state.peak_ms, F(9999))):
            with self.assertRaisesRegex(InputError, "invalid-mark"):
                mark(account, at, value)
