"""Independent reference, contact, calendar and gap witnesses for ICT/Q01–03 and Q11."""

from dataclasses import replace
from datetime import date, time, timedelta
import unittest

from forex_demo_lab.program23 import InputError, Quote, Watermark
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.civil import NY, civil_ms, sessions
from forex_demo_lab.program23.controls import ControlPlan
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.ict_plan import daily, gap, touch
from forex_demo_lab.program23.reconciliation import compare


MON = date(2000, 6, 5)
TUE = date(2000, 6, 6)
VENUE = sessions(MON)
START = civil_ms(MON, time(0), NY)
END = civil_ms(MON, time(16), NY)
HOUR = 3_600_000
M5 = 300_000


def candle(i, opening, high, low, close):
    stamp = START + (i + 1) * M5
    return Bar(symbol="EURUSD", frame="M5", slot=i, start_ms=stamp - M5, end_ms=stamp,
               order=i + 1, published_ms=stamp, open=opening, high=high, low=low, close=close)


def reference(z=1700, *, high=2000, low=800, lag=100):
    bars = tuple(candle(i, z, high if i == 60 else z, low if i == 10 else z, z)
                 for i in range(192))
    return bars[:-1] + (replace(bars[-1], published_ms=END + lag),)


def quote(order, offset, bid):
    at = END + offset
    return Quote(seq=order, order=order, source_ms=at, receipt_ms=at, bid=bid, ask=bid + 10)


def mirror(bars):
    return tuple(replace(b, open=3000 - b.open, high=3000 - b.low, low=3000 - b.high,
                         close=3000 - b.close) for b in bars)


def incumbent(days, policy, profile):
    """No ICT eligibility flag is passed into either control's calendar."""
    at = civil_ms(days[-1].day, time(0), NY)
    end = days[-1].end_ms
    plan = ControlPlan(policy=policy, profile=profile, sessions=days,
                       known_ms=days[0].start_ms - 1, funded_ms=at,
                       partition=Partition(end - 1000, end - 1000, end))
    tape = []
    for session in days:
        for t in range(session.start_ms, session.end_ms, HOUR):
            n = len(tape) + 1
            tape.append(Quote(seq=n, order=n, source_ms=t, receipt_ms=t,
                              bid=112500, ask=112510))
        n = len(tape) + 1
        tape.append(Watermark(seq=n, order=n, receipt_ms=session.end_ms,
                              until_ms=session.end_ms))
    return compare(plan, tuple(tape))


