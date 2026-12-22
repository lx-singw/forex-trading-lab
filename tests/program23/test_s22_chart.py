"""S22. Freeze the M15 breaker before contact and measure depth at the sweep."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import InputError, Watermark
from forex_demo_lab.program23.mayne_breaker import Breaker, Register, depth, in_band
from forex_demo_lab.program23.simulation import Simulator

from .mayne_tapes import BASE, END, HOUR, J, M5, M15, V, fixture


K = V - 3 * M15
Y = V + 2 * M5 + 10000
POLICIES = ("TM-B", "TM-B50")


def observe(edits=(), *, short=False, extra_proofs=(), suppress=(), execute=False):
    """Read the original sequence with explicit changes to bids or finality."""
    panel, tape = fixture(proof=1000, outcome="miss", short=short,
                          overrides=tuple((stamp, bid, 10) for stamp, bid in edits))
    if extra_proofs or suppress:
        events = [q for q in tape if type(q) is not Watermark or q.until_ms not in suppress]
        events.extend(Watermark(seq=1, order=1, receipt_ms=end + 1000, until_ms=end)
                      for end in extra_proofs)
        ordered = sorted(events, key=lambda q: q.receipt_ms)
        tape = tuple(replace(q, seq=i, order=i) for i, q in enumerate(ordered, 1))
    params = dict(sessions=panel.sessions, frames=("H4", "M15", "M5"), known_ms=panel.known_ms)
    chart, detector = Chart(**params), Register(panel)
    sim = Simulator("TM-B", "base", partition=panel.partition, **params) if execute else None
    paths, bars, rows = [], {}, []
    for q in tape:
        pub = chart.push(q)
        bars.update((b.start_ms, b) for b in pub.bars if b.frame == "M15")
        changes = tuple(p for p in detector.observe(pub) if isinstance(p, Breaker))
        paths.extend(p for p in changes if p.origin.j.start_ms == J)
        if sim:
            offered = tuple(s for p in changes if (s := p.proposal("TM-B")))
            rows.append(sim.push(q, signals=offered))
    chart.require_complete()
    detector.require_complete()
    if sim:
        sim.require_complete()
    return paths, bars, rows


def decision(*args, **kwargs):
    paths, _, _ = observe(*args, **kwargs)
    terminal, = (p for p in paths if p.terminal)
    if terminal != paths[-1]:
        raise AssertionError("reopened a terminal chart decision")
    return terminal


class BreakerTests(unittest.TestCase):
    def rejected(self, item, reason):
        self.assertEqual(item.reason, reason)
        for policy in POLICIES:
            self.assertIsNone(item.proposal(policy))

    def test_b01_sweep_depth_and_later_breaker_price_are_distinct(self):
        for short in (False, True):
            paths, bars, _ = observe(short=short)
            o = paths[-1].origin
            self.assertEqual(o.contact.source_ms, V + 10000)
            self.assertEqual((o.r.level - BASE, o.target - BASE),
                             (2000, 1000) if short else (1000, 2000))
            self.assertEqual((paths[0].l - BASE, paths[0].k - BASE),
                             (1600, 1540) if short else (1400, 1460))
            self.assertIsNone(paths[0].y)
            sweep, = (p for p in paths if p.s and not p.m)
            self.assertEqual(sweep.s, bars[V])
            self.assertEqual(sweep.s.published_ms, V + M15 + 1000)
            self.assertEqual(sweep.y, BASE + (1710 if short else 1290))
            self.assertTrue(sweep.narrow)
            self.assertEqual(sweep.depth, F(71, 100))
            self.assertTrue(all(p.proposal(policy) is None for p in paths[:-1] for policy in POLICIES))
            result = paths[-1]
            self.assertEqual(result.m, bars[V + M15])
            self.assertEqual(result.m.published_ms, END + 1000)
            self.assertEqual((result.k, result.y, result.depth), (sweep.k, sweep.y, sweep.depth))
            a, b = (result.proposal(policy) for policy in POLICIES)
            self.assertEqual(a, b)
            self.assertEqual((a.limit, a.anchor, a.target), (sweep.k, sweep.y, o.target))
            self.assertEqual((a.frame, a.watch_ms, a.expires_ms), ("M15", END, END + 4 * M15))
            self.assertEqual(depth(o.r.level, o.target, a.limit), F(54, 100))
            self.assertFalse(in_band(depth(o.r.level, o.target, a.limit)))

    def test_b02_inclusive_deep_boundary_and_one_point_deeper_on_either_side(self):
        for short in (False, True):
            exact, deeper = (decision(((Y, y),), short=short) for y in (1214, 1213))
            self.assertEqual((exact.depth, deeper.depth), (F(786, 1000), F(787, 1000)))
            self.assertEqual(exact.origin, deeper.origin)
            self.assertTrue(exact.narrow and not deeper.narrow)
            self.assertEqual(exact.proposal("TM-B"), exact.proposal("TM-B50"))
            self.assertIsNone(deeper.proposal("TM-B"))
            self.assertEqual(deeper.rejection("TM-B"), "depth")
            self.assertEqual(deeper.proposal("TM-B50").limit, exact.proposal("TM-B").limit)
            self.assertEqual(deeper.proposal("TM-B50").anchor, deeper.y)

    def test_b03_shallow_boundary_cannot_rescue_a_missed_block(self):
        edits = []
        for i, candle in enumerate(((1425, 1401, 1430, 1402), (1402, 1391, 1404, 1394),
                                    (1394, 1382, 1398, 1390), (1390, 1385, 1410, 1400),
                                    (1400, 1395, 1530, 1500))):
            edits.extend((V + i * M5 + j * 10000, bid) for j, bid in enumerate(candle))
        for short in (False, True):
            paths, bars, _ = observe(edits, short=short)
            x = bars[V].high if short else bars[V].low
            self.assertEqual(x - BASE, 1618 if short else 1382)
            ratio = depth(BASE + (2000 if short else 1000), BASE + (1000 if short else 2000), x)
            self.assertEqual(ratio, F(618, 1000))
            self.assertTrue(in_band(ratio))
            self.assertFalse(paths)
            # Widen only the H4 block by two ticks to make contact possible.
            wider = [(J - 3 * HOUR + i * M5, 1382) for i in range(12)]
            visit = decision(edits + wider, short=short)
            self.assertEqual((visit.origin.near, visit.y, visit.depth), (x, x, ratio))
            self.assertIsNotNone(visit.proposal("TM-B"))

    def test_b04_an_intervening_same_color_candle_disqualifies_the_original_k(self):
        for short in (False, True):
            item = decision(((V - M5 + 30000, 1440),), short=short)
            self.rejected(item, "superseded-k")
            self.assertEqual(item.k, BASE + (1540 if short else 1460))
            neutral = decision(((V - M5 + 30000, 1435),), short=short)
            self.assertEqual(neutral.proposal("TM-B").limit, item.k)
            for close in (1420, 1419):
                self.rejected(decision(((K + 2 * M5 + 30000, close),), short=short), "wrong-k")

    def test_b05_l_spent_before_s_cannot_be_recycled(self):
        for bid in (1399, 1400):
            self.rejected(decision(((V - M5 + 10000, bid),)), "prior-l")
        # The same penetration inside S before contact is legitimate.
        item = decision(((V + 5000, 1399),))
        self.assertEqual(item.origin.contact.source_ms, V + 10000)
        self.assertEqual(item.l, BASE + 1400)
        self.assertIsNotNone(item.proposal("TM-B"))

    def test_b06_wick_and_exact_close_do_not_establish_the_push(self):
        for short in (False, True):
            for close in (1410, 1400):
                item = decision(((V + 2 * M5 + 30000, close),), short=short)
                self.rejected(item, "wick-only")
                self.assertEqual(item.s.close, BASE + (3000 - close if short else close))
                self.assertEqual(item.s.high if short else item.s.low,
                                 BASE + (1710 if short else 1290))

    def test_b07_fourth_close_through_k_counts_but_a_fifth_does_not(self):
        for n in (4, 5):
            # Candle one already wicked to 1540. End each of the earlier
            # candles at K, then move the first strictly higher close.
            edits = [(END - M5 + 30000, 1460)]
            edits.extend((END + i * M15 - M5, 1460 if i < n - 1 else 1461)
                         for i in range(1, n))
            paths, bars, _ = observe(edits, extra_proofs=(END + 3 * M15, END + 4 * M15))
            first = bars[V + M15]
            self.assertEqual((first.high, first.close), (BASE + 1540, BASE + 1460))
            terminal, = (p for p in paths if p.terminal)
            self.assertEqual(bars[V + n * M15].close, BASE + 1461)
            if n == 4:
                self.assertEqual(terminal.m, bars[V + 4 * M15])
                self.assertEqual(terminal.proposal("TM-B").watch_ms, END + 3 * M15)
            else:
                self.rejected(terminal, "break-expired")

    def test_b08_losing_y_or_t_invalidates_without_moving_protection(self):
        for bid, reason in ((1290, "lost-y"), (2000, "target-spent")):
            item = decision(((V + M15 + 10000, bid),))
            self.rejected(item, reason)
            self.assertEqual(item.y, BASE + 1290)
        for bid, veto in ((1290, "missed-entry"), (2000, "target-spent")):
            paths, _, rows = observe(((END + 2000, bid),), execute=True)
            signal, = (s for row in rows for s in row.signals)
            self.assertEqual(signal, paths[-1].proposal("TM-B50"))
            self.assertEqual(signal.anchor, BASE + 1290)
            self.assertEqual([v for row in rows for v in row.vetoes], [veto])
            self.assertFalse(any(row.fills or row.update.state.reserved for row in rows))

    def test_vary_k_with_the_sweep_and_range_fixed(self):
        first = decision()
        second = decision(((K + 2 * M5 + 20000, 1470),))
        self.assertEqual((first.origin, first.y, first.depth),
                         (second.origin, second.y, second.depth))
        for policy in POLICIES:
            self.assertEqual((first.proposal(policy).limit, second.proposal(policy).limit),
                             (BASE + 1460, BASE + 1470))

    def test_unrounded_band_on_a_non_integral_grid(self):
        self.assertFalse(in_band(depth(1000, 2001, 1214)))
        self.assertTrue(in_band(depth(1000, 2001, 1215)))
        self.assertFalse(in_band(depth(1000, 2001, 1383)))
        self.assertTrue(in_band(depth(1000, 2001, 1382)))
        with self.assertRaisesRegex(InputError, "empty-mayne-range"):
            depth(1000, 1000, 1000)
        with self.assertRaisesRegex(InputError, "inexact-mayne-depth"):
            in_band(0.71)

    def test_right_neighbor_published_after_s_opens_is_too_late_even_before_contact(self):
        # Delay confirmation of K through the 09:15:01 watermark. The first
        # return at 09:15:10 may only use the earlier down candle at 1530.
        item = decision(suppress=(V - M15, V - 2 * M5, V - M5))
        self.assertEqual(item.origin.contact.source_ms, V + 10000)
        self.assertEqual(item.k, BASE + 1530)
        self.rejected(item, "wrong-k")
        # A prior bullish close proved with S can still veto the chosen K.
        late = decision(((V - M5 + 30000, 1440),), suppress=(V, V + M5, V + 2 * M5))
        self.assertEqual(late.k, BASE + 1460)
        self.rejected(late, "superseded-k")

    def test_s_open_and_k_touch_are_strict(self):
        for short in (False, True):
            self.rejected(decision(((V, 1400),), short=short), "open-l")
            self.rejected(decision(((V + 20000, 1460),), short=short), "touched-k")
