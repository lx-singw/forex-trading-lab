"""S28. Independent expectations for small invented, already priced account paths."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import InputError
from forex_demo_lab.program23.balances import DAY_MS
from forex_demo_lab.program23.outcomes import (
    Exit, Mark, Opportunity, Valuation, example, first_divergence, summarize,
)


DAYS = (0, 1, 4)
HOUR = 3600000


def ledger(policy="JEA-A", changes=(1, 0, -1), profile="base"):
    return example(policy, "validation", profile, DAYS, changes)


class OutcomeTests(unittest.TestCase):
    def test_cl_v06(self):
        book = ledger("CASH", (0, 0, 0))
        row = summarize(book, DAYS)
        self.assertEqual((row.status, row.daily), ("complete-without-trades", (0, 0, 0)))
        self.assertEqual((row.net, row.net_return, row.max_drawdown, row.trades, row.fees), (0,) * 5)
        self.assertEqual((row.underwater, row.worst_interval, row.unrecovered), ((), None, False))
        self.assertEqual((row.per_trade, row.win_rate, row.profit_factor, row.per_origin), (None,) * 4)
        self.assertEqual(summarize(replace(ledger(), policy="CASH"), DAYS).reason, "cash-activity")

    def test_jea_v04(self):
        # Two exits of one invented thesis. Both gross proceeds sum to 0.15.
        # Entry and both exit fees total 0.14, so the "scratch" is a one-cent win.
        book = ledger(changes=(F("0.01"), 0, 0))
        p, = book.parents
        exits = (Exit(HOUR + 1000, 1, F("-0.05"), "first"), Exit(2 * HOUR, 1, F("0.20")))
        marks = p.valuations + (Valuation(HOUR + 1000, F("-0.1")),)
        closed = replace(p, exits=exits, valuations=marks, label="scratch")
        row = summarize(replace(book, parents=(closed,)), DAYS)
        self.assertEqual((row.status, row.exits, row.trades, row.setups), ("complete-with-trades", 2, 1, 1))
        self.assertEqual((row.net, row.wins, row.scratches, row.win_rate), (F("0.01"), 1, 0, 1))
        self.assertEqual((row.gross, row.fees, row.without_best_trade), (F("0.15"), F("0.14"), 0))
        self.assertEqual(row.opportunities[0].partial_exits, ((HOUR + 1000, 1, None),))
        self.assertEqual(row.opportunities[0].side, "buy")
        idle = summarize(ledger(changes=(0, 0, 0)), DAYS)
        invalid = summarize(replace(book, marks=book.marks[::-1]), DAYS)
        absent = summarize(None, DAYS)
        self.assertEqual((idle.status, invalid.status, absent.status),
                         ("complete-without-trades", "invalid", "unavailable"))
        self.assertEqual((idle.net, invalid.net, absent.net), (0, None, None))

    def test_ie_v07(self):
        book = ledger("IE-B", (1, 0, 2))
        idle = summarize(book, DAYS)
        self.assertEqual(idle.daily, (1, 0, 2))
        self.assertEqual(idle.active_days, (0, 4))
        self.assertIsNone(idle.profit_factor)
        for bad in (replace(book, marks=book.marks[::2]), replace(book, outage_days=(1,)),
                    replace(book, marks=book.marks[:1] + (Mark(1, 10002),) + book.marks[2:])):
            unsupported = summarize(bad, DAYS)
            self.assertEqual((unsupported.status, unsupported.daily, unsupported.net), ("invalid", (), None))
            self.assertIsNone(unsupported.win_rate)

    def test_tm_v08(self):
        flat = summarize(ledger("TM-E", (0, 0, 0)), DAYS)
        gain = ledger("TM-E", (1, 0, 0))
        unavailable = summarize(None, DAYS)
        self.assertTrue(flat.valid)
        self.assertIsNone(flat.win_rate)
        self.assertIsNone(summarize(gain, DAYS).profit_factor)
        self.assertFalse(unavailable.valid)
        for bad, reason in ((replace(gain, liabilities=1), "open-liability"),
                            (replace(gain, outage_days=(0,)), "unobserved-prices"),
                            (replace(gain, parents=(replace(gain.parents[0], exits=()),)), "open-parent")):
            invalid = summarize(bad, DAYS)
            self.assertEqual((invalid.status, invalid.reason, invalid.net), ("invalid", reason, None))

    def test_ict_v04(self):
        book = ledger("ICT-C", (0, 0, 0))
        miss = Opportunity("gap", "c1", 0, True, True, True, False, "miss", F(0))
        valid = replace(book, skips=(miss,), holidays=(1,))
        row = summarize(valid, DAYS)
        self.assertEqual((row.daily, row.signals, row.activations, row.trades), ((0, 0, 0), 1, 1, 0))
        self.assertEqual((row.vetoes, row.per_origin, row.holidays), ((("miss", 1),), 0, (1,)))
        self.assertEqual(row.opportunities, (miss,))
        for bad in (replace(valid, skips=(replace(miss, day=1),)), replace(valid, outage_days=(4,)),
                    replace(valid, skips=(replace(miss, net=F(3)),)),
                    replace(valid, skips=(replace(miss, side="long"),)),
                    replace(valid, skips=(replace(miss, activate_ms=DAY_MS),)),
                    replace(valid, skips=(replace(miss, signal_ms=HOUR, resolved_ms=1),)),
                    replace(valid, skips=(replace(miss, activation=False),))):
            self.assertFalse(summarize(bad, DAYS).valid)

        unknown = Opportunity("peer", "c1", 0, False, False, False, False, "unknown", None)
        self.assertIsNone(summarize(replace(book, skips=(unknown,)), DAYS).per_origin)
        required = summarize(replace(book, policy="ICT-H", skips=(unknown,)), DAYS)
        self.assertEqual((required.status, required.reason), ("invalid", "missing-peer-evidence"))

    def test_ict_v07(self):
        empty = ledger("ICT-F", (0, 0, 0))
        win = ledger("ICT-F", (1, 0, 0))
        p, = win.parents
        scratch = replace(p, exits=(replace(p.exits[0], gross=F("0.14")),))
        neutral = replace(empty, parents=(scratch,))
        for book, counts in ((empty, (0, 0, None)), (neutral, (1, 1, 0)), (win, (1, 0, 1))):
            row = summarize(book, DAYS)
            self.assertEqual((row.trades, row.scratches, row.win_rate), counts)
            self.assertIsNone(row.profit_factor)
        loss = summarize(ledger("ICT-F", (-1, 0, 0)), DAYS)
        self.assertEqual((loss.losses, loss.win_rate, loss.profit_factor), (1, 0, 0))

    def test_closure_and_midnight(self):
        # Friday exposure carried over two excluded dates. The next score is Monday.
        book = ledger(changes=(0, 2, 0))
        p, = book.parents
        for at in (4 * DAY_MS, 4 * DAY_MS + HOUR):
            held = replace(p, exits=(replace(p.exits[0], at_ms=at),))
            marks = (Mark(0, 10000), Mark(1, F("9999.58")), Mark(4, F("10001.94")))
            result = summarize(replace(book, parents=(held,), marks=marks), DAYS)
            self.assertEqual((result.carry, result.fees), (F("0.06"), F("0.14")))
            self.assertEqual(result.daily, (0, F("-0.42"), F("2.36")))
            self.assertEqual(result.net, F("1.94"))
            self.assertEqual(result.held_ms, at - DAY_MS - HOUR)
        self.assertEqual(summarize(replace(book, parents=(held,)), DAYS).reason, "unreconciled-mark")

    def test_partial_carry(self):
        days = (6, 7)  # Wednesday and Thursday
        book = example("CL-A", "validation", "base", days, (4, 0))
        p, = book.parents
        a, midnight = 6 * DAY_MS + 2 * HOUR, 7 * DAY_MS
        legs = (Exit(a, 1, F("1.04"), "first"), Exit(midnight, 1, F("3.10"), "target"))
        split = replace(p, exits=legs, valuations=p.valuations + (Valuation(a, F("0.5")),))
        marks = (Mark(6, F("10001.435")), Mark(7, F("10003.91")))
        result = summarize(replace(book, parents=(split,), marks=marks), days)
        self.assertEqual((result.gross, result.carry, result.net), (F("4.14"), F("0.09"), F("3.91")))
        self.assertEqual(result.daily, (F("1.435"), F("2.475")))
        self.assertEqual(result.net_return, F("0.000391"))

    def test_event_risk_and_gap(self):
        book = ledger(changes=(-120, 125, 0))
        p, q = book.parents
        stop = replace(p.exits[0], kind="stop", quote_id=7)
        trough = Valuation(HOUR + 1, F("-199.93"))
        p = replace(p, exits=(stop,), valuations=p.valuations + (trough,))
        row = summarize(replace(book, parents=(p, q)), DAYS)
        self.assertEqual((row.max_drawdown, row.worst_day, row.pauses), (F("0.02"), -120, 1))
        self.assertEqual(row.worst_interval, (HOUR, DAY_MS + 2 * HOUR))
        self.assertFalse(row.unrecovered)
        self.assertEqual(row.stops, ((7, 0),))
        self.assertEqual(row.max_stop_overshoot, F("117.82"))
        self.assertEqual(row.risks[0][1:], (2, F("2.18"), -60, F(-12000, 218)))
        self.assertEqual(row.without_best_trade, -120)
        shift = DAY_MS - 3 * HOUR
        later = replace(q, signal_ms=q.signal_ms - shift, activate_ms=q.activate_ms - shift,
                        entry_ms=q.entry_ms - shift, exits=(replace(q.exits[0], at_ms=5 * HOUR),),
                        valuations=(replace(q.valuations[0], at_ms=4 * HOUR),))
        paused = replace(book, parents=(p, later), marks=tuple(Mark(day, F(10005)) for day in DAYS))
        self.assertEqual(summarize(paused, DAYS).reason, "entry-after-pause")
        idle = summarize(ledger(changes=(0, 0, 1)), DAYS)
        self.assertEqual(idle.longest_drawdown_ms, 2 * HOUR)
        self.assertEqual(idle.underwater, ((4 * DAY_MS + HOUR, 4 * DAY_MS + 2 * HOUR),))

    def test_fragility(self):
        days = (89, 90, 364, 365)
        row = summarize(example("IE-A", "validation", "base", days, (4, -2, -1, 3)), days)
        self.assertEqual(row.year_counts, ((1970, 3), (1971, 1)))
        self.assertEqual(row.annual, (("1970", 1), ("1971", 3)))
        self.assertEqual(row.quarterly, (("1970-Q1", 4), ("1970-Q2", -2),
                                         ("1970-Q4", -1), ("1971-Q1", 3)))
        self.assertEqual((row.net, row.losing_streak, row.profit_factor), (4, 2, F(7, 3)))
        self.assertEqual((row.without_best_day, row.without_best_quarter), (0, 0))
        self.assertEqual((row.turnover_lots, row.max_margin), (F("0.16"), 220))
        for group in (row.annual, row.quarterly, row.weekdays, row.hours, row.origins,
                      row.sessions, row.sides, row.spreads, row.volatility):
            self.assertEqual(sum(v for _, v in group), 4)

    def test_first_divergence(self):
        self.assertIsNone(first_divergence(ledger("CASH", (0,) * 3),
                                           ledger("CASH", (0,) * 3, "adverse")))
        a, b = ledger(), ledger(profile="adverse")
        self.assertEqual(first_divergence(a, b), (HOUR, "commission"))
        self.assertEqual((summarize(a, DAYS).net, summarize(b, DAYS).net), (0, 0))
        missed = Opportunity("rail", "c1", 0, True, True, True, False, "miss", F(0),
                             signal_ms=1, activate_ms=2, resolved_ms=4)
        x = replace(ledger(changes=(0, 0, 0)), skips=(missed,))
        y = replace(x, profile="adverse", skips=(replace(missed, activate_ms=3),))
        self.assertEqual(first_divergence(x, y), (2, "activation"))
        self.assertEqual(first_divergence(x, replace(y, skips=(replace(missed, reason="expiry"),))),
                         (4, "skip"))
        undated = replace(missed, resolved_ms=None)
        self.assertEqual(first_divergence(replace(x, skips=(undated,)),
                                         replace(y, skips=(replace(undated, reason="expiry"),))),
                         (DAY_MS - 1, "skip-summary"))
        for bad in (a, replace(b, policy="JEA-B"), replace(b, partition="development"),
                    replace(b, marks=b.marks[::-1]), replace(b, liabilities=1)):
            with self.assertRaises(InputError):
                first_divergence(a, bad)

    def test_invalid_timelines(self):
        book = ledger(changes=(1, 0, 0))
        p, = book.parents
        stop = replace(p.exits[0], kind="stop", quote_id=2, steps=1, gross=F("0.57"))
        for bad in (replace(p, valuations=()), replace(p, steps=1), replace(p, signal_ms=p.entry_ms + 1),
                    replace(p, exits=(replace(p.exits[0], quote_id=2.1),)),
                    replace(p, exits=(stop, stop)), replace(p, margin=10000),
                    replace(p, exits=(replace(p.exits[0], at_ms=p.entry_ms - 1),)),
                    replace(p, exits=(replace(p.exits[0], kind="stop"),)),
                    replace(p, valuations=(replace(p.valuations[0], floating=-0.1),))):
            self.assertEqual(summarize(replace(book, parents=(bad,)), DAYS).status, "invalid")
        self.assertEqual(summarize(replace(book, parents=(p, p)), DAYS).reason, "overlap-or-order")
        for malformed in (DAYS[::-1], (1, 1), (True, 2), ()):
            with self.assertRaises(InputError):
                summarize(book, malformed)

    def test_binding_safety(self):
        book = ledger()
        p, q = book.parents
        for bad in (replace(book, policy="T12_D"), replace(book, profile="live"),
                    replace(book, parents=(replace(p, origin="../file"), q)),
                    replace(book, parents=(replace(p, campaign="invalid address"), q)),
                    replace(book, parents=(p, replace(q, origin=p.origin))),
                    replace(book, parents=(replace(p, gross_r=0), q))):
            row = summarize(bad, DAYS)
            self.assertEqual((row.status, row.policy, row.opportunities), ("invalid", None, ()))
