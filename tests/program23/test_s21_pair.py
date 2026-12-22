"""S21. Changing the crossing, return time or price can favor either policy."""

from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.turn import Candidate
from forex_demo_lab.program23.turn_review import compare, run

from .cameron_tapes import fixture as hourly
from .raid_tapes import BASE, END, FILL, N, fixture, midnight


class PairTests(unittest.TestCase):
    def test_same_raid_shared_return_independent_stakes_and_costs(self):
        for short, profile, fnet, anet in (
                (False, "base", "107.68", "91.42"), (False, "adverse", "107.20", "91.00"),
                (True, "base", "99.45", "83.59"), (True, "adverse", "99.00", "83.20")):
            panel, tape = fixture(short=short, overrides=((FILL, 1310, 10),))
            pair = compare(panel, tape, profile)
            self.assertEqual([m.funded for m in pair.matches], ["neither", "both"])
            f, a = pair.matches[-1].f, pair.matches[-1].a
            self.assertEqual((f.path.key, f.path.y, f.path.m), (a.path.key, a.path.y, a.path.m))
            self.assertIsNone(f.path.n)
            self.assertEqual(f.activation.receipt_ms, midnight() + N + 4000)
            self.assertEqual(a.activation.receipt_ms, midnight() + END + 4000)
            self.assertEqual(f.exit, a.exit)
            self.assertEqual(f.entry.receipt_ms, midnight() + FILL)
            if short:
                # Reflecting 1338 produces 1662 bid, enough for A alone.
                self.assertEqual(a.entry.bid, BASE + 1662)
                self.assertEqual(f.entry.receipt_ms - a.entry.receipt_ms, 60000)
            else:
                self.assertEqual(f.entry, a.entry)
            self.assertEqual((f.terms.plan.stop, f.terms.target), (a.terms.plan.stop, a.terms.target))
            self.assertEqual((f.terms.plan.entry - BASE, a.terms.plan.entry - BASE),
                             (1680, 1660) if short else (1320, 1340))
            self.assertEqual((f.size.steps, a.size.steps), (15, 13) if short else (16, 14))
            self.assertEqual((f.net, a.net), (F(fnet), F(anet)))
            self.assertEqual(pair.f_minus_a, (0, 0, F(fnet) - F(anet)))
            self.assertEqual(pair.f.state.cash - pair.a.state.cash, sum(pair.f_minus_a))

    def test_first_ask_at_1330_reaches_only_a(self):
        pair = compare(*fixture(overrides=((FILL, 1320, 10),)), "base")
        match = pair.matches[-1]
        self.assertEqual(match.funded, "a-only")
        self.assertEqual(match.a.entry.ask, BASE + 1330)
        self.assertEqual(match.a.fills[0].price, BASE + 1340)
        self.assertEqual((match.f.signal.limit, match.f.reason), (BASE + 1320, "deadline"))
        self.assertEqual(pair.f_minus_a, (0, 0, F("-91.42")))

    def test_before_n_proof_f_can_fill_while_a_later_misses_its_narrower_gap(self):
        pair = compare(*fixture(overrides=((N + 60000, 1310, 10),)), "base")
        match = pair.matches[-1]
        self.assertEqual(match.funded, "f-only")
        self.assertEqual(match.f.entry.ask, BASE + 1320)
        self.assertLess(match.f.entry.order, match.a.path.n.order)
        self.assertEqual((match.a.signal.limit, match.a.reason), (BASE + 1310, "deadline"))

    def test_miss_before_publication_neither_fills_and_both_days_stay_in_pair(self):
        pair = compare(*fixture(overrides=((N + 500, 1320, 10),)), "base")
        self.assertEqual([m.funded for m in pair.matches], ["neither", "neither"])
        self.assertEqual(pair.matches[-1].f.reason, "missed-entry")
        self.assertEqual(pair.f_minus_a, (0, 0, 0))
        self.assertEqual((pair.f.state.cash, pair.a.state.cash), (10000, 10000))

    def test_rejected_pivot_keeps_observable_a_and_audit_of_wrong_body(self):
        k = 8 * 3600000 + 15 * 60000
        pair = compare(*fixture(overrides=((k, 1300, 10), (k + 180000, 1260, 10))), "base")
        match = pair.matches[-1]
        self.assertEqual(match.a.path.morning, match.f.path.morning)
        self.assertEqual((match.f.reason, match.funded), ("wrong-body", "a-only"))
        self.assertIsNone(match.f.path.breach)

    def test_account_input_boundaries(self):
        panel, tape = fixture()
        for context, policy in ((panel, "CL-C"), (hourly()[0], "ICT-F"), (panel, "ICT-A")):
            with self.assertRaisesRegex(InputError, "invalid-turn-plan"):
                Candidate(context, policy, "base")
        for events in ([], (), list(tape)):
            with self.assertRaisesRegex(InputError, "invalid-turn-tape"):
                run(panel, events, "ICT-F", "base")
        cell = Candidate(panel, "ICT-F", "base")
        cell.push(tape[0])
        with self.assertRaises(InputError):
            cell.finish()
        self.assertTrue(cell.halted)
        with self.assertRaisesRegex(InputError, "inactive-turn"):
            cell.push(tape[1])
