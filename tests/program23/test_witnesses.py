"""Independent accounting, chronology, and deliberate fault checks. Invented data only."""

from dataclasses import replace
from decimal import Decimal as D
import json
import unittest

from .catalogue import frozen
from .harness import COSTS, Divergence, audit, compare, legal_steps
from .ledgers import LEDGERS
from .timing import SCENARIOS


class AccountingTests(unittest.TestCase):
    def test_pinned_costs(self):
        for profile, (slip, fee, long_day, short_day) in COSTS.items():
            suffix = "" if profile == "base" else "-adverse"
            terms = json.loads(frozen(f"config/tick-pilot-003{suffix}.json"), parse_float=D)
            self.assertEqual((slip, fee, long_day, short_day), (
                terms["slippage_pips"] * 10, terms["commission_per_lot_round_turn"],
                -terms["swap_long_per_lot"], -terms["swap_short_per_lot"]))
            self.assertEqual([terms[k] for k in (
                "contract_size", "leverage", "initial_equity", "lot_min", "lot_step",
                "lot_max", "risk_fraction", "daily_loss_fraction", "triple_swap_weekday",
                "max_spread_pips")],
                [100000, 10, 10000, D(".01"), D(".01"), 1, D(".0025"), D(".01"), 2, D("1.5")])

    def test_all_postings(self):
        self.assertEqual(len(LEDGERS), 22)
        self.assertEqual(sum(len(path.tape) for path in LEDGERS.values()), 78)
        for name, path in LEDGERS.items():
            with self.subTest(path=name):
                audit(name, path)

    def test_equal_ohlc_different_paths(self):
        a, b = LEDGERS["high-before-fill"], LEDGERS["fill-before-high"]
        for side in ("bid", "ask"):
            def candle(path):
                values = [getattr(event, side) for event in path.tape]
                return values[0], max(values), min(values), values[-1]
            self.assertEqual(candle(a), candle(b))
        self.assertEqual((a.expected[-1].cash, b.expected[-1].cash),
                         (D("9976.90"), D("10008.80")))
        self.assertEqual(a.order, b.order)
        self.assertEqual(a.cost, b.cost)

    def test_mayne_shared_gap(self):
        b, d = LEDGERS["breaker-gap"], LEDGERS["midpoint-gap"]
        self.assertEqual(b.tape, d.tape)
        self.assertEqual([q.ask - q.bid for q in b.tape], [8, 10])
        self.assertEqual((b.expected[-1].cash, d.expected[-1].cash),
                         (D("9965.03"), D("9961.07")))

    def test_sizing_boundaries(self):
        # CL/E06. A single step including opening fee costs exactly 111.13 USD.
        for free, whole, split in (("111.129", 0, 0), ("111.13", 1, 0),
                                   ("333.39", 3, 2), ("10000", 23, 22)):
            for even, expected in ((False, whole), (True, split)):
                with self.subTest(free=free, even=even):
                    self.assertEqual(legal_steps(D(10000), D(10000), 1095, 999,
                                                 "base", even, free=D(free)), expected)
        # TM/X14. Ordinary per-lot loss = 171 + 2 + 7 = 180.
        for cash, paused, steps in ((9906, False, 3), (9901, False, 0), (9900, True, 0),
                                    (10010, True, 0), (10010, False, 13)):
            self.assertEqual(legal_steps(D(cash), D(10000), 1460, 1289, "base",
                                         paused=paused), steps)
        # ICT/H08. Equal admission rules, different preceding balances.
        for cash, steps in (("9976.20", 0), ("10000", 1)):
            self.assertEqual(legal_steps(D(cash), D(cash), 3000, 514, "base"), steps)

    def test_pause_examples(self):
        # S02 R01 is an injected reference test. No overnight ICT position.
        self.assertLessEqual(D(9895), D(10000) * D(".99"))
        self.assertGreater(D(9895), D(9990) * D(".99"))
        # CL/E08 and JEA/X12. A restart carries the prior latch across recovery.
        for initial, mark, expected in (
                (False, "9900.001", False), (False, "9900", True), (False, "9899.999", True),
                (True, "9960", True), (True, "10010", True)):
            self.assertEqual(initial or D(mark) <= D(10000) * D(".99"), expected)

    def test_weekend_reference(self):
        # R05. A base 0.10 short during closure, no new price. Day of charge
        # refers to the elapsed weekday. Reference is the mark before the fee.
        balance = D(10000)
        for day, reference, charge, after in (
                (4, "10000", "0.15", "9999.85"),
                (5, "9999.85", "0", "9999.85"),
                (6, "9999.85", "0", "9999.85")):
            self.assertEqual(balance, D(reference))
            debit = D(".10") * COSTS["base"][3] * int(day < 5)
            self.assertEqual(debit, D(charge))
            balance -= debit
            self.assertEqual(balance, D(after))


