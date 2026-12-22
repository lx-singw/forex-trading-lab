"""S21. The intervening M5 candle and first return to its near edge."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import Watermark
from forex_demo_lab.program23.ict_breaker import Register
from forex_demo_lab.program23.raid_shift import Register as Raids
from forex_demo_lab.program23.simulation import Simulator

from .ict_tapes import fixture as day_tape
from .raid_tapes import BASE, DAY, END, FILL, M, M5, N, S, at, fixture, midnight


K = at(8, 15)
EXPIRY = N + 4 * M5


def check(*, source=None, execute=False, h4=False, edit=None, **options):
    """Replay F and A over one publication sequence. Only F can send offers here."""
    study, tape = source if source else fixture(**options)
    frames = ("D1", "H4", "M5") if h4 else ("D1", "M5")
    params = dict(sessions=study.sessions, frames=frames, known_ms=study.known_ms)
    chart = Chart(**params)
    f, a = Register(study), Raids(study)
    sim = Simulator("ICT-F", "base", partition=study.partition, **params) if execute else None
    events, other, bars, rows = [], [], {}, []
    for q in tape:
        event = edit(q) if edit else q
        pub = chart.push(event)
        bars.update(((b.frame, b.start_ms - midnight()), b) for b in pub.bars)
        paths = f.observe(pub)
        events.extend(paths)
        other.extend(a.observe(pub))
        if sim:
            proposals = tuple(s for p in paths if (s := p.proposal()))
            rows.append(sim.push(event, signals=proposals))
    chart.require_complete()
    f.require_complete()
    a.require_complete()
    if sim:
        sim.require_complete()
    closed = [e for e in events if e.terminal]
    if len(closed) != 2 or closed[-1] != events[-1] or closed[-1].plan.day != DAY:
        raise AssertionError("expected one terminal breaker decision per day")
    return events[-1], other[-1], bars, rows


class BreakerTests(unittest.TestCase):
    def test_f01_wrong_body_cannot_be_substituted_even_if_a_survives(self):
        for short in (False, True):
            edits = ((K, 1300, 10), (K + 180000, 1260, 10))
            f, a, bars, _ = check(short=short, overrides=edits)
            self.assertEqual(f.morning, a.morning)
            self.assertEqual(f.block, bars["M5", K])
            self.assertLess((f.block.close - f.block.open) * f.sign, 0)
            neighbor = bars["M5", K + 2 * M5]
            self.assertGreater((neighbor.close - neighbor.open) * f.sign, 0)
            self.assertEqual(f.reason, "wrong-body")
            self.assertIsNone(f.proposal())
            self.assertIsNotNone(a.proposal("ICT-A"))

    def test_f02_equal_far_edge_overlaps_j_despite_a_later_profitable_return(self):
        for short in (False, True):
            # Equal lows on K and its neighbor preserve a valid pivot high
            # instead of making K a dual extreme. Reverse both for the sale.
            edits = ((K + 120000, 1220, 10), (K + M5 + 120000, 1220, 10),
                     (FILL, 1310, 10))
            f, a, bars, rows = check(short=short, overrides=edits, execute=True)
            self.assertEqual(f.morning, a.morning)
            self.assertEqual(f.block.high if short else f.block.low, f.morning.j)
            self.assertEqual(f.reason, "overlap-j")
            self.assertIsNotNone(a.proposal("ICT-A"))
            retest = next(r.update.step.event for r in rows
                          if r.update.step.event.receipt_ms == midnight() + FILL)
            self.assertLessEqual(((retest.bid if short else retest.ask) - f.level) * f.sign, 0)
            self.assertEqual(bars["M5", END + 4 * M5].open, f.plan.target)
            self.assertFalse(any(r.fills or r.signals for r in rows))

    def test_f03_doji_older_k_and_dual_extreme_are_ineligible(self):
        f, _, _, _ = check(overrides=((K + 180000, 1260, 10),))
        self.assertEqual(f.block.open, f.block.close)
        self.assertEqual(f.reason, "doji-block")
        # The latest J is now 08:15. The older high at 08:10 cannot follow it.
        f, _, bars, _ = check(overrides=((K - M5 + 60000, 1330, 10), (K + 120000, 1221, 10)))
        self.assertEqual(f.morning.origin.center, bars["M5", K])
        self.assertEqual(bars["M5", K - M5].high, BASE + 1330)
        self.assertIsNone(f.block)
        self.assertEqual(f.reason, "missing-k")
        dual, _, _, _ = check(overrides=((K + 120000, 1220, 10),))
        self.assertIsNone(dual.block)
        self.assertEqual(dual.reason, "missing-k")

    def test_f04_modest_first_crossing_needs_neither_strength_nor_a_gap(self):
        edits = ((M, 1311, 10), (N + 60000, 1300, 10))
        f, a, _, rows = check(overrides=edits, execute=True)
        self.assertEqual((f.key, f.s, f.m), (a.key, a.s, a.m))
        self.assertEqual((f.strength.body, f.strength.reason), (79, "weak-body"))
        self.assertEqual(a.reason, "missing-gap")
        self.assertIsNone(a.proposal("ICT-A0"))
        self.assertEqual(f.window, (f.s, f.m))
        self.assertEqual(f.proposal().limit, BASE + 1320)
        entry, = (r for r in rows if r.update.entered)
        self.assertLess(entry.update.step.order, a.n.order)
        self.assertEqual(entry.update.protected, BASE + 1179)

    def test_f05_trading_at_k_inside_m_never_fills_the_order(self):
        for short in (False, True):
            f, _, _, rows = check(short=short, overrides=((M + 60000, 1320, 10),), execute=True)
            inside = next(r for r in rows if r.update.step.event.receipt_ms == midnight() + M + 60000)
            self.assertEqual(inside.update.step.event.bid, f.level)
            self.assertIsNone(inside.active)
            claim, = (r for r in rows if r.signals)
            self.assertEqual(claim.update.step.order, f.m.order)
            self.assertEqual(claim.active.ready_ms, midnight() + N + 3000)
            self.assertEqual(claim.active.signal.watch_ms, midnight() + N)
            self.assertFalse(any(r.fills for r in rows))
            expired, = (r for r in rows if "expire" in r.actions)
            self.assertEqual(expired.update.step.event.receipt_ms, midnight() + EXPIRY)

    def test_f06_pre_activation_visits_consume_the_only_attempt(self):
        for lag in (0, 500, 2000, 3000, 4000):
            changes = ((N + lag, 1320, 10), (FILL, 1310, 10))
            f, _, _, rows = check(overrides=changes, execute=True)
            self.assertIsNotNone(f.proposal())
            veto, = (r for r in rows if r.vetoes)
            self.assertEqual(veto.vetoes, ("missed-entry",))
            self.assertEqual(veto.update.step.event.receipt_ms, midnight() + N + max(1000, lag))
            self.assertEqual(sum(len(r.signals) for r in rows), 1)
            self.assertFalse(any(r.fills or r.update.state.reserved for r in rows))

    def test_f07_buy_and_sale_take_exact_k_and_protect_beyond_y(self):
        for short, bid, entry, stop, objective in ((False, 1310, 1320, 1179, 2000),
                                                   (True, 1320, 1680, 1831, 1010)):
            f, _, bars, rows = check(short=short, overrides=((FILL, bid, 10),), execute=True)
            block = f.block
            self.assertEqual(block, bars["M5", K])
            self.assertEqual((block.low - BASE, block.high - BASE),
                             (1680, 1750) if short else (1250, 1320))
            self.assertEqual(f.proposal().anchor, f.y)
            self.assertNotEqual(f.y, block.high if short else block.low)
            self.assertNotEqual(2 * f.level, block.low + block.high)
            self.assertEqual(f.proposal().expires_ms, midnight() + EXPIRY)
            reserve, = (r for r in rows if "reserve" in r.actions)
            self.assertEqual(reserve.update.step.event.receipt_ms, midnight() + N + 4000)
            filled, = (r for r in rows if r.update.entered)
            self.assertEqual(filled.update.step.event.receipt_ms, midnight() + FILL)
            self.assertEqual(filled.update.protected, BASE + stop)
            self.assertEqual([(v.kind, v.price - BASE) for r in rows for v in r.fills],
                             [("entry", entry), ("target", objective)])

    def test_f08_whole_h4_block_failure_cannot_supply_the_intervening_m5_swing(self):
        # The whole [1150,1380] area fails downward, as in the separate
        # Mayne C geometry. Its failure alone supplies none of J, K and S.
        earlier = ((at(0), 1320, 10), (at(1), 1380, 10), (at(2), 1150, 10),
                   (at(3), 1200, 10), (at(4), 1520, 10), (at(5), 1540, 10),
                   (at(6), 930, 10), (at(7), 980, 10), (at(9), 1150, 10))
        source = day_tape(short=False, reference=(2000, 800, 1000), quotes=earlier,
                          proofs=((at(8), 1000), (at(8, 30), 1000), (at(9, 5), 1000)))
        f, _, bars, _ = check(source=source, h4=True)
        old, failed = (bars["H4", at(t)] for t in (0, 4))
        self.assertEqual((old.low, old.high), (BASE + 1150, BASE + 1380))
        self.assertGreater(failed.open, old.high)
        self.assertLess(failed.close, old.low)
        self.assertEqual(f.plan.side, "sell")
        self.assertEqual(f.reason, "missing-j")
        self.assertFalse(f.block or f.s or f.proposal())

    def test_first_shift_deadlines_and_no_later_replacement(self):
        fourth, _, _, _ = check(shift=S + 4 * M5)
        self.assertEqual(fourth.m.start_ms, midnight() + S + 4 * M5)
        self.assertIsNotNone(fourth.proposal())
        fifth, _, _, _ = check(shift=S + 5 * M5)
        self.assertEqual(fifth.reason, "no-shift")
        late, _, _, _ = check(raid=at(10, 25), shift=at(10, 45))
        self.assertEqual(late.proposal().expires_ms, midnight() + at(11))
        too_late, _, _, _ = check(proofs=((N, 4 * M5),))
        self.assertEqual(too_late.reason, "late-publication")
        for offset, bid, reason in ((M, 1321, "opened-through"), (M + 1, 1180, "lost-y"),
                                    (M + 1, 2000, "target-spent"), (S + 1, 1320, "touched-k")):
            f, _, _, _ = check(overrides=((offset, bid, 10),))
            self.assertEqual(f.reason, reason)
            self.assertIsNone(f.proposal())

    def test_batched_m_and_n_preserve_m_watch_and_expiry(self):
        def defer(event):
            if type(event) is Watermark and event.until_ms == midnight() + N:
                return replace(event, until_ms=midnight() + M)
            return event

        f, a, _, rows = check(edit=defer, execute=True,
                              overrides=((N + 60000, 1310, 10),))
        self.assertEqual(f.m.order, a.n.order)
        self.assertIsNone(f.n)
        self.assertEqual(f.proposal().expires_ms, midnight() + EXPIRY)
        offer, = (r for r in rows if r.signals)
        self.assertEqual(offer.vetoes, ("missed-entry",))
        self.assertFalse(any(r.fills for r in rows))
