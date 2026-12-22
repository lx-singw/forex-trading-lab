"""S27. End-to-end source checks on invented parents, fills and repeat observations."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import breaker_review, cl_ledger, fourth_review, ie_review, jea_pair
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.opportunities import Settlement, compare

from . import breaker_tapes, cameron_tapes, cl_tapes, confirm_tapes, ie_tapes, london_tapes
from . import test_s14_accounts as h4
from . import test_s21_split as h1


def chapter(*values):
    """The chapter gives net cash for fills and an explicit reason for every skip."""
    return tuple(Settlement(str(i), value, False, F()) if isinstance(value, str)
                 else Settlement(str(i), "closed", True, F(value))
                 for i, value in enumerate(values, 1))


def settled(key, outcome):
    if bool(outcome.entry) != bool(outcome.exit):
        raise AssertionError("open position")
    return Settlement(key, outcome.reason, outcome.entry is not None, outcome.net)


def episodes(views):
    """Group repeated labels using observed parent and position links, retaining provenance."""
    observations, positions = {}, {}
    for label, book, origin, event, outcome in views:
        source = book.source_digest
        episode = source, origin
        position = source, book.profile, book.policy, outcome.entry.key
        posting = episode, outcome.exit.key, outcome.net
        if positions.setdefault(position, posting) != posting:
            raise ValueError("conflicting position")
        observations.setdefault(episode, set()).add((label, event.key, position))
    return observations, positions


class FunnelTests(unittest.TestCase):
    def check_limits(self, rows, expected):
        """Audit every transition through reserved quantity by origin independently."""
        opened, released = {}, {}
        for row in rows:
            r = row.execution
            before, after = r.before.reserved, row.update.state.reserved
            if before == after:
                continue
            if after:
                self.assertFalse(before)
                key = r.active.signal.origin
                self.assertNotIn(key, opened)
                opened[key] = r.active.signal
            else:
                key = r.prior.signal.origin
                self.assertEqual(r.prior.signal, opened[key])
                self.assertNotIn(key, released)
                if row.update.entered:
                    self.assertEqual(row.update.entered, before)
                    released[key] = "fill"
                else:
                    self.assertTrue(r.vetoes)
                    released[key] = "expiry" if "expire" in r.actions else "cancel"
        self.assertEqual(opened.keys(), released.keys())
        self.assertEqual(tuple(released.values()), expected)

    def test_cl_v04(self):
        self.addCleanup(h4.prefix.cache_clear)
        self.addCleanup(h1.prefix.cache_clear)
        # Each scenario has its own input digest. Varying a suffix never adds
        # another independent observation of the original H4 impulse.
        c = cl_tapes.C
        common = set()
        for branch, outcome, changes, choice, reason, end in (
                ("CL-A", "target", (), "CL-A", "target", ("fill",)),
                ("CL-B", "miss", (), "CL-B", "deadline", ("expiry",)),
                ("CL-A", "miss", ((c + 3000, 1450, 10),), "CL-A", "target-spent", ("cancel",)),
                ("CL-B", "target", ((c + 2101, 1140, 16),), "CL-B", "spread", ()),
                ("CL-A", "reject", (), "neither", "no-block", ())):
            with self.subTest(route=choice, reason=reason):
                report = cl_ledger.pair(*(h4.account(p, branch=branch, outcome=outcome,
                                                    overrides=changes) for p in ("CL-A", "CL-B")))
                self.assertEqual(dict(report.counts), {p: int(p == choice)
                                                       for p in ("CL-A", "CL-B", "neither")})
                for book in (report.a, report.b):
                    events = [e for r in book.rows for e in r.events]
                    arm, = [e for e in events if e.stage == "arm"]
                    decision, = [e for e in events if e.stage == "decision"]
                    common.add(arm.parent.key)
                    item, = book.outcomes
                    self.assertEqual(arm.parent.key, decision.parent.key)
                    self.assertEqual(item.decision, decision)
                    self.assertEqual(decision.choice, choice)
                    other = choice != "neither" and book.policy != choice
                    self.assertEqual(item.reason, "other-branch" if other else reason)
                    self.check_limits(book.rows, () if other else end)
                    self.assertEqual(book.state.cash - 10000, item.net)
        self.assertEqual(len(common), 1)

        # CL-C belongs to the hourly ledger. A failed J reclaim is an excursion
        # even though it never becomes an order.
        for outcome, changes, stages, end in (
                ("quiet", ((cameron_tapes.T + 30000, 1008, 10),), ("spent",), ()),
                ("target", (), ("sweep",), ("fill",)),
                ("miss", (), ("sweep",), ("expiry",))):
            engine, rows = h1.account(short=False, outcome=outcome, overrides=changes)
            events = [e for r in rows for e in r.events]
            self.assertEqual(len({e.key for e in events}), 1)
            excursions = [e for e in events if e.stage in ("spent", "sweep")]
            self.assertEqual(tuple(e.stage for e in excursions), stages)
            self.assertEqual(sum(e.reason == "spent-j" for e in excursions), int(not end))
            self.check_limits(rows, end)
            self.assertEqual(engine.state.cash - 10000, F("59.18") if outcome == "target" else 0)

    def test_jea_v03(self):
        a = chapter(-20, 50, 10, "no-visit")
        b = chapter("no-confirmation", "no-retest", 20, "no-visit")
        pair = compare(a, reversed(b))
        self.assertEqual(pair.contributions, (20, -50, 10, 0))
        self.assertEqual((pair.left.net, pair.right.net, pair.joint_difference), (40, 20, 10))
        self.assertEqual((pair.left.per_parent, pair.right.per_parent), (10, 5))
        self.assertEqual((pair.left.per_fill, pair.right.per_fill), (F(40, 3), 20))
        self.assertEqual(pair.counts, {"both": 1, "left-only": 2, "right-only": 0, "neither": 1})
        self.assertEqual(pair.overlap, F(1, 3))

        study = jea_pair.compare(*confirm_tapes.fixture(), "base")
        actual = compare((settled(p.origin.parent.zone.key, p.a) for p in study.pairs),
                         (settled(p.origin.parent.zone.key, p.b) for p in study.pairs))
        self.assertEqual(actual.contributions, (F("39.97"),))
        self.assertEqual(sum(actual.contributions), sum(study.daily))

    def test_ie_v04(self):
        a = chapter(3, -1, 6, -1, 3)
        b = chapter(3, "no-defense", "no-defense", -1, 3)
        c = chapter(5, -1, "early-turn", "revisited-block", "delay")
        ab, ac = compare(a, b), compare(a, c)
        self.assertEqual((ab.left.net, ab.right.net, ac.right.net), (10, 5, 4))
        self.assertEqual((ab.left.win_fraction, ab.right.win_fraction), (F(3, 5), F(2, 3)))
        self.assertEqual(ab.contributions, (0, 1, -6, 0, 0))
        self.assertEqual(ac.contributions, (2, 0, -6, 1, -3))
        self.assertEqual((ac.counts["both"], ac.joint_difference, sum(ac.contributions)), (2, 2, -6))

    def test_ie_v05(self):
        study = ie_review.compare(*ie_tapes.fixture(compact=True), "base")
        views = []
        for book in study.books:
            item, = [o for o in book.outcomes if not o.path.parent.reason]
            views.append((book.policy, book, item.path.key, item.trigger, item))
        _, book, origin, event, item = views[-1]
        replay = "interview", book, origin, event, item
        observations, positions = episodes([*views, replay, replay])
        self.assertEqual(len(observations), 1)
        links, = observations.values()
        self.assertEqual(len(links), 5)
        self.assertEqual(len({event for _, event, _ in links}), 2)  # U and W
        self.assertEqual(len(positions), 4)
        by_account = {p[2]: posting[-1] for p, posting in positions.items()}
        self.assertEqual(by_account, {b.policy: b.state.cash - 10000 for b in study.books})
        for right, delta in (("IE-B", 0), ("IE-C", F("132.50"))):
            result = study.pair("IE-A", right)
            pair = compare((settled(m.left.path.key, m.left) for m in result.matches),
                           (settled(m.right.path.key, m.right) for m in result.matches))
            self.assertEqual((pair.joint_difference, sum(result.daily)), (delta, delta))
        with self.assertRaisesRegex(ValueError, "conflicting position"):
            episodes([*views, ("changed", book, origin, event, replace(item, fees=0))])

    def test_tm_v06(self):
        e0 = chapter(-1, 4, 3, -1, "spread")
        e = chapter("avoided-loss", 2, "target-spent", -1, 2)
        pair = compare(e0, e)
        self.assertEqual(pair.contributions, (1, -2, -3, 0, 2))
        self.assertEqual((pair.left.net, pair.right.net, sum(pair.contributions)), (5, 3, -2))
        self.assertEqual((pair.left.win_fraction, pair.right.win_fraction), (F(1, 2), F(2, 3)))
        self.assertEqual(pair.counts, {"both": 2, "left-only": 2, "right-only": 1, "neither": 0})

        result = fourth_review.compare(*london_tapes.fixture(history=20), "base")
        actual = compare((settled(m.reclaim.path.key, m.reclaim) for m in result.matches),
                         (settled(m.turn.path.key, m.turn) for m in result.matches))
        self.assertEqual(actual.contributions, (F("-42.10"),))
        self.assertEqual(sum(actual.contributions), sum(result.daily_difference))

    def test_tm_v07(self):
        study = breaker_review.compare(*breaker_tapes.fixture(proof=1000), "base")
        match, = study.matches
        event = match.origin.contact
        # A and E are extra labels on the example, with no new funded entry.
        views = [(label, study.b, match.origin.key, event, match.b)
                 for label in ("TM-A", "TM-B", "TM-D", "TM-E")]
        observations, positions = episodes(views)
        self.assertEqual(len(observations), 1)
        links, = observations.values()
        self.assertEqual({label for label, _, _ in links}, {"TM-A", "TM-B", "TM-D", "TM-E"})
        self.assertEqual({key for _, key, _ in links}, {event.key})
        self.assertEqual(len(positions), 1)
        position, = positions
        self.assertEqual(position[-1], match.b.entry.key)
        self.assertEqual(positions[position][1:], (match.b.exit.key, F("69.29")))

        # A real second account on this invented move keeps its own cash.
        d = ("TM-D", study.d, match.d.chart.origin.key, event, match.d)
        observations, positions = episodes([*views, d, d])
        self.assertEqual((len(observations), len(positions)), (1, 2))
        self.assertEqual({p[2]: v[-1] for p, v in positions.items()},
                         {"TM-B": F("69.29"), "TM-D": F("97.41")})
        self.assertEqual(study.b.state.cash - study.d.state.cash, sum(study.b_minus_d))

    def test_unknown_missing_repeated_and_zero(self):
        one = chapter(0)
        flat = chapter("no-contact")
        pair = compare(one, flat)
        self.assertEqual(pair.counts["left-only"], 1)
        self.assertEqual((pair.left.win_fraction, pair.right.win_fraction), (0, None))
        self.assertIsNone(compare(flat, flat).overlap)
        self.assertIsNone(compare((), ()).left.per_parent)
        for left in ((), one + one):
            with self.assertRaises(InputError):
                compare(left, one)
        for invalid in (None, 1.0, F(1)):
            with self.assertRaises(InputError):
                Settlement("1", "absent", False, invalid)
