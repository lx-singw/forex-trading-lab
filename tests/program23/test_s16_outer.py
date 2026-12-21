"""Raw S06 publications through the IE origin, including gaps in scheduled hours."""

from dataclasses import replace
from datetime import date
import unittest

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.ie_outer import recover
from forex_demo_lab.program23.jea_a import Panel
from forex_demo_lab.program23.prices import prices


H = 3600000
M15, W = H // 4, 4 * H
DAY = date(2000, 5, 1)
TOMORROW = date(2000, 5, 2)
PRIOR = ((1300, 1120),) * 5 + (
    (1450, 1220), (1500, 1150), (1600, 1110), (1490, 1090),
    (1450, 1060), (1400, 1100), (1320, 1080), (1250, 1070))


def path(*, prior=PRIOR, partial=None, short=False, index=10, edits=None,
         delay=1000, lag=(), pause=False, cutoff=None):
    """Stop at O proof. Prices are positive grid points on the S04 hand scale."""
    ticks, proofs = {}, {}
    shift = W if partial is not None else 0
    start = len(prior) * W + shift
    close = start + W
    end = close + 10 * H
    cut = 11 * W
    if partial is not None:
        venue = (Session(DAY, 0, cut + H), Session(TOMORROW, cut + W, end))
        for i in range(4):
            ticks[cut + i * M15] = partial if i == 1 else 1140
    elif pause:
        venue = (Session(DAY, 0, close + 5 * H - 1),
                 Session(TOMORROW, close + 5 * H + 1, end))
    else:
        venue = (Session(DAY, 0, end),)
    last = close + cutoff if cutoff else end - 1000
    panel = Panel(venue, -1, start, Partition(last, end - 1000, end))
    for i, (high, low) in enumerate(prior):
        base = i * W + (shift if i * W >= cut else 0)
        for j in range(16):
            ticks[base + j * M15] = (high + low) // 2
        ticks[base + M15], ticks[base + 2 * M15] = high, low
        proofs[base + W + 1] = base + W
    ticks[start - M15] = 1140
    children = {i: (1140,) for i in range(1, 17)}
    children[1] = (1140, 1170, 1120, 1140)
    children[index - 1] = (1090, 1100, 1040, 1050)
    children[index] = (1140, 1170, 1000, 1140) if index in (1, 16) else (1050, 1080, 1000, 1070)
    children[index + 1] = (1070, 1110, 1055, 1140 if index == 15 else 1100)
    children.update(edits or {})
    for i in range(1, 17):
        for j, value in enumerate(children[i]):
            ticks[start + (i-1) * M15 + j * 5000] = value
    for dt, value in lag:
        ticks[close + dt] = value
    proofs[close + delay] = close
    data = [(t, 0, value) for t, value in ticks.items()]
    data.extend((t, 1, until) for t, until in proofs.items())
    chart = Chart(venue, ("H4", "M15"), known_ms=-1)
    hours, quarters, quotes = [], [], []
    for n, (t, proof, value) in enumerate(sorted(data), 1):
        if proof:
            event = Watermark(order=n, seq=n, receipt_ms=t, until_ms=value)
        else:
            bid = 2600 - value if short else value
            event = Quote(order=n, seq=n, receipt_ms=t, source_ms=t, bid=bid, ask=bid + 10)
            quotes.append(event)
        for bar in chart.push(event).bars:
            (hours if bar.frame == "H4" else quarters).append(bar)
    return panel, tuple(hours), tuple(quarters), tuple(quotes)


