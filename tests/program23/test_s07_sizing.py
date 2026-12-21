"""S07 flat-account sizing witnesses and differential checks against S04."""

from dataclasses import FrozenInstanceError
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import unittest

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.sizing import budget, costs, size

from .harness import legal_steps


class SizingTests(unittest.TestCase):
    def test_pinned_003_terms(self):
        # Both hashes come from the frozen S01 source inventory. The runtime
        # takes only profile names and has no access to these configuration files.
        root = Path(__file__).resolve().parents[2] / "config"
        for name, filename, digest in (
            ("base", "tick-pilot-003.json",
             "e1c4a55e47dc50bd6bd77c8385bdcb24750806b5d3c109dce49c8113c099becc"),
            ("adverse", "tick-pilot-003-adverse.json",
             "1812e8d74f9e02dd5a3fa4d8028ae16fd868603da1a7a027954e3b44071a46f3"),
        ):
            path = root / filename
            self.assertEqual(path.resolve(), path)
            raw = path.read_bytes()
            self.assertEqual(sha256(raw).hexdigest(), digest)
            cfg = json.loads(raw, parse_float=F)
            rate = costs(name)
            self.assertEqual((cfg["symbol"], cfg["account_currency"], cfg["initial_equity"]),
                             ("EURUSD", "USD", 10000))
            self.assertEqual((cfg["contract_size"], cfg["leverage"]), (100000, 10))
            self.assertEqual((cfg["lot_min"], cfg["lot_step"], cfg["lot_max"]),
                             (F(1, 100), F(1, 100), 1))
            self.assertEqual((cfg["risk_fraction"], cfg["daily_loss_fraction"]),
                             (F(1, 400), F(1, 100)))
            self.assertEqual((cfg["broker_timezone"], cfg["triple_swap_weekday"]),
                             ("Etc/UTC", 2))
            self.assertEqual(cfg["max_spread_pips"] * 10, 15)
            self.assertEqual(rate.slip, cfg["slippage_pips"] * 10)
            self.assertEqual(rate.commission, cfg["commission_per_lot_round_turn"])
            self.assertEqual(rate.long, -cfg["swap_long_per_lot"])
            self.assertEqual(rate.short, -cfg["swap_short_per_lot"])

    def test_cl_split_floor_and_caps(self):
        # CL/E06. d=96, ordinary loss=105. W=10038 gives exactly 0.239 lot.
        def cl(w, **options):
            return size(w, 10000, 111095, 110999, "base", split=True, **options)

        decision = cl(10038)
        self.assertEqual(decision.budget / 105, F("0.239"))
        self.assertEqual((decision.steps, decision.steps // 2), (22, 11))
        self.assertEqual((decision.risk, decision.margin, decision.entry_fee),
                         (F("23.10"), F("2444.09"), F("0.77")))
        self.assertEqual(cl(10038, cap_steps=19).steps, 18)
        self.assertEqual(cl(10038, cap_steps=1).steps, 0)
        self.assertEqual(cl(10038, cap_steps=3).steps, 2)
        self.assertEqual(cl(10038, free=21 * F("111.13")).steps, 20)
        self.assertEqual(cl(10038, free=F("222.25999")).steps, 0)
        self.assertEqual(cl(F("9902.10")).steps, 2)
        self.assertEqual(cl(F("9902.09999")).steps, 0)

    def test_jea_step_and_quote_boundaries(self):
        # JEA/X09. One step costs 1.10 in ordinary risk and 111.115 to fund.
        def jea(w, **options):
            return size(w, 10000, 111080, 110979, "base", **options)

        for w in (9899, 9900, F("9900.0001"), F("9901.099999")):
            declined = jea(w)
            self.assertEqual((declined.steps, declined.margin, declined.risk, declined.entry_fee),
                             (0, 0, 0, 0))
        self.assertEqual(jea(F("9901.1")).steps, 1)
        self.assertEqual(jea(9906).steps, 5)
        self.assertEqual(jea(100000).steps, 100)
        self.assertEqual(jea(10000, free=F("111.115")).steps, 1)
        self.assertEqual(jea(10000, free=F("111.114999")).steps, 0)
        self.assertEqual(jea(10000, spread=15).steps, 22)
        self.assertEqual(jea(10000, spread=16).reason, "spread")
        with self.assertRaises(InputError):
            jea(10000, spread=-1)
        with self.assertRaises(InputError):
            size(10000, 10000, 0, 110979, "base")

    def test_largest_affordable_step(self):
        # IE/X14 and TM/X16. Exact deposit boundaries include the opening fee.
        for entry, stop, deposit in ((111108, 110999, F("111.143")),
                                     (111460, 111289, F("111.495"))):
            for steps in (1, 7):
                free = deposit * steps
                result = size(10000, 10000, entry, stop, "base", free=free)
                self.assertEqual(result.steps, steps)
                self.assertEqual(result.margin + result.entry_fee, free)
                for shortfall in (F(1, 10**20), result.entry_fee):
                    smaller = size(10000, 10000, entry, stop, "base", free=free - shortfall)
                    self.assertEqual(smaller.steps, steps - 1)
                    self.assertLessEqual(smaller.margin + smaller.entry_fee, free - shortfall)
                    if steps == 1:
                        self.assertEqual(smaller.reason, "insufficient-margin")

    def test_ict_floor_and_margin(self):
        # ICT/X13. A marketable 0.15 lot would risk 25.50 on a 25 budget.
        args = (111340, 111179, "base")
        self.assertEqual(size(10000, 10000, *args).steps, 14)
        self.assertEqual(size(F("9901.6999"), 10000, *args).steps, 0)
        self.assertEqual(size(10000, 10000, *args, free=111).steps, 0)
        self.assertEqual(size(10000, 10000, *args, free=F("445.5")).steps, 4)
        self.assertEqual(size(10000, 10000, *args, cap_steps=3).steps, 3)

    def test_daily_room_examples(self):
        # IE/X12 and TM/X14. Latching and reopening are account operations.
        for entry, stop, per_lot, steps in ((111108, 110999, 118, 5), (111460, 111289, 180, 3)):
            decision = size(9906, 10000, entry, stop, "base")
            self.assertEqual((decision.budget, decision.steps, decision.risk),
                             (6, steps, F(steps * per_lot, 100)))
            self.assertEqual(size(9901, 10000, entry, stop, "base").steps, 0)
            self.assertEqual(size(9900, 10000, entry, stop, "base").reason, "no-budget")
            self.assertEqual(size(10010, 10000, entry, stop, "base", paused=True).steps, 0)
        self.assertEqual(budget(10010, 10010), F("25.025"))
        self.assertEqual(budget(9906, 10000, weight=F(1, 2)), 3)
        self.assertEqual(budget(10000, 10000, weight=0), 0)

    def test_independent_s04_enumeration(self):
        # The S04 oracle tries quantities from largest to smallest with Decimal.
        # Size uses exact rational floor division at the absolute EURUSD price.
        for profile, split, sign, distance, w, free in product(
                ("base", "adverse"), (False, True), (-1, 1), (1, 96, 109, 171, 2492),
                (9900, 9901, 9906, 10000, 100000), (None, "0", "111.13", "333.39", "2222.60")):
            available = None if free is None else Decimal(free)
            expected = legal_steps(Decimal(w), Decimal(10000), 1095, 1095 + sign * distance,
                                   profile, split, free=available)
            result = size(w, 10000, 111095, 111095 + sign * distance, profile, split=split,
                          free=None if free is None else F(free))
            self.assertEqual(result.steps, expected, (profile, split, sign, distance, w, free))
            self.assertLessEqual(result.risk, result.budget)
            if free is not None:
                self.assertLessEqual(result.margin + result.entry_fee, F(free))

    def test_exact_types_and_invalid_requests(self):
        standard = dict(equity=10000, reference=10000, entry=111095, stop=110999, profile="base")
        with localcontext() as context:
            context.prec = 2
            decision = size(**standard)
        self.assertEqual(decision.entry_fee, F("0.805"))
        for value in (decision.margin, decision.risk, decision.entry_fee, decision.budget):
            self.assertIs(type(value), F)
        with self.assertRaises(FrozenInstanceError):
            decision.steps = 50
        self.assertEqual(size(**standard, free=-1).steps, 0)
        self.assertEqual(size(**{**standard, "stop": 111095}).reason, "zero-distance")
        for key, value in (("equity", 10000.0), ("reference", 0), ("entry", True), ("stop", -2),
                           ("profile", "other"), ("split", 1), ("free", Decimal("400")),
                           ("weight", True), ("weight", -1), ("weight", F(101, 100)),
                           ("paused", 0), ("spread", False), ("cap_steps", 101)):
            with self.subTest(field=key), self.assertRaises(InputError):
                size(**{**standard, key: value})