class PlanTests(unittest.TestCase):
    def test_q01_strict_close_thirds(self):
        for z, side, target in ((1199, "sell", 800), (1200, None, None), (1201, None, None),
                                (1599, None, None), (1600, None, None), (1601, "buy", 2000)):
            plan = daily(TUE, VENUE, (), reference(z))
            self.assertEqual((plan.side, plan.target, plan.reason),
                             (side, target, "" if side else "neutral"))
            self.assertEqual((plan.high, plan.low, plan.close), (2000, 800, z))
            self.assertEqual((plan.high_bar.slot, plan.low_bar.slot, plan.close_bar.slot),
                             (60, 10, 191))
        self.assertEqual(daily(TUE, VENUE, (), reference(1200, high=2001)).side, "sell")
        flat = daily(TUE, VENUE, (), reference(1500, low=1500, high=1500))
        self.assertEqual((flat.side, flat.target, flat.reason), (None, None, "flat"))
        self.assertIsNone(touch(flat, (quote(1, 0, 1500),)))

    def test_q02_post_reference_contact_is_permanent(self):
        for z, target, inside, beyond in ((1700, 2000, 1999, 2001), (1100, 800, 801, 799)):
            plan = daily(TUE, VENUE, (), reference(z, lag=120_000))
            # Reaching the extreme in the original period cannot spend it.
            earlier = (quote(1, -1, target), quote(2, 0, inside))
            self.assertIsNone(touch(plan, earlier))
            hit = quote(3, 60_000, target)
            self.assertLess(hit.receipt_ms, plan.published_ms)
            self.assertEqual(touch(plan, earlier + (hit, quote(4, 7 * HOUR, inside))), hit)
            for q in (quote(1, 0, target), quote(1, 9 * HOUR, beyond)):
                self.assertEqual(touch(plan, (q,)), q)
            self.assertIsNone(touch(plan, (replace(hit, tradeable=False),)))
            with self.assertRaisesRegex(InputError, "ambiguous-ict-touch"):
                touch(plan, (replace(hit, source_ms=END, source_error_ms=1),))

    def test_q03_exclusions_preserve_control_days(self):
        warmup = sessions(MON - timedelta(days=14), weeks=2)
        for day, holidays, reason in ((MON, (), "weekday"), (TUE, (MON,), "prior-holiday")):
            days = warmup + sessions(MON, holidays=holidays)[:1]
            plan = daily(day, days, holidays, ())
            self.assertEqual((plan.reason, plan.side, plan.target, plan.published_ms),
                             (reason, None, None, None))
            for policy in ("CASH", "C00"):
                for profile in ("base", "adverse"):
                    report = incumbent(days, policy, profile)
                    self.assertEqual((report.scheduled, report.observed), (17, 17))
                    self.assertEqual(report.state.cash, 10000)
                    self.assertFalse(report.state.occupied)

    def test_declared_exceptions_differ_from_missing_evidence(self):
        for day in (MON, TUE):
            short = sessions(MON, early_closes=((day, time(15)),))
            self.assertEqual(daily(TUE, short, (), ()).reason, "irregular-session")
        off = sessions(MON, holidays=(TUE,))
        self.assertEqual(daily(TUE, off, (TUE,), ()).reason, "holiday")
        with self.assertRaisesRegex(InputError, "missing-session"):
            daily(TUE, VENUE[1:], (), ())
        with self.assertRaisesRegex(InputError, "invalid-ict-calendar"):
            daily(TUE, VENUE, (MON,), ())
        bars = reference()
        for broken in (bars[:-1], bars[1:], bars[:50] + bars[51:], bars[:50] + bars[49:]):
            with self.assertRaisesRegex(InputError, "incomplete-ict-reference"):
                daily(TUE, VENUE, (), broken)

    def test_strict_proof_cutoff_and_original_evidence(self):
        for delta in (-1, 0, 1):
            bars = reference(lag=3 * HOUR + delta)
            plan = daily(TUE, VENUE, (), bars)
            self.assertEqual(plan.reason, "" if delta < 0 else "late-plan")
            self.assertEqual(plan.side, "buy" if delta < 0 else None)
        with self.assertRaisesRegex(InputError, "ambiguous-publication-cutoff"):
            daily(TUE, VENUE, (), bars[:-1] + (
                replace(bars[-1], published_from_ms=END + 3 * HOUR - 1),))
        duplicate_high = replace(bars[100], high=2000)
        edited = daily(TUE, VENUE, (), bars[:100] + (duplicate_high,) + bars[101:])
        self.assertEqual(edited.high_bar, bars[60])
        self.assertNotEqual(edited.key, plan.key)
        later = candle(192, 3000, 3000, 1, 1)
        self.assertEqual(daily(TUE, VENUE, (), bars + (later,)), plan)

    def test_q11_directional_one_point_gap(self):
        p = candle(0, 1320, 1410, 1320, 1390)
        for spread in (0, 1):
            for body in (-1, 0, 1):
                m = candle(1, 1390, 1480, 1310, 1390 + body)
                n = candle(2, 1480, 1550, 1410 + spread, 1510)
                for series in ((p, m, n), mirror((p, m, n))):
                    self.assertEqual(gap(series) is not None, spread == body == 1)
        buy = gap((p, m, n))
        sell = gap(mirror((p, m, n)))
        self.assertEqual((buy.side, buy.near, buy.far, buy.anchor), ("buy", 1411, 1410, 1310))
        self.assertEqual((sell.side, sell.near, sell.far, sell.anchor), ("sell", 1589, 1590, 1690))
        self.assertEqual(buy.end_ms, n.end_ms)
        self.assertNotEqual(buy.key, sell.key)

    def test_only_consecutive_complete_triples_with_one_clock(self):
        p = candle(0, 1320, 1410, 1320, 1390)
        m = candle(1, 1390, 1480, 1330, 1480)
        n = candle(2, 1480, 1550, 1450, 1510)
        self.assertIsNone(gap((p, m)))
        self.assertIsNone(gap((p, m, replace(n, slot=3))))
        self.assertEqual(gap((p, m, n)).anchor, 1320)
        same_proof = tuple(replace(b, order=3, published_ms=n.end_ms) for b in (p, m, n))
        self.assertNotEqual(gap(same_proof).key, gap((p, m, n)).key)
        for change in ({"frame": "M15"}, {"symbol": "GBPUSD"}, {"definition_digest": "other"},
                       {"start_ms": n.start_ms + 1}, {"order": 1}, {"order": 2}):
            with self.assertRaises(InputError):
                gap((p, m, replace(n, **change)))
