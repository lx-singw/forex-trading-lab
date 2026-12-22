"""S20. EURUSD-only formation. Every decision uses actual M5 publication evidence."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import InputError, Watermark
from forex_demo_lab.program23.ict_morning import strength
from forex_demo_lab.program23.raid_shift import POLICIES, Register
from forex_demo_lab.program23.simulation import Simulator

from .raid_tapes import BASE, DAY, END, M, M5, N, OPEN, S, at, fixture, midnight


def observe(*, hourly=False, edit=None, execute=False, **options):
    study, tape = fixture(**options)
    frames = ("D1", "H1", "M5") if hourly else ("D1", "M5")
    params = dict(sessions=study.sessions, frames=frames, known_ms=study.known_ms)
    chart = Chart(**params)
    register = Register(study)
    account = Simulator("ICT-A", "base", partition=study.partition, **params) if execute else None
    events, bars, actions = [], {}, []
    for event in tape:
        if edit:
            event = edit(event)
        pub = chart.push(event)
        bars.update(((b.frame, b.start_ms - midnight()), b) for b in pub.bars)
        changes = register.observe(pub)
        events.extend(changes)
        if account:
            signals = tuple(s for p in changes if (s := p.proposal("ICT-A")))
            actions.append(account.push(event, signals=signals))
    chart.require_complete()
    register.require_complete()
    if account:
        account.require_complete()
    return tuple(events), bars, tuple(actions)


def last(**options):
    return observe(**options)[0][-1]


class RaidTests(unittest.TestCase):
    def rejected(self, path, reason):
        self.assertTrue(path.terminal)
        self.assertEqual(path.reason, reason)
        for policy in POLICIES:
            self.assertIsNone(path.proposal(policy))

    def test_a01_contact_with_a_higher_gap_cannot_replace_a_strict_raid(self):
        # P at 02:00, rising M at 03:00, N at 04:00. The 08:35 bid touches
        # this H1 area and equals J. A later move above K ends the route.
        area = ((at(2), 1170, 10), (at(3), 1190, 10), (at(3, 45), 1270, 10),
                (at(4), 1220, 10), (at(4, 30), 1400, 10))
        ties = tuple((S + t, 1220, 10) for t in (5000, 10000, 13000, 30000))
        events, bars, _ = observe(hourly=True, overrides=area + ties + ((M + 30000, 1221, 10),))
        p, m, n = (bars["H1", at(h)] for h in (2, 3, 4))
        self.assertGreater(m.close, m.open)
        self.assertLess(p.high, n.low)
        self.assertTrue(n.known_before(midnight() + OPEN))
        self.assertEqual(n.low, bars["M5", S].low)
        self.assertEqual(events[-1].morning.j, n.low)
        self.assertIsNone(events[-1].breach)
        self.rejected(events[-1], "prior-k-break")

    def test_a02_outside_close_after_the_raid_still_allows_the_later_shift(self):
        for short in (False, True):
            events, bars, _ = observe(short=short, overrides=((S + 240000, 1219, 10),))
            stages = [e.stage for e in events[1:]]
            self.assertEqual(stages, ["plan", "map", "raid", "shift", "signal"])
            path = events[-1]
            self.assertEqual(path.breach.source_ms, midnight() + S + 5000)
            self.assertLess((path.s.close - path.morning.j) * path.sign, 0)
            self.assertEqual(path.window, tuple(bars["M5", t] for t in (S, M, N)))
            self.assertEqual(path.area.bars, path.window)
            self.assertEqual(path.strength.median, 40)
            self.assertEqual(path.strength.body, 150)
            self.assertEqual(path.y, BASE + (1820 if short else 1180))
            self.assertIsNotNone(path.proposal("ICT-A"))

    def test_a03_k_touch_anywhere_in_s_and_strict_prior_k_break(self):
        for short in (False, True):
            for t in (S + 1, S + 120000):
                path = last(short=short, overrides=((t, 1320, 10),))
                self.rejected(path, "touched-k")
                self.assertEqual(path.witness.source_ms, midnight() + t)
            before = S - 1
            self.rejected(last(short=short, overrides=((before, 1321, 10),)), "prior-k-break")
            allowed = last(short=short, overrides=((before, 1320, 10),))
            self.assertIsNotNone(allowed.proposal("ICT-A"))

    def test_a04_first_weak_shift_consumes_a_and_h_but_a0_uses_that_shift(self):
        # The second close above K has a strong body and closes in the top
        # quarter. It must remain N, never become a replacement M.
        for short in (False, True):
            events, bars, _ = observe(short=short, overrides=((M, 1311, 10), (N, 1320, 10)))
            path = events[-1]
            self.assertEqual(path.m, bars["M5", M])
            self.assertEqual(path.strength.reason, "weak-body")
            self.assertEqual(path.strength.body, 79)
            self.assertEqual(path.n, bars["M5", N])
            second = strength((*path.strength.history, path.m, path.n), path.plan.side)
            self.assertEqual((second.reason, second.body), ("", 80))
            self.assertIsNone(path.proposal("ICT-A"))
            self.assertIsNone(path.proposal("ICT-H"))
            a0 = path.proposal("ICT-A0")
            self.assertEqual(a0.watch_ms, midnight() + END)
            self.assertEqual(a0.limit, BASE + (1680 if short else 1320))
            self.assertEqual(sum(bool(e.proposal("ICT-A0")) for e in events), 1)

    def test_a05_fourth_close_allowed_but_never_the_fifth(self):
        for short in (False, True):
            # An earlier wick through K and closing equality do not count.
            edits = ((S + M5 + 1, 1330, 10), (S + M5 + 60000, 1320, 10))
            allowed = last(short=short, shift=S + 4 * M5, overrides=edits)
            self.assertEqual(len(allowed.window), 6)
            self.assertEqual(allowed.area.bars, allowed.window[-3:])
            self.assertEqual(allowed.m.start_ms, midnight() + S + 4 * M5)
            self.assertIsNotNone(allowed.proposal("ICT-A"))
            fifth = last(short=short, shift=S + 5 * M5, overrides=edits)
            self.rejected(fifth, "no-shift")
            self.assertEqual(len(fifth.window), 5)
            self.assertIsNone(fifth.m)

    def test_a06_gap_required_on_the_immediate_successor_and_n_must_close_through_k(self):
        replacement = tuple((END + t, 1450, 10) for t in (0, 3000, 4000, 60000, 120000))
        edits = ((N + 60000, 1300, 10),) + replacement
        events, bars, _ = observe(overrides=edits)
        path = events[-1]
        self.assertEqual(path.s.high, path.n.low)
        self.assertGreater(path.n.close, path.n.open)
        self.assertGreater(bars["M5", END].low, path.m.high)
        self.rejected(path, "missing-gap")
        tied = last(overrides=((N + 240000, 1320, 10),))
        self.assertEqual(tied.area.near, tied.morning.k)
        self.rejected(tied, "failed-n-close")
        small = last(overrides=((N + 60000, 1301, 10),))
        self.assertEqual(small.area.near - small.area.far, 1)
        self.assertIsNotNone(small.proposal("ICT-A"))

    def test_a07_exact_y_retest_and_spent_t_retire_for_distinct_reasons(self):
        for short in (False, True):
            for t, bid, reason in ((M, 1180, "lost-y"), (N + 1, 1179, "lost-y"),
                                   (M + 2, 2000, "target-spent"), (N + 2, 2000, "target-spent")):
                path = last(short=short, overrides=((t, bid, 10),))
                self.rejected(path, reason)
                self.assertEqual(path.witness.source_ms, midnight() + t)

        # After N ends the S08 retrospective price check covers the interval
        # before publication. It keeps the raw signal, without a reservation.
        edits = ((END + 1, 2000, 10), (END + 2, 1400, 10))
        events, _, rows = observe(execute=True, overrides=edits)
        result, = (row for row in rows if row.signals)
        self.assertEqual(result.signals, (events[-1].proposal("ICT-A"),))
        self.assertEqual(result.vetoes, ("target-spent",))
        self.assertFalse(any(row.fills or row.active for row in rows))

    def test_a08_near_edge_only_after_n_and_no_execution_inside_formation(self):
        events, _, rows = observe(execute=True)
        day = events[-1]
        self.assertEqual((day.area.far, day.area.near), (BASE + 1300, BASE + 1340))
        self.assertEqual(day.n.published_ms, midnight() + END + 1000)
        signal = day.proposal("ICT-A")
        self.assertEqual(signal.limit, BASE + 1340)
        self.assertNotEqual(signal.limit, (day.area.far + day.area.near) // 2)
        self.assertEqual(signal.expires_ms, midnight() + END + 4 * M5)
        self.assertFalse(any(r.active or r.fills or r.signals for r in rows[:day.n.order - 1]))
        self.assertEqual(rows[day.n.order - 1].signals, (signal,))
        entry, = (r for r in rows if r.update.entered)
        self.assertGreater(entry.update.step.order, day.n.order)
        self.assertEqual(entry.update.step.event.ask, signal.limit)

    def test_first_crossing_open_and_strength_bounds(self):
        invalid = last(overrides=((M, 1321, 10),))
        self.rejected(invalid, "opened-through")
        # With a 200-point range a close exactly 50 off the high passes.
        for close, reason in ((1360, ""), (1359, "weak-close")):
            item = last(overrides=((M + 240000, close, 10),))
            self.assertEqual(item.strength.reason, reason)
            self.assertEqual(bool(item.proposal("ICT-A")), not reason)
            self.assertIsNotNone(item.proposal("ICT-A0"))
        flat = ((S - 2 * M5 + 180000, 1260, 10), (S - M5 + 180000, 1300, 10),
                (S + 240000, 1260, 10))
        later = tuple((S + i * M5 + 60000, 1260, 10) for i in range(1, 4))
        zero = last(shift=S + 4 * M5, overrides=flat + later)
        self.assertEqual(zero.strength.reason, "zero-median")
        self.assertIsNone(zero.proposal("ICT-A"))
        self.assertIsNotNone(zero.proposal("ICT-A0"))

    def test_raid_window_and_signal_publication_have_distinct_cutoffs(self):
        first = last(raid=OPEN, shift=OPEN + M5)
        self.assertEqual(first.s.start_ms, midnight() + OPEN)
        late = at(10, 25)
        capped = last(raid=late, shift=late + 4 * M5)
        self.assertEqual(capped.n.end_ms, midnight() + at(10, 55))
        self.assertEqual(capped.proposal("ICT-A").expires_ms, midnight() + at(11))
        self.rejected(last(raid=late + M5, shift=late + 2 * M5), "no-raid")
        self.rejected(last(delay=4 * M5), "late-publication")

    def test_batched_evidence_preserves_s_m_n_and_the_last_pre_open_quote(self):
        def defer(event):
            if type(event) is Watermark and midnight() + S < event.until_ms < midnight() + END:
                return replace(event, until_ms=midnight() + S)
            return event

        events, _, _ = observe(edit=defer)
        path = events[-1]
        self.assertEqual({bar.order for bar in path.window}, {path.n.order})
        self.assertEqual(path.breach.source_ms, midnight() + S + 5000)
        self.assertEqual(path.morning.last.source_ms, midnight() + OPEN - 120000)
        self.assertIsNotNone(path.proposal("ICT-A"))
        # Y is unknown before S publishes. Its exact retest in M still counts.
        self.rejected(last(edit=defer, overrides=((M + 1, 1180, 10),)), "lost-y")

    def test_per_date_exclusions_and_unpublished_map_integrity(self):
        events, _, _ = observe()
        closed = [r for r in events if r.terminal]
        self.assertEqual(len(closed), 2)
        self.rejected(closed[0], "weekday")
        self.assertEqual(closed[1].number, DAY.toordinal())
        self.assertEqual(len({r.key for r in events if r.breach}), 1)
        self.rejected(last(overrides=((OPEN - 1, 1219, 10),)), "broken-j")
        self.rejected(last(proofs=((OPEN - M5, M5),)), "missing-k")
        self.rejected(last(overrides=((at(-8) + 1, 2000, 10),)), "target-spent")
        with self.assertRaisesRegex(InputError, "invalid-raid-policy"):
            closed[-1].proposal("ICT-B")