class TimingTests(unittest.TestCase):
    def test_invented_timelines(self):
        self.assertEqual(len(SCENARIOS), 28)
        self.assertEqual(sum(len(t.tape) for t in SCENARIOS.values()), 64)
        for name, trace in SCENARIOS.items():
            with self.subTest(trace=name):
                self.assertTrue(trace.initial and trace.tape)
                self.assertEqual(len(trace.tape), len(trace.expected))
                for q, actions in zip(trace.tape, trace.expected, strict=True):
                    self.assertLessEqual(q.source_ms, q.receipt_ms)
                    self.assertEqual(q.bid is None, q.ask is None)
                    if q.bid is not None:
                        self.assertLessEqual(q.bid, q.ask)
                    self.assertTrue(actions and all(type(a) is str and a for a in actions))

    def test_pivot_and_peer_prefixes(self):
        a, b = SCENARIOS["pivot-confirm"], SCENARIOS["pivot-tie"]
        self.assertEqual(a.tape[:5], b.tape[:5])
        compare("pivot-prefix", a.expected[:5], b.expected[:5])
        self.assertNotEqual(a.tape[-1], b.tape[-1])
        self.assertNotEqual(a.expected[-1], b.expected[-1])
        a, b = SCENARIOS["peer-tie-then-extend"], SCENARIOS["peer-tie-then-hold"]
        self.assertEqual(a.tape[:2], b.tape[:2])
        self.assertNotEqual(a.tape[-1], b.tape[-1])
        compare("peer-suffix", a.expected, b.expected)

    def test_peer_dispositions_stay_distinct(self):
        for name, disposition in (("ordered-equality", "H-copy-A"),
                                  ("tie-then-hold", "H-decline"),
                                  ("late", "classify-late-miss"),
                                  ("missing", "H-unknown"), ("stale", "H-unknown"),
                                  ("wrong-start", "H-unknown"), ("unordered-tie", "H-unknown")):
            actions = [a for step in SCENARIOS["peer-" + name].expected for a in step]
            self.assertIn("A-buy-1340", actions)
            self.assertIn(disposition, actions)

    def test_both_clocks_and_cutoff(self):
        trace = SCENARIOS["strict-readiness"]
        fresh = next(i for i, q in enumerate(trace.tape) if min(q.source_ms, q.receipt_ms) > 2000)
        self.assertEqual(fresh, 4)
        self.assertIn("activate-1340", trace.expected[fresh])
        for key in ("on-cutoff", "late-receipt", "after-cutoff"):
            self.assertEqual(SCENARIOS[key].expected[0], ("expire", "release-slot", "no-fill"))
        self.assertIn("fill-1340", SCENARIOS["last-in-window"].expected[0])


class FaultTests(unittest.TestCase):
    def test_wrong_total(self):
        path = LEDGERS["both-capped"]
        # Keep prices, quantities, fees and the rest of the ledger unchanged.
        bad = path.expected[:-1] + (path.expected[-1]._replace(cash=D("10058.64")),)
        message = r"both-capped step 3 cash: expected 10058\.630*, got 10058\.64$"
        with self.assertRaisesRegex(Divergence, message):
            compare("both-capped", path.expected, bad)
        with self.assertRaisesRegex(Divergence, message):
            audit("both-capped", replace(path, expected=bad))

    def test_first_error_even_if_ending_matches(self):
        path = LEDGERS["split-carry"]
        for i, changes, error in (
                (0, {"reserved": 23}, "reserved"),
                (1, {"actions": path.expected[1].actions[:1]}, "action 2"),
                (2, {"fees": D("0.38")}, "fees"),
                (3, {"carry": D(0)}, "carry"),
                (4, {"reference": D("10039.49")}, "reference"),
                (4, {"held": 11.0}, "held")):
            with self.subTest(step=i + 1, fault=error):
                bad = list(path.expected)
                bad[i] = bad[i]._replace(**changes)
                with self.assertRaisesRegex(Divergence, f"step {i + 1} {error}"):
                    compare("split-carry", path.expected, bad)

    def test_wrong_exit_side_and_pause_reset(self):
        path = LEDGERS["short-widen"]
        wrong = replace(path, tape=path.tape[:-1] + (path.tape[-1]._replace(ask=1325),))
        with self.assertRaisesRegex(Divergence, "no exit due"):
            audit("short-widen", wrong)
        path = LEDGERS["gap-pause"]
        bad = list(path.expected)
        bad[2] = bad[2]._replace(paused=False)
        with self.assertRaisesRegex(Divergence, "step 3 paused"):
            audit("gap-pause", replace(path, expected=bad))

    def test_early_confirmation_and_trace_length(self):
        trace = SCENARIOS["pivot-confirm"].expected
        with self.assertRaisesRegex(Divergence, "step 3 action 1"):
            compare("future", trace, trace[:2] + trace[-1:] + trace[3:])
        with self.assertRaisesRegex(Divergence, "missing event"):
            compare("truncated", trace, trace[:-1])
        with self.assertRaisesRegex(Divergence, "extra event"):
            compare("duplicated", trace, trace + trace[-1:])
        with self.assertRaisesRegex(Divergence, "step 2 action 1"):
            compare("inclusive", SCENARIOS["spread-at-cap"].expected,
                    SCENARIOS["spread-over-cap"].expected)
