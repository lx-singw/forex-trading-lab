"""S20. Check paired evidence, raw inclusion and independent account paths."""

from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23.events import InputError, Watermark
from forex_demo_lab.program23.raid_review import compare, reconcile, run
from forex_demo_lab.program23.sizing import size

from .peer_tapes import fixture as pound, paired
from .raid_tapes import BASE, DAY, END, M, M5, fixture, midnight, two_days


def tied(study, tape, *, after=False):
    peer = pound(study, "tie")
    def key(source):
        return next(e.key for e in source if type(e) is Watermark
                    and e.until_ms == midnight() + END)

    pair = key(peer.tape), key(tape)
    return replace(peer, ties=(pair[::-1] if after else pair,))


@lru_cache(maxsize=2)
def common(short=False):
    study, tape = fixture(short=short)
    return compare(study, tape, "base", peer=pound(study, short=short))


class MatchedTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        common.cache_clear()

    def test_v02_raw_inclusion_identical_instructions_and_only_a0_on_weak_shift(self):
        for short in (False, True):
            group = common(short)
            a0, a, h = (b.outcomes[-1] for b in (group.a0, group.a, group.h))
            self.assertEqual((a.signal, a.published_ms), (h.signal, h.published_ms))
            self.assertEqual((a.signal, a.published_ms), (a0.signal, a0.published_ms))
            self.assertEqual(a.path.key, h.path.key)
            self.assertTrue(a.signal and a.entry)
            self.assertEqual(group.a_minus_a0, (0, 0, 0))
            self.assertEqual(group.h_minus_a, (0, 0, 0))

        # 79 rather than 80 points of body on the same first crossing.
        study, tape = fixture(overrides=((M, 1311, 10),))
        weak = compare(study, tape, "base", peer=pound(study), reverse=True)
        a0, a, h = (b.outcomes[-1] for b in (weak.a0, weak.a, weak.h))
        self.assertEqual(a0.path, a.path)
        self.assertEqual(a.path, h.path)
        self.assertEqual(a0.signal.limit, BASE + 1340)
        self.assertTrue(a0.entry)
        self.assertEqual((a.reason, h.reason), ("weak-body", "weak-body"))
        self.assertFalse(a.signal or h.signal or h.peer)
        self.assertEqual(weak.a_minus_a0[-1], -a0.net)

    def test_v03_stop_at_first_discrepancy_in_time_or_target(self):
        report = common()
        h = report.h
        original = h.outcomes[-1]
        wrong = replace(original.signal, target=original.signal.target + 1)
        for field, change in (
                ("published_ms", dict(published_ms=original.published_ms + 1, signal=wrong)),
                ("target", dict(signal=wrong)), ("ready_ms", dict(ready_ms=original.ready_ms - 1)),
                ("activation", dict(activation=original.entry))):
            altered = replace(h, outcomes=h.outcomes[:-1] + (replace(original, **change),))
            with self.assertRaisesRegex(InputError, f"A/H {DAY} {field}"):
                reconcile(report.a0, report.a, altered)
        with self.assertRaisesRegex(InputError, "incompatible-raid-books"):
            reconcile(report.a0, report.a, replace(h, peer_digest=""))
        missing = replace(report.a, outcomes=report.a.outcomes[:-1] + (
            replace(report.a.outcomes[-1], signal=None),))
        with self.assertRaisesRegex(InputError, "missing-parent"):
            reconcile(report.a0, missing, h)

    def test_h08_free_state_buy_and_sale_match_before_and_after_funding(self):
        for short in (False, True):
            report = common(short)
            a, h = report.a.outcomes[-1], report.h.outcomes[-1]
            self.assertIsNotNone(a.signal)
            self.assertEqual(a.signal, h.signal)
            self.assertEqual((a.entry, a.exit, a.terms, a.size, a.fills, a.gross, a.fees),
                             (h.entry, h.exit, h.terms, h.size, h.fills, h.gross, h.fees))
            self.assertEqual(report.a.state, report.h.state)

    def test_h08_actual_two_day_accounts_start_flat_with_different_capital(self):
        study, tape = two_days()
        peer = paired(study, tape)
        for profile, stop, loss, units, a_net, h_net, a_end, h_end in (
                ("base", 1177, "23.80", 20, "111.72", "117.60", "10087.92", "10117.60"),
                ("adverse", 1174, "24.64", 19, "111.15", "111.15", "10086.51", "10111.15")):
            result = compare(study, tape, profile, peer=peer, reverse=profile == "adverse")
            _, a1, a2 = result.a.outcomes
            _, h1, h2 = result.h.outcomes
            self.assertEqual((h1.peer.status, h2.peer.status), ("negative", "admit"))
            self.assertEqual((h1.peer.reference, h1.peer.later), (135300, 135300))
            self.assertEqual((h2.peer.reference, h2.peer.later), (135300, 135290))
            self.assertFalse(h1.signal or h1.entry)
            self.assertEqual((a1.size.steps, a1.fills[-1].price, a1.net), (14, BASE + stop, -F(loss)))
            self.assertEqual(a2.signal, h2.signal)
            self.assertEqual((a2.signal.limit, a2.terms.plan.stop, a2.signal.target),
                             (BASE + 1305, BASE + 1189, BASE + 1900))
            self.assertEqual((a2.path.plan.low, a2.path.plan.high, a2.path.plan.close),
                             (BASE + 1179, BASE + 1900, BASE + 1800))
            for item in (a1, a2, h2):
                self.assertFalse(item.before.occupied)
                self.assertEqual(item.path.strength.median, 40)
                self.assertEqual(item.ready_ms, item.path.n.end_ms + 3000)
                self.assertEqual(item.activation.source_ms, item.path.n.end_ms + 4000)
                self.assertEqual(item.entry.source_ms, item.path.n.end_ms + 120000)
                self.assertEqual(item.signal.expires_ms, item.path.n.end_ms + 4 * M5)
            self.assertEqual((a2.before.equity, h2.before.equity), (10000 - F(loss), 10000))
            self.assertEqual((a2.size.budget, h2.size.budget), ((10000 - F(loss)) / 400, 25))
            self.assertEqual((a2.size.steps, h2.size.steps), (19, units))
            self.assertEqual((a2.net, h2.net), (F(a_net), F(h_net)))
            self.assertEqual((result.a.state.cash, result.h.state.cash), (F(a_end), F(h_end)))
            self.assertEqual(result.h_minus_a, (0, 0, F(loss), F(h_net) - F(a_net)))
            self.assertEqual(result.a_minus_a0, (0, 0, 0, 0))

    def test_h08_minimum_size_boundary_is_only_an_arithmetic_witness(self):
        # No extra daily signal. The prospective target has exactly 2R room.
        entry, stop, target = BASE, BASE - 2486, BASE + 4972
        self.assertEqual(target - entry, 2 * (entry - stop))
        a, h = (size(balance, balance, entry, stop, "base") for balance in (F("9976.2"), 10000))
        self.assertEqual((a.reason, a.steps, a.budget), ("below-minimum", 0, F("24.9405")))
        self.assertEqual((h.reason, h.steps, h.risk), ("ok", 1, F("24.95")))

    def test_a_shared_stamp_requires_proven_order_in_each_direction(self):
        study, tape = fixture()
        for after in (False, True):
            feed = tied(study, tape, after=after)
            h = run(study, tape, "ICT-H", "base", peer=feed).outcomes[-1]
            self.assertEqual(h.peer.proof_ms, h.peer.cutoff_ms)
            self.assertEqual(h.peer.status, "late" if after else "admit")
            self.assertEqual(bool(h.entry), not after)
        with self.assertRaisesRegex(InputError, "contradictory-peer-order"):
            replace(feed, ties=feed.ties + (feed.ties[0][::-1],))

    def test_identical_primary_sequence_across_the_four_peer_histories(self):
        study, tape = fixture()
        original = common()
        for mode, status in (("timely", "admit"), ("absent", "unknown"),
                             ("late", "late"), ("contradictory", "negative")):
            report = original if mode == "timely" else compare(
                study, tape, "base", peer=pound(study, mode))
            self.assertTrue(original.a.rows == report.a.rows)
            self.assertTrue(original.a0.rows == report.a0.rows)
            self.assertEqual(report.a.source_digest, report.h.source_digest)
            h = report.h.outcomes[-1]
            self.assertEqual(h.peer.status, status)
            self.assertEqual(bool(h.signal), mode == "timely")
            self.assertEqual(report.h_minus_a, {
                "timely": (0, 0, 0), "absent": None,
                "late": (0, 0, -F("91.42")), "contradictory": (0, 0, -F("91.42"))
            }[mode])

    def test_incomplete_peer_suffix_blocks_the_panel_without_changing_an_earlier_fill(self):
        study, tape = fixture()
        feed = pound(study)
        shortened = replace(feed, tape=feed.tape[:-1])
        incomplete = run(study, tape, "ICT-H", "base", peer=shortened)
        self.assertTrue(incomplete.rows == common().h.rows)
        self.assertEqual(incomplete.coverage_issue, "incomplete-chart")
        self.assertFalse(incomplete.comparable)
        self.assertEqual(incomplete.outcomes[-1].peer.status, "admit")
