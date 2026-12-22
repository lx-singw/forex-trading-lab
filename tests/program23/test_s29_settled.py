"""S29 exercises the actual S27 settlement and S28 contribution boundary."""

from dataclasses import replace
from fractions import Fraction as F
from unittest import TestCase

from forex_demo_lab.program23 import panel
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.jea_a import Panel
from forex_demo_lab.program23.outcomes import summarize
from forex_demo_lab.program23.raid_peer import Peer
from forex_demo_lab.program23.settled import convert

from . import challenger_tapes as h1, cl_tapes, ict_tapes


def replay(policy, profile, clock, tape, offset=0):
    view = panel.View(policy, clock, tape, offset, Peer())
    return panel._run(view, profile, digest(tape))


def hourly(policy="C01", profile="base", side=1, *, finish=25):
    # Publish the signal on Wednesday at 23:00. Let a marked winner carry
    # through midnight. Force the final exit one second before the endpoint.
    s = h1.FIRST
    tail = ((2100, s, 10), (2101, s, 10), (h1.HOUR - 1000, s + side * 40, 10),
            (h1.HOUR, s + side * 10, 10), (2 * h1.HOUR - 1000, s + side * finish, 10))
    plan, tape = h1.fixture("C01", profile, side=side, tail=tail)
    clock = Panel(plan.sessions, plan.known_ms, plan.funded_ms, plan.partition)
    return replay(policy, profile, clock, tape)


class SettledTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = hourly()

    def examine(self, result, rows):
        ledger = convert("validation", result, rows)
        outcome = summarize(ledger, tuple(day for day, _ in result.days))
        self.assertTrue(outcome.valid)
        self.assertEqual(sum(outcome.daily), result.state.cash - 10000)
        self.assertEqual(outcome.net, outcome.gross - outcome.fees - outcome.carry)
        self.assertEqual((outcome.trades, outcome.liabilities), (len(result.entries), 0))
        return ledger, outcome

    def test_ict_v08(self):
        # ICT-C closes before its local cutoff. Two different filled parents
        # and a cancelled attempt. No financing on the intraday account.
        ledger, intraday = self.examine(*replay("ICT-C", "base", *ict_tapes.paired()))
        self.assertEqual((intraday.trades, intraday.exits, len(ledger.skips)), (2, 2, 1))
        self.assertEqual((intraday.gross, intraday.fees, intraday.carry),
                         (F("1.89"), F("2.94"), 0))
        self.assertEqual(intraday.daily, (0, 0, F("-1.05")))

        # The same study's hourly opponent can carry. One open parent at
        # midnight yields two dated changes and exactly one completed trade.
        for profile, side, day1, day2, gross, fees, carry, spread, slip in (
                ("base", 1, "4.18", "-5.28", "2.42", "1.54", "1.98", "2.2", "0.88"),
                ("base", -1, "4.18", "-4.29", "2.42", "1.54", "0.99", "2.2", "0.88"),
                ("adverse", 1, "2.10", "-6.93", "1.05", "2.10", "3.78", "2.1", "2.10"),
                ("adverse", -1, "2.10", "-5.04", "1.05", "2.10", "1.89", "2.1", "2.10")):
            with self.subTest(profile=profile, side=side):
                cell = self.base if (profile, side) == ("base", 1) else hourly("C01", profile, side)
                ledger, row = self.examine(*cell)
                parent, = ledger.parents
                leg, = parent.exits
                self.assertEqual((leg.kind, leg.at_ms), ("clock", h1.OPEN + 2 * h1.HOUR - 1000))
                self.assertEqual((row.active_days, row.trades, row.exits), (row.days, 1, 1))
                self.assertEqual(row.daily, (F(day1), F(day2)))
                self.assertEqual((row.gross, row.fees, row.carry, row.spread, row.slip),
                                 tuple(map(F, (gross, fees, carry, spread, slip))))
                self.assertEqual(ledger.marks[0].equity, 10000 + F(day1))
                self.assertEqual(row.origins, ((parent.origin, F(day1) + F(day2)),))

    def test_explicit_split_and_master_order(self):
        result, rows = replay("CL-A", "base", *cl_tapes.fixture(), offset=17)
        ledger, outcome = self.examine(result, rows)
        parent, = ledger.parents
        self.assertEqual([(leg.kind, leg.steps, leg.quote_id) for leg in parent.exits],
                         [("first", 11, 2798), ("target", 11, 2799)])
        self.assertEqual((parent.steps, parent.entry, len(outcome.origins)), (22, 111095, 1))
        self.assertEqual((outcome.net, outcome.slip, outcome.spread), (F("58.63"), 0, F("2.2")))
        self.assertEqual(outcome.daily, (0, 0, 0, F("58.63"), 0))
        self.assertEqual(outcome.max_drawdown, F(11, 25000))

    def test_gap_takes_priority(self):
        # The same liquidation quote instead gaps through the protective stop.
        result, rows = hourly(finish=-250)
        ledger, outcome = self.examine(result, rows)
        parent, = ledger.parents
        self.assertEqual((parent.gross_r, parent.planned_risk), (22, F("23.98")))
        self.assertEqual(outcome.stops, ((237, 14014),))
        self.assertEqual(outcome.net, F("-61.60"))
        self.assertEqual(outcome.max_stop_overshoot, F("37.62"))

    def test_hourly_population_and_cash(self):
        cash, idle = self.examine(*hourly("CASH"))
        self.assertEqual((cash.parents, cash.skips, idle.daily), ((), (), (0, 0)))
        self.assertIsNone(idle.profit_factor)
        a, _ = self.examine(*self.base)
        b, _ = self.examine(*hourly("C00"))
        self.assertEqual(a.parents[0].origin, b.parents[0].origin)
        abstain, flat = self.examine(*hourly("C03"))
        self.assertEqual(flat.trades, 0)
        self.assertEqual(abstain.skips[0].reason, "no-signal")
        self.assertNotEqual(abstain.skips[0].origin, a.parents[0].origin)
        self.assertEqual(abstain.skips[0].campaign, a.parents[0].campaign)

    def test_identity_and_finality(self):
        result, rows = self.base
        for invalid in (replace(result, entries=()), replace(result, profile="adverse"),
                        replace(result, source="0" * 64), replace(result, offset=1),
                        replace(result, days=result.days[::-1]), replace(result, policy="CASH"),
                        replace(result, state=replace(result.state, gross=F(0)))):
            with self.assertRaises(InputError):
                convert("validation", invalid, rows)
        for bad in (rows[1:], rows[::-1], (object(), *rows[1:]), (*rows[:-1], None), list(rows)):
            with self.assertRaises(InputError):
                convert("validation", result, bad)
        with self.assertRaises(InputError):
            convert("outside", result, rows)

    def test_corrupt_amounts(self):
        result, rows = self.base
        rollover = next(r for r in rows if r.update.carry)
        boundary, = rollover.update.boundaries
        entered = next(r for r in rows if r.update.entered)
        settled = next(r for r in rows if r.update.exited)
        for row, change, code in (
                (rollover, {"boundaries": ()}, "missing-boundary"),
                (rollover, {"boundaries": (replace(boundary, reference=F(10000)),)}, "wrong-boundary"),
                (entered, {"protected": None}, "entry-protection"),
                (entered, {"state": replace(entered.update.state, equity=F(9999))}, "wrong-open-mark"),
                (settled, {"gross": F(0)}, "wrong-cash-posting")):
            update = replace(row.update, **change)
            bad = replace(row, update=update, execution=replace(row.execution, update=update))
            with self.assertRaisesRegex(InputError, code):
                convert("validation", result, tuple(bad if r is row else r for r in rows))
