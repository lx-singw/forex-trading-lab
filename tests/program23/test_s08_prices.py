"""Pure decision price tests plus exact S07 postings for hand-worked fixtures."""

import csv
from dataclasses import FrozenInstanceError, replace
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote
from forex_demo_lab.program23.funding import Book, Exit
from forex_demo_lab.program23.prices import policy_spec, prices, select_exits


BASE = 110000
END = 7 * 86400000  # midnight after Wednesday


def tick(bid, spread=10, n=1, *, order=None, at=None):
    t = END - 10000 + n if at is None else at
    return Quote(seq=n, order=n if order is None else order, source_ms=t, receipt_ms=t,
                 bid=BASE + bid, ask=BASE + bid + spread)


def cl_terms(profile="base", side="buy"):
    if side == "buy":
        q, anchor, target, limit = tick(1140), 1000, 1450, 1085
    else:
        q, anchor, target, limit = tick(1260), 1400, 950, 1315
    terms, reason = prices("CL-A", profile, q, origin=1, side=side,
                           anchor=BASE + anchor, target=BASE + target, limit=BASE + limit)
    if reason:
        raise AssertionError(reason)
    return terms, q


class PriceTests(unittest.TestCase):
    def test_frozen_policy_bindings(self):
        source = Path(__file__).resolve().parents[2] / "docs/strategy-program/s02/adaptations.csv"
        self.assertEqual(source.resolve(), source)
        raw = source.read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),
                         "f470f3d1f8175f84714adf8b2822f90c83e87126b8168330db7df68a91934664")
        count = 0
        for row in csv.DictReader(raw.decode().splitlines()):
            if row["scope"] != "core" or row["id"] == "CASH":
                with self.assertRaises(InputError):
                    policy_spec(row["id"])
                continue
            spec = policy_spec(row["id"])
            self.assertEqual((spec.entry, spec.room, spec.exit, spec.priority),
                             tuple(row[k] for k in ("entry", "room", "exit", "waiting_attempt")))
            count += 1
        self.assertEqual(count, 41)
        for name in ("", "ie-A", "CL-D", "unknown", []):
            with self.assertRaises(InputError):
                policy_spec(name)

    def test_cl_worked_terms(self):
        for profile in ("base", "adverse"):
            for side, expected in (("buy", (1095, 999, 1287, 1450)),
                                   ("sell", (1315, 1411, 1123, 960))):
                terms, _ = cl_terms(profile, side)
                self.assertEqual((terms.plan.entry, terms.plan.stop, terms.first, terms.target),
                                 tuple(BASE + x for x in expected))
                self.assertEqual((terms.plan.side, terms.plan.split, terms.spread), (side, True, 10))
                with self.assertRaises(FrozenInstanceError):
                    terms.target = 1
        for target, reason in ((1286, "room"), (1287, "room"), (1288, "")):
            _, observed = prices("CL-B", "base", tick(1140), origin=1, side="buy",
                                 anchor=111000, target=BASE + target, limit=111085)
            self.assertEqual(observed, reason)

    def test_cl_exit_order(self):
        terms, _ = cl_terms()
        first = Exit("first", 111287)
        target = Exit("target", 111450)
        for bid, partial, expected in (
                (1286, False, ()), (1287, False, (first,)), (1287, True, ()),
                (1449, True, ()), (1450, True, (target,)), (1510, False, (first, target)),
                (1000, True, ()), (999, True, (Exit("stop", 110997),)),
                (900, False, (Exit("stop", 110898),))):
            result = select_exits(terms, "base", tick(bid), partial=partial, forced=False)
            self.assertEqual(result, expected)

    def test_cl_full_cash_matrix(self):
        # CL/E07. Mirror the hand example round 2410, swapping quote sides.
        # All four legs below are literal gross cash checks for 0.22 lot.
        for profile, entry_fee, open_mark, half_mark, totals in (
            ("base", "0.77", "9995.82", "10040.48", ("60.17", "10.34", "-21.56", "-43.34")),
            ("adverse", "1.10", "9994.50", "10039.49", ("60.17", "10.01", "-22.22", "-44.00")),
        ):
            for side in ("buy", "sell"):
                terms, activation = cl_terms(profile, side)

                def mirrored(bid, n, **kwargs):
                    return tick(bid if side == "buy" else 2400 - bid, n=n, **kwargs)

                for index, path in enumerate(((1500,), (1287, 999), (999,), (900,), (1287, 999))):
                    with self.subTest(profile=profile, side=side, index=index):
                        book = Book(profile, funded_ms=activation.receipt_ms)
                        book.post(activation, plan=terms.plan)
                        opened = book.post(mirrored(1085, 2), enter=True)
                        self.assertEqual((opened.entered, opened.fees, opened.state.equity),
                                         (22, F(entry_fee), F(open_mark)))
                        expected_carry = F(0)
                        for n, bid in enumerate(path, 3):
                            if index == 4 and n == 4:
                                weekly = book.post(Clock(seq=1, order=4, receipt_ms=END))
                                expected_carry = F("0.99" if side == "buy" else "0.495")
                                if profile == "adverse":
                                    expected_carry *= 2
                                self.assertEqual(weekly.carry, expected_carry)
                                self.assertEqual(weekly.state.reference, F(half_mark))
                                quote = mirrored(bid, n, order=5, at=END + 1)
                            else:
                                quote = mirrored(bid, n)
                            legs = select_exits(terms, profile, quote, partial=n == 4, forced=False)
                            row = book.post(quote, exits=legs)
                            if bid == 1287:
                                self.assertEqual((row.gross, row.fees, row.state.unpaid_exit_fee),
                                                 (F("21.12"), F(entry_fee) / 2, F(entry_fee) / 2))
                                self.assertEqual(row.state.equity, F(half_mark))
                        gross = F(totals[1 if index == 4 else index])
                        final = gross - 2 * F(entry_fee) - expected_carry + 10000
                        self.assertEqual((row.state.gross, row.state.fees, row.state.carry),
                                         (gross, 2 * F(entry_fee), expected_carry))
                        self.assertEqual((row.state.held, row.state.cash, row.state.equity),
                                         (0, final, final))

    def test_tm_room(self):
        # Y = 1290, stop = 1289, P = 1460. 2d = 342 exactly.
        for target, reason in ((1801, "room"), (1802, ""), (2000, "")):
            terms, observed = prices("TM-B", "base", tick(1500, 8), origin=1, side="buy",
                                     anchor=111290, target=BASE + target, limit=111460)
            self.assertEqual(observed, reason)
            if terms:
                self.assertEqual((terms.plan.entry, terms.plan.stop, terms.target),
                                 (111460, 111289, BASE + target))
            else:
                self.assertEqual(reason, "room")
        self.assertEqual(prices("TM-B", "base", tick(1500), origin=2, side="buy",
                                anchor=111461, target=112000, limit=111460),
                         (None, "invalid-distance"))

    def test_ge3_and_hourly_market_levels(self):
        for profile, p, h in (("base", 1108, 1502), ("adverse", 1111, 1499)):
            for side, q, anchor, target, expected in (
                ("buy", tick(1096), 1000, 1600, (p, 999, 1600)),
                ("sell", tick(1504), 1600, 1000, (h, 1611, 1010)),
            ):
                terms, reason = prices("IE-A", profile, q, origin=2, side=side,
                                       anchor=BASE + anchor, target=BASE + target, limit=None)
                self.assertFalse(reason)
                self.assertEqual((terms.plan.entry, terms.plan.stop, terms.target),
                                 tuple(BASE + x for x in expected))
        for policy in ("IE-B", "JEA-D"):
            for g, reason in ((326, "room"), (327, "")):
                self.assertEqual(prices(policy, "base", tick(1096), origin=1, side="buy",
                                        anchor=111000, target=111108 + g, limit=None)[1], reason)
        for side, expected in (("buy", (1108, 1007, 1310)), ("sell", (1094, 1195, 892))):
            terms, reason = prices("C00", "base", tick(1096), origin=2, side=side,
                                   anchor=101, target=0, limit=None)
            self.assertFalse(reason)
            self.assertEqual((terms.plan.entry, terms.plan.stop, terms.target),
                             tuple(BASE + x for x in expected))

    def test_ict_c_chart_distance_and_executable_room(self):
        for policy in ("ICT-C", "ICT-C+1h"):
            for target, anchor, reason in ((1149, 990, "chart-room"), (1150, 990, ""),
                                           (1150, 925, "room"), (1150, 926, "")):
                outcome = prices(policy, "base", tick(1070), origin=1, side="buy",
                                 anchor=BASE + anchor, target=BASE + target, limit=111000)
                self.assertEqual(outcome[1], reason)

    def test_jea_short_stop_and_cap(self):
        # JEA/X06. A stationary bid cannot rule out a protective ask crossing.
        for side in ("buy", "sell"):
            buy = side == "buy"
            q = tick(1280 if buy else 1260)
            terms, reason = prices("JEA-A", "base", q, origin=1, side=side,
                                   anchor=110980 if buy else 111400,
                                   target=111600 if buy else 110950, limit=111080 if buy else 111315)
            self.assertFalse(reason)
            book = Book("base", funded_ms=q.receipt_ms)
            book.post(q, plan=terms.plan)
            entered = book.post(tick(1070 if buy else 1315, n=2), enter=True)
            # JeaFx keeps the odd step on this 105 USD per lot short.
            self.assertEqual(entered.entered, 22 if buy else 23)
            if not buy:
                self.assertEqual(book.state.stop, 111411)
            current = tick(1800, n=3) if buy else tick(1315, 96, n=3)
            legs = select_exits(terms, "base", current, partial=False, forced=False)
            self.assertEqual(legs, (Exit("target", 111600) if buy else Exit("stop", 111413),))
            result = book.post(current, exits=legs)
            self.assertEqual((result.state.cash, result.state.peak),
                             (F("10112.86"), F("10112.86")) if buy else (F("9975.85"), 10000))

    def test_spread_boundary(self):
        for policy in ("CL-A", "JEA-B", "IE-C", "TM-C", "ICT-F"):
            limit = 111080 if policy_spec(policy).entry == "limit" else None
            for spread, reason in ((15, ""), (16, "spread")):
                terms, observed = prices(policy, "base", tick(1100, spread), origin=3, side="buy",
                                         anchor=110980, target=111900, limit=limit)
                self.assertEqual(observed, reason)
                self.assertEqual(terms is None, bool(reason))
        for side, q in (("buy", tick(1070)), ("sell", tick(1080))):
            self.assertEqual(prices("JEA-A", "base", q, origin=1, side=side, limit=111080,
                                    anchor=110980 if side == "buy" else 111180,
                                    target=111900 if side == "buy" else 110600),
                             (None, "marketable"))

    def test_forced_precedence(self):
        terms, _ = cl_terms()
        for bid, partial, legs in (
            (999, False, (Exit("stop", 110997),)),
            (1110, False, (Exit("clock", 111108),)),
            (1287, False, (Exit("first", 111287), Exit("clock", 111285))),
            (1287, True, (Exit("clock", 111285),)),
            (1550, False, (Exit("first", 111287), Exit("target", 111450))),
            (1550, True, (Exit("target", 111450),)),
        ):
            self.assertEqual(select_exits(terms, "base", tick(bid), partial=partial, forced=True),
                             legs)
        short, _ = cl_terms("adverse", "sell")
        self.assertEqual(select_exits(short, "adverse", tick(1210, 35), partial=False, forced=True),
                         (Exit("clock", 111250),))

    def test_incompatible_inputs(self):
        kwargs = dict(origin=1, side="buy", anchor=110980, target=111600, limit=111080)
        for changes in (dict(origin=True), dict(side="flat"), dict(anchor=1.5), dict(target=0),
                        dict(limit=None), dict(limit=False)):
            with self.assertRaises(InputError):
                prices("JEA-A", "base", tick(1280), **{**kwargs, **changes})
        terms, _ = cl_terms()
        for bad in (None, replace(tick(1280), tradeable=False), replace(tick(1280), symbol="GBPUSD")):
            with self.assertRaises(InputError):
                prices("JEA-A", "base", bad, **kwargs)
            with self.assertRaises(InputError):
                select_exits(terms, "base", bad, partial=False, forced=True)
        with self.assertRaises(InputError):
            prices("IE-B", "base", tick(1280), **kwargs)
        with self.assertRaises(InputError):
            select_exits(terms, "adverse", tick(1280), partial=False, forced=False)
        with self.assertRaises(InputError):
            select_exits(terms, "base", tick(1280), partial=1, forced=False)
