"""S14 context witnesses. Start with the published H4 and M15 hand chart."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23 import InputError, Quote
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.cl_context import advance, adverse, contact, intact, parent
from forex_demo_lab.program23.cl_leg import gaps, spent
from forex_demo_lab.program23.pivots import pivot_checks

from .cl_tapes import BASE, C, E, HOUR, M15, T, fixture


def _episode(short=False):
    panel, events = fixture(short=short)
    chart = Chart(panel.sessions, ("H4", "M15"), known_ms=panel.known_ms)
    hours, quarters, quotes = [], [], []
    for event in events:
        publication = chart.push(event)
        if isinstance(event, Quote):
            quotes.append(event)
        for bar in publication.bars:
            (hours if bar.frame == "H4" else quarters).append(bar)
        if quarters and quarters[-1].end_ms == C:
            break
    return tuple(hours[-15:]), tuple(quarters[-22:-3]), tuple(quarters[-3:]), tuple(quotes)


def _patch(bars, index, **fields):
    result = list(bars)
    result[index] = replace(result[index], **{k: BASE + v for k, v in fields.items()})
    return tuple(result)


def _quote(ms, price, order=1):
    return Quote(seq=order, order=order, receipt_ms=ms, source_ms=ms,
                 bid=BASE + price, ask=BASE + price + 10)


class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h4, cls.prefix, cls.leg, cls.quotes = _episode()
        cls.plan = parent(cls.h4, cls.quotes)
        cls.q = next(q for q in cls.quotes if q.source_ms >= T and q.bid <= cls.plan.near)

    def test_impulse_only_at_terminal_confirmation(self):
        for short in (False, True):
            h4, prefix, leg, quotes = _episode(short)
            self.assertIsNone(parent(h4[:-1], quotes))
            plan = parent(h4, quotes)
            self.assertFalse(plan.reason)
            self.assertEqual(plan.bar.end_ms, E)
            self.assertEqual(plan.deadline_ms, E + 32 * HOUR)
            self.assertEqual(plan.context.break_bar, h4[10])
            self.assertTrue(intact(plan, h4))
            sign, offset = (-1, 2400) if short else (1, 0)
            self.assertEqual((plan.p, plan.target, plan.far, plan.near),
                             tuple(BASE + offset + sign * n for n in (850, 1450, 970, 1050)))
            q = next(q for q in quotes if q.source_ms >= T
                     and (q.bid - plan.near) * sign <= 0)
            turn = contact(plan, q, prefix, quotes)
            self.assertEqual((turn.k, turn.j),
                             tuple(BASE + offset + sign * n for n in (1110, 1060)))
            for i in range(1, 4):
                turn = advance(plan, turn, prefix + leg[:i])
            self.assertEqual((turn.sweep, turn.reason, turn.confirmation),
                             ("present", "", leg[2]))
            self.assertEqual(plan.key == self.plan.key, not short)
        # The tie removes the strict terminal pivot. A later P breach
        # removes the watch, even though T and P themselves remain pivots.
        self.assertIsNone(parent(_patch(self.h4, 14, high=1450), ()))
        prior = self.h4[-1]
        later = replace(prior, slot=prior.slot + 1, start_ms=E, end_ms=E + 4 * HOUR,
                        published_ms=E + 4 * HOUR, published_from_ms=None, order=prior.order + 5)
        self.assertIsNone(parent(self.h4 + (later,), ()))
        self.assertTrue(intact(self.plan, self.h4 + (later,)))
        lost = replace(later, low=BASE + 840, close=BASE + 849)
        self.assertFalse(intact(self.plan, self.h4 + (lost,)))

    def test_s04_latest_gap_before_freshness(self):
        h4 = _patch(self.h4, 12, low=1271)
        older, latest = gaps(h4[8:13], "buy")
        self.assertFalse(spent(older, h4))
        self.assertTrue(spent(latest, h4))
        plan = parent(h4, ())
        self.assertEqual((plan.gap, plan.reason), (latest, "parent-gap-spent"))
        self.assertEqual((latest.low, latest.high), (BASE + 1270, BASE + 1271))
        # Removing the strict separation or making the middle body flat
        # removes this particular candidate entirely.
        for edited in (_patch(h4, 12, low=1270), _patch(h4, 11, close=1240)):
            self.assertEqual(parent(edited, ()).gap.bars[-1].slot, self.h4[11].slot)
            self.assertFalse(parent(edited, ()).reason)
        self.assertEqual(parent(_patch(self.h4, 14, low=1050), ()).reason, "parent-gap-spent")
        self.assertEqual(parent(_patch(self.h4, 10, close=960), ()).reason, "no-parent-gap")
        self.assertEqual(parent(_patch(self.h4, 14, low=849, close=849), ()).reason,
                         "lost-protection")

    def test_s06_parent_lag_and_first_full_quarter(self):
        for price, reason in ((1050, "parent-gap-spent"), (970, "parent-gap-spent"),
                              (969, "jump-through"), (1450, "target-spent")):
            self.assertEqual(parent(self.h4, (_quote(E, price),)).reason, reason)
        self.assertFalse(parent(self.h4, (_quote(E, 1051),)).reason)
        self.assertEqual(contact(self.plan, _quote(E + 101, 1049), ()).reason, "early-contact")
        self.assertEqual(contact(self.plan, _quote(T, 969), self.prefix).reason, "jump-through")
        # The parent must have a strict lead. Same-millisecond publication
        # does not authorize a quarter that started at that instant.
        for delta in (-1, 0, 1):
            proof = replace(self.plan.bar, published_ms=T + delta, published_from_ms=None)
            test = replace(self.plan, bar=proof)
            result = contact(test, self.q, self.prefix)
            self.assertEqual(result.reason, "" if delta < 0 else "early-contact")
        proof = replace(self.plan.bar, published_ms=T + 1, published_from_ms=T - 1)
        with self.assertRaisesRegex(InputError, "ambiguous-publication-cutoff"):
            contact(replace(self.plan, bar=proof), self.q, self.prefix)

    def test_s07_freeze_before_contact_and_delayed_proof(self):
        # A newer K is only confirmed by t itself or the pending final
        # pre-t publication. Never use that pivot to lower the threshold.
        for center in (-2, -3):
            prefix = _patch(self.prefix, center, high=1095)
            through_t = prefix + self.leg[:1]
            later = pivot_checks(through_t, "CL", before_ms=through_t[-1].published_ms + 1)
            k = [p for p in later if p.kind == "high"][-1]
            self.assertEqual(k.level, BASE + 1095)
            self.assertGreaterEqual(k.published_ms, T)
            frozen = contact(self.plan, self.q, prefix)
            self.assertEqual(frozen.k, BASE + 1110)
            through_next = advance(self.plan, frozen, through_t)
            self.assertIsNone(advance(self.plan, through_next, prefix + self.leg[:2]).confirmation)
        # J likewise cannot be supplied by the last proof inside t.
        prefix = _patch(self.prefix, -3, low=1059)
        latest = pivot_checks(prefix, "CL", before_ms=prefix[-1].published_ms + 1)
        self.assertEqual([p.level for p in latest if p.kind == "low"][-1], BASE + 1059)
        turn = contact(self.plan, self.q, prefix)
        self.assertEqual(turn.j, BASE + 1060)
        self.assertEqual(advance(self.plan, turn, prefix + self.leg[:1]).sweep, "failed")

    def test_s07_pending_close_and_sweep_integrity(self):
        # t-1 publishes 100ms into t, after the freeze.
        turn = contact(self.plan, self.q, self.prefix[:-1])
        for close in (1110, 1111):
            prefix = _patch(self.prefix, -1, high=1111, close=close)
            self.assertIs(advance(self.plan, turn, prefix), turn)
            result = advance(self.plan, turn, prefix + self.leg[:1])
            self.assertEqual(result.reason, "broken-k" if close == 1111 else "")
        for stamp, low, status in ((T - 1, 1059, "failed"), (T - 1, 1060, "present"),
                                   (T, 1059, "present"), (T + 1, 1059, "present")):
            frozen = contact(self.plan, self.q, self.prefix, (_quote(stamp, low),))
            self.assertEqual(advance(self.plan, frozen, self.prefix + self.leg[:1]).sweep, status)

    def test_s08_strict_first_closing_break(self):
        first = self.leg[0]
        for n in (0, 1, 8, 9):
            turn = contact(self.plan, self.q, self.prefix)
            bars = self.prefix
            for i in range(n + 1):
                # The wick crosses K every time. Intervening closes at K
                # remain insufficient until the first strict closing break.
                b = replace(first, slot=first.slot + i, order=first.order + i,
                            start_ms=T + i * M15, end_ms=T + (i + 1) * M15,
                            published_ms=T + (i + 1) * M15 + 100, published_from_ms=None,
                            high=BASE + 1120, close=BASE + 1110 + int(i == n))
                bars += (b,)
                turn = advance(self.plan, turn, bars)
                if i < n:
                    self.assertIsNone(turn.confirmation)
            if n in (1, 8):
                self.assertEqual(turn.confirmation, b)
                self.assertFalse(turn.reason)
            else:
                self.assertEqual(turn.reason, "contact-break" if n == 0 else "turn-expired")
                self.assertIsNone(turn.confirmation)

    def test_a04_sweep_optional_failed_visit_final(self):
        # Equal lows remove J without disturbing the opposing pullback.
        flat = tuple(replace(b, low=BASE + 1060) for b in self.prefix)
        turn = contact(self.plan, self.q, flat)
        self.assertIsNone(turn.j)
        for i in range(1, 4):
            turn = advance(self.plan, turn, flat + self.leg[:i])
        self.assertEqual((turn.sweep, turn.confirmation), ("absent", self.leg[-1]))
        for close in (969, 970):
            first = _patch(self.leg, 0, low=969, close=close)[0]
            self.assertEqual(adverse(self.plan, first), close < 970)
            turn = contact(self.plan, self.q, self.prefix)
            turn = advance(self.plan, turn, self.prefix + (first,))
            self.assertEqual(turn.sweep, "failed")
            if close < 970:
                self.assertEqual(turn.reason, "parent-edge")
                self.assertIs(advance(self.plan, turn, self.prefix + self.leg), turn)
        empty = contact(self.plan, self.q, ())
        self.assertEqual(empty.reason, "no-pullback")
        self.assertIs(advance(self.plan, empty, self.prefix + self.leg), empty)
