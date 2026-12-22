"""Exact contrasts on invented ledger examples and interval witnesses."""

from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, permutations, product
import unittest

from forex_demo_lab.program23.balances import DAY_MS
from forex_demo_lab.program23.contrasts import _correlation, _exposure, _opportunities, compare
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.outcomes import Opportunity, Valuation, example, summarize


DAYS = (100, 101, 102, 103)
HOUR = 3600000
START = DAYS[0] * DAY_MS


def path(p, changes, *, days=DAYS, cohort=None, cost="adverse", partition="validation"):
    row = summarize(example(p, partition, cost, days, changes, cohort=cohort), days)
    if not row.valid:
        raise AssertionError(row.reason)
    return row


class ContrastTests(unittest.TestCase):
    def test_cl_v06_identical_and_sparse(self):
        a = path("CL-A", (1, -2, 0, 4))
        b = path("CL-B", (1, -2, 0, 4))
        tied = compare(a, b)
        self.assertEqual((tied.days, tied.daily, tied.net, tied.mean, tied.variance),
                         (DAYS, (0, 0, 0, 0), 0, 0, 0))
        self.assertEqual((tied.correlation, tied.active_correlation), ("1.000000000000",) * 2)
        self.assertEqual(tied.shared_losses, (101,))
        flat = path("CASH", (0, 0, 0, 0))
        outlier = path("CL-C", (0, 0, 4, 0))
        sole = compare(outlier, flat)
        self.assertEqual((sole.left_net, sole.right_net, sole.mean, sole.variance), (4, 0, 1, 4))
        self.assertEqual((sole.active_days, sole.correlation, sole.active_correlation),
                         ((102,), None, None))
        self.assertEqual(outlier.without_best_trade, 0)
        idle = compare(path("CL-A", (0,) * 4), flat)
        self.assertEqual((idle.net, idle.variance, idle.active_days), (0, 0, ()))
        self.assertIsNone(idle.exposure.of_active)
        self.assertIsNone(idle.exposure.overlap)
        self.assertIsNone(idle.opportunities.fills.overlap)
        one = compare(path("CL-A", (2,), days=(100,)), path("CL-B", (1,), days=(100,)))
        self.assertEqual((one.mean, one.variance, one.correlation), (1, None, None))

    def test_cl_v06_dates_and_order(self):
        a = path("CL-A", (2, 1, 0, -1))
        b = path("CL-B", (0, -1, 1, 4))
        c = path("CL-C", (2, -1, -1, 2))

        def matrix(books):
            return tuple(compare(x, y) for x, y in combinations(sorted(
                books, key=lambda row: row.policy), 2))

        for order in permutations((a, b, c)):
            self.assertEqual(matrix(order), matrix((a, b, c)))
        self.assertEqual(compare(a, b).daily, (2, 2, -1, -5))
        self.assertEqual(compare(b, a).daily, (-2, -2, 1, 5))
        for other in (a, summarize(None, DAYS), replace(b, days=DAYS[::-1]),
                      replace(b, daily=b.daily[1:]), replace(b, net=b.net + 1),
                      path("CL-B", (0, 1, 4), days=(100, 102, 103)),
                      path("CL-B", (0,) * 4, cost="base"),
                      path("CL-B", (0,) * 4, partition="development")):
            with self.assertRaises(InputError):
                compare(a, other)
        with self.assertRaises(InputError):
            compare(replace(a, days=DAYS[::-1]), replace(b, days=DAYS[::-1]))

    def test_shifted_and_reversed_active_correlation(self):
        a = path("JEA-A", (0, 2, -1, 0))
        b = path("JEA-B", (0, -1, 2, 0))
        c = path("JEA-C", (0, 0, 2, -1))
        pair = compare(a, b)
        self.assertEqual((pair.mean, pair.variance), (0, 6))
        # All dates give -17/19. The two active dates alone give -1.
        self.assertEqual(pair.correlation, "-0.894736842105")
        self.assertEqual(pair.active_correlation, "-1.000000000000")
        shifted = compare(a, c)
        self.assertEqual(shifted.active_days, DAYS[1:])
        self.assertEqual(shifted.correlation, "-0.473684210526")
        self.assertEqual(_correlation((-1, 0, 1), (1, -2, 1)), "0.000000000000")
        self.assertEqual(_correlation((0, 1, 1), (0, 1, 2)), "0.866025403784")

    def test_ict_v09_campaigns(self):
        # Three labelled accounts share observations. Each still has only four dates.
        policies = ("ICT-A", "ICT-F", "ICT-H")
        cells = []
        for p in policies:
            book = example(p, "validation", "adverse", DAYS, (1, -1, 0, 0), cohort="morning")
            book = replace(book, parents=tuple(replace(r, campaign="shared") for r in book.parents))
            cells.append(summarize(book, DAYS))
        for a, b in combinations(cells, 2):
            pair = compare(a, b)
            self.assertEqual(pair.days, DAYS)
            self.assertEqual(pair.daily, (0,) * 4)
            self.assertEqual(pair.opportunities.shared, 2)
            self.assertEqual(pair.opportunities.campaigns, ("shared",))
            self.assertEqual(pair.opportunities.fills.overlap, 1)
            self.assertEqual(pair.shared_losses, (101,))
        unrelated = path("ICT-G", (1, -1, 0, 0))
        different = compare(cells[0], unrelated)
        self.assertEqual(different.exposure.overlap, 1)
        self.assertEqual(different.opportunities.shared, 0)
        self.assertIsNone(different.opportunities.signals.overlap)

        shared = replace(unrelated, opportunities=tuple(replace(o, campaign="shared")
                                                       for o in unrelated.opportunities))
        different = compare(cells[0], shared)
        self.assertEqual(different.opportunities.campaigns, ("shared",))
        self.assertEqual(different.opportunities.shared, 0)
        self.assertEqual(different.opportunities.unmatched_left, 2)
        self.assertEqual(different.opportunities.unmatched_right, 2)

    def test_ict_peer_reasons_on_one_origin(self):
        base = path("ICT-A", (3, 0, 0, 0), cohort="morning")
        book = example("ICT-H", "validation", "adverse", DAYS, (0,) * 4)
        for reason in ("peer-negative", "peer-late", "unknown"):
            net = None if reason == "unknown" else F(0)
            skip = Opportunity("morning-o1", "morning-c1", 100, False, False, False, False,
                               reason, net)
            peer = summarize(replace(book, skips=(skip,)), DAYS)
            if reason == "unknown":
                self.assertFalse(peer.valid)
                with self.assertRaises(InputError):
                    compare(base, peer)
                continue
            contrast = compare(base, peer)
            origins = contrast.opportunities
            self.assertEqual((contrast.net, origins.shared), (3, 1))
            self.assertEqual(origins.origins[0].right_reason, reason)
            self.assertEqual(origins.origins[0].right_net, net)
            self.assertEqual(origins.fills.unknown, 0)
            self.assertEqual(origins.fills.left_only, 1)

    def test_opposite_sides_and_partial_exit(self):
        base = path("IE-A", (3, 0, 0, 0), cohort="raid")
        book = example("IE-B", "validation", "adverse", DAYS, (3, 0, 0, 0), cohort="raid")
        parent, = book.parents
        reverse = summarize(replace(book, parents=(replace(parent, side="sell"),)), DAYS)
        pair = compare(base, reverse)
        self.assertEqual(pair.exposure.opposite_ms, HOUR)
        self.assertEqual(pair.opportunities.shared, 0)
        self.assertIsNone(pair.opportunities.fills.overlap)
        last, = parent.exits
        first = replace(last, at_ms=parent.entry_ms + 1000, steps=1, gross=F(0), kind="first")
        partial = replace(parent, exits=(first, replace(last, steps=1)),
                          valuations=parent.valuations + (Valuation(first.at_ms, F(-1)),))
        split = summarize(replace(book, parents=(partial,)), DAYS)
        pair = compare(base, split)
        self.assertEqual(pair.daily, (0,) * 4)
        self.assertEqual(pair.opportunities.origins[0].first_difference, "partial_exits")

    def test_opportunities_skip_unknown_and_first_disagreement(self):
        def row(key, reason, amount, *flags):
            return Opportunity(key, "campaign", 100, *flags, reason, amount,
                               steps=2 if flags[-1] else 0)

        won = row("raid", "closed", F(3), True, True, True, True)
        lost = replace(won, origin="shift", net=F(-1))
        skipped = row("raid", "busy", F(0), True, False, False, False)
        veto = row("shift", "spread", F(0), True, True, False, False)
        missed = row("gap", "miss", F(0), True, True, True, False)
        unknown = row("peer", "unknown", None, False, False, False, False)
        left = (won, veto, missed, unknown, replace(won, origin="later"))
        right = (replace(missed, resolved_ms=START + HOUR), replace(won, origin="later", steps=1),
                 skipped, lost, unknown)
        match = _opportunities(left, right)
        self.assertEqual((match.shared, match.fills.unknown), (5, 1))
        self.assertEqual((match.signals.overlap, match.attempts.overlap,
                          match.activations.overlap, match.fills.overlap), (1, F(3, 4), F(1, 2), F(1, 3)))
        self.assertEqual((match.fills.both, match.fills.left_only, match.fills.right_only,
                          match.fills.neither), (1, 1, 1, 1))
        origins = {o.origin: o for o in match.origins}
        self.assertEqual(origins["gap"].first_difference, "resolved_ms")
        self.assertEqual(origins["later"].first_difference, "steps")
        self.assertEqual((origins["raid"].right_reason, origins["raid"].left_net), ("busy", 3))
        self.assertEqual((origins["shift"].first_difference, origins["shift"].right_net),
                         ("activation", -1))
        self.assertIsNone(origins["peer"].left_net)
        with self.assertRaises(InputError):
            _opportunities(left + (won,), right)

    def test_same_opposite_closure_and_common_stops(self):
        # Isolate the duration calculation using supported intervals and stop identities.
        def t(hour):
            return START + hour * HOUR

        a = path("JEA-A", (0, 0), days=(100, 102))
        left = replace(a, holds=((t(1), t(30), "buy"), (t(33), t(50), "sell"),
                                 (t(51), t(51), "buy")),
                       stops=((10, 100), (11, 102)), underwater=((t(3), t(7)), (t(14), t(16))),
                       worst_interval=(t(14), t(16)))
        right = replace(a, holds=((t(2), t(10), "buy"), (t(15), t(28), "sell"),
                                  (t(40), t(54), "sell")),
                        stops=((10, 100), (13, 102)), underwater=((t(4), t(8)), (t(15), t(18))),
                        worst_interval=(t(15), t(18)))
        span = _exposure(left, right)
        self.assertEqual((span.either_ms, span.same_ms, span.opposite_ms, span.alone_ms),
                         tuple(q * HOUR for q in (50, 18, 13, 19)))
        self.assertEqual((span.of_elapsed.same, span.of_active.same, span.overlap),
                         (F(18, 72), F(18, 50), F(31, 50)))
        self.assertEqual((span.closure_ms, span.closure_either_ms, span.closure_both_ms),
                         (24 * HOUR, 21 * HOUR, 12 * HOUR))
        self.assertEqual((span.overnight_either, span.overnight_both), (2, 2))
        self.assertEqual((span.common_stops, span.common_stop_days), (((10, 100),), (100, 102)))
        self.assertEqual((span.underwater_together_ms, span.worst_overlap_ms), (4 * HOUR, HOUR))
        with self.assertRaises(InputError):
            _exposure(replace(left, holds=left.holds[::-1]), right)

    def test_every_four_step_exposure_pattern(self):
        # Independent discrete truth table over adjacent and opposite holds, including all-flat.
        def runs(sides):
            return tuple((START + i, START + i + 1, side) for i, side in enumerate(sides) if side)

        empty = path("IE-A", (0,), days=(100,))
        patterns = tuple(product((None, "buy", "sell"), repeat=4))
        for a, b in product(patterns, repeat=2):
            exp = _exposure(replace(empty, holds=runs(a)), replace(empty, holds=runs(b)))
            either = sum(bool(x or y) for x, y in zip(a, b))
            same = sum(x == y and bool(x) for x, y in zip(a, b))
            alone = sum(bool(x) != bool(y) for x, y in zip(a, b))
            self.assertEqual((exp.either_ms, exp.same_ms, exp.alone_ms, exp.opposite_ms),
                             (either, same, alone, either - same - alone))