class OuterTests(unittest.TestCase):
    def test_g03_fortieth_center_has_older_neighbors(self):
        for back in (40, 41):
            prior = PRIOR[5:9] + ((1320, 1150),) * (back - 6) + (
                (1320, 1060), (1320, 1100), (1320, 1080), (1250, 1070))
            args = path(prior=prior)
            self.assertEqual(len(args[1]) - 3, back)
            item = recover(*args)
            if back == 40:
                self.assertEqual((item.reason, item.high.center.slot, item.t), ("", 2, 1600))
                self.assertEqual(item.high.window[0].slot, 0)
            else:
                self.assertEqual((item.reason, item.high), ("no-high", None))

    def test_g04_partial_session_bids_still_retire_levels(self):
        for short in (False, True):
            good = path(short=short, partial=1599)
            self.assertFalse(recover(*good).reason)
            spent = path(short=short, partial=1600)
            self.assertEqual(len(spent[1]), len(PRIOR) + 1)
            self.assertFalse(any(b.start_ms == 11 * W for b in spent[1]))
            self.assertEqual(recover(*spent).reason, "no-low" if short else "no-high")

    def test_g05_nearest_target_is_frozen_before_room(self):
        prior = PRIOR[:-5] + ((1270, 1090), (1290, 1060), (1350, 1100), *PRIOR[-2:],
                              (1240, 1080))
        for short in (False, True):
            item = recover(*path(prior=prior, short=short))
            self.assertEqual((item.reason, item.t), ("", 1250 if short else 1350))
            bid = 1504 if short else 1096
            q = Quote(seq=1, order=1, receipt_ms=1, source_ms=1, bid=bid, ask=bid + 10)

            def attempt(target):
                return prices("IE-A", "base", q, origin=item.number, side=item.side,
                              anchor=item.y, target=target, limit=None)

            self.assertEqual(attempt(item.t), (None, "room"))
            self.assertIsNotNone(attempt(1000 if short else 1600)[0])
            self.assertEqual(item.t, 1250 if short else 1350)

    def test_g06_strict_open_extreme_and_close(self):
        for short in (False, True):
            for edits, reason in (({1: (1060, 1170)}, "open-outside"),
                                  ({9: (1090,), 10: (1060,), 11: (1080,)}, "no-excursion"),
                                  ({16: (1140, 1060)}, "no-recovery")):
                self.assertEqual(recover(*path(short=short, edits=edits)).reason, reason)

    def test_g07_both_sides_reject_even_after_recovery(self):
        for short in (False, True):
            candidate = recover(*path(short=short, edits={16: (1600, 1140)}))
            self.assertEqual((candidate.reason, candidate.side), ("both-sides", None))

    def test_g08_proof_delay_can_spend_y_or_t(self):
        for short in (False, True):
            for bid, reason in ((1000, "lost-y"), (1600, "target-spent")):
                args = path(short=short, lag=((500, bid),))
                item = recover(*args)
                self.assertEqual((item.reason, item.invalidator), (reason, args[-1][-1]))
                self.assertLess(item.invalidator.order, item.o.order)

    def test_g09_partial_first_quarter_and_fixed_expiry(self):
        for delay, lag, skip in ((1000, ((1, 1300),), M15), (0, (), 0), (0, ((0, 1300),), M15)):
            item = recover(*path(delay=delay, lag=lag))
            self.assertFalse(item.reason)
            self.assertEqual((item.o.end_ms, item.start_ms, item.deadline_ms),
                             (56 * H, 56 * H + skip, 62 * H))
        self.assertEqual(recover(*path(delay=6 * H)).reason, "late-parent")

    def test_g10_calendar_and_data_failures_are_distinct(self):
        self.assertEqual(recover(*path(pause=True)).reason, "scheduled-break")
        self.assertEqual(recover(*path(cutoff=6 * H - 1)).reason, "entry-cutoff")
        self.assertFalse(recover(*path(cutoff=6 * H)).reason)
        panel, hours, quarters, quotes = path()
        with self.assertRaisesRegex(InputError, "incomplete-ie-history"):
            recover(panel, hours[:4] + hours[5:], quarters, quotes)
        with self.assertRaisesRegex(InputError, "incomplete-ie-children"):
            recover(panel, hours, quarters[:-3] + quarters[-2:], quotes)

    def test_c01_publish_block_with_whole_origin(self):
        for short in (False, True):
            item = recover(*path(short=short))
            block = item.block
            self.assertEqual((item.reason, block.reason), ("", ""))
            self.assertEqual((item.side, item.e, item.y, item.t, block.z),
                             ("sell", 1540, 1600, 1000, 1560) if short
                             else ("buy", 1060, 1000, 1600, 1040))
            adverse = [b.high if short else b.low for b in (block.p, block.q, block.n)]
            self.assertEqual(adverse, [1560, 1600, 1545] if short else [1040, 1000, 1055])
            self.assertLess(block.n.end_ms, item.o.published_ms)
            self.assertEqual(block.n.order, item.o.order)

    def test_c02_edge_children_or_incomplete_confirmation(self):
        for i in (1, 16):
            item = recover(*path(index=i))
            self.assertEqual((item.reason, item.block.reason), ("", "edge-y"))
        panel, bars, quarters, tape = path(index=15)
        item = recover(panel, bars, quarters, tape)
        self.assertFalse(item.block.reason)
        self.assertEqual(item.block.n, quarters[-1])
        with self.assertRaisesRegex(InputError, "incomplete-ie-children"):
            recover(panel, bars, quarters[:-1], tape)
        altered = replace(quarters[-1], high=1180)
        with self.assertRaisesRegex(InputError, "unreconciled-ie-children"):
            recover(panel, bars, quarters[:-1] + (altered,), tape)

    def test_c03_one_extreme_child_can_contain_several_prints(self):
        tied = recover(*path(edits={14: (1120, 1000, 1140)}))
        self.assertEqual((tied.reason, tied.block.reason), ("", "tied-y"))
        repeated = recover(*path(edits={10: (1050, 1080, 1000, 1000, 1070)}))
        self.assertFalse(repeated.block.reason)
        self.assertEqual(repeated.block.q.count, 5)

    def test_c04_z_and_separation_independent_of_a(self):
        for short in (False, True):
            for edits, reason in (({9: (1090, 1061)}, "z-outside"), ({9: (1090, 1060),
                                     11: (1070,)}, ""), ({11: (1070, 1040)}, "no-separation"),
                                   ({12: (1040,)}, "block-spent")):
                item = recover(*path(edits=edits, short=short))
                self.assertEqual((item.reason, item.block.reason), ("", reason))
            lagged = recover(*path(short=short, lag=((500, 1040),)))
            self.assertEqual((lagged.reason, lagged.block.reason), ("", "block-spent"))
            self.assertEqual(lagged.block.touch.source_ms, lagged.o.end_ms + 500)
