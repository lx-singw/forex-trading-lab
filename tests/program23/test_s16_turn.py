"""First K/L pair, closing break and independent defense in both directions."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.events import EventKey, InputError, Quote
from forex_demo_lab.program23.ie_outer import Parent
from forex_demo_lab.program23.ie_turn import Turn, advance, known


M15 = 900_000
END = 32 * M15
ROWS = ((1140, 1160, 1130, 1150), (1150, 1180, 1145, 1160), (1160, 1172, 1120, 1130),
        (1130, 1140, 1100, 1120), (1120, 1165, 1110, 1160), (1160, 1190, 1150, 1186),
        (1186, 1196, 1155, 1170), (1170, 1192, 1112, 1184))


def levels(short, row):
    o, h, l, c = row
    return (2600 - o, 2600 - l, 2600 - h, 2600 - c) if short else row


def path(short, edits=None, extra=()):
    o, h, l, c = levels(short, (1140, 1170, 1000, 1140))
    outer = Bar(symbol="EURUSD", frame="H4", start_ms=END - 16 * M15, end_ms=END,
                open=o, high=h, low=l, close=c, published_ms=END + 1000, quarter_count=16,
                slot=1, order=70)
    side, e, y, t = ("sell", 1540, 1600, 1000) if short else ("buy", 1060, 1000, 1600)
    parent = Parent(outer, side, e, y, t, END + M15, END + 24 * M15)
    bars = []
    for i, row in enumerate(ROWS + extra):
        start = parent.start_ms + i * M15
        o, h, l, c = levels(short, (edits or {}).get(i, row))
        order = 80 + i * 8
        bars.append(Bar(symbol="EURUSD", frame="M15", slot=33 + i,
                        start_ms=start, end_ms=start + M15, published_ms=start + M15 + 1000,
                        order=order, open=o, high=h, low=l, close=c,
                        first_key=EventKey("EURUSD", 1, order - 5),
                        proof_key=EventKey("EURUSD", 1, order)))
    return Turn(parent), tuple(bars)


def walk(item, rows):
    for b in rows:
        item = advance(item, b)
    return item


def together(earlier, later):
    return replace(earlier, order=later.order, published_ms=later.published_ms,
                   proof_key=later.proof_key)


class TurnTests(unittest.TestCase):
    def test_a02_bad_first_pullback_cannot_be_replaced(self):
        for short in (False, True):
            changes = {3: (1130, 1140, 1060, 1120), 5: (1160, 1170, 1100, 1160)}
            item, bars = path(short, changes)
            bad = walk(item, bars[:5])
            self.assertEqual((bad.l, bad.reason), (item.parent.e, "invalid-pair"))
            self.assertEqual(bad.l_pivot.center, bars[3])
            self.assertIs(walk(bad, bars[5:]), bad)

    def test_a04_break_through_confirmation_removes_every_branch(self):
        for short in (False, True):
            for close in (1180, 1181):
                item, bars = path(short, {4: (1120, 1190, 1110, close)})
                got = walk(item, bars)
                self.assertEqual(got.reason, "early-break" if close > 1180 else "")
                self.assertEqual(got.l_pivot.window[-1], bars[4])
                self.assertEqual(got.i, None if close > 1180 else bars[5])
            item, bars = path(short, {3: (1130, 1190, 1100, 1181)})
            early = walk(item, bars)
            self.assertEqual((early.reason, early.l), ("early-break", None))

    def test_b02_both_band_endpoints(self):
        for short in (False, True):
            for extreme in (1100, 1120):
                item, bars = path(short, {7: (1170, 1192, extreme, 1184)})
                got = walk(item, bars)
                self.assertEqual((got.width, got.i, got.f), (20, bars[5], bars[7]))
                self.assertEqual((got.k, got.l), (1420, 1500) if short else (1180, 1100))

    def test_b03_one_point_wide_preserves_a_only(self):
        for short in (False, True):
            item, bars = path(short, {7: (1170, 1192, 1121, 1184)})
            got = walk(item, bars)
            self.assertEqual((got.i, got.f, got.reason), (bars[5], None, ""))

    def test_b04_floor_the_quarter_never_widen(self):
        for short in (False, True):
            for low in (1119, 1120):
                edits = {1: (1150, 1179, 1145, 1160), 7: (1170, 1192, low, 1184)}
                item, bars = path(short, edits)
                got = walk(item, bars)
                self.assertEqual((got.width, got.f), (19, bars[7] if low == 1119 else None))
            tiny = ((1101, 1102, 1101, 1102), (1102, 1103, 1101, 1102),
                    (1102, 1102, 1101, 1101), (1101, 1102, 1100, 1102),
                    (1102, 1102, 1101, 1101), (1101, 1104, 1101, 1104),
                    (1104, 1105, 1102, 1103), (1103, 1105, 1100, 1104))
            item, bars = path(short, dict(enumerate(tiny)))
            got = walk(item, bars)
            self.assertEqual((got.i, got.width, got.f), (bars[5], 0, None))

    def test_b05_break_itself_cannot_defend(self):
        for short in (False, True):
            item, bars = path(short, {5: (1160, 1190, 1112, 1186)})
            got = walk(item, bars[:6])
            self.assertEqual((got.i, got.f), (bars[5], None))
            self.assertLess(bars[5].start_ms, got.l_pivot.published_ms)

    def test_b06_underway_at_break_or_tied_close(self):
        for short in (False, True):
            edits = {6: (1186, 1196, 1112, 1181), 7: (1170, 1192, 1112, 1180)}
            item, bars = path(short, edits)
            got = walk(item, bars)
            self.assertEqual((got.i, got.f, got.reason), (bars[5], None, ""))
            # Exact boundary. Only proof before the first F observation works.
            i = replace(bars[5], published_ms=bars[6].start_ms)
            ready = walk(item, bars[:5] + (i,))
            self.assertEqual(advance(ready, bars[6]).f, bars[6])
            earlier = replace(bars[6], first_key=EventKey("EURUSD", 1, i.proof_key.seq - 1))
            self.assertIsNone(advance(ready, earlier).f)

    def test_b07_one_point_through_is_a_breach(self):
        for short in (False, True):
            item, bars = path(short, {7: (1170, 1192, 1099, 1190)}, extra=(ROWS[7],))
            got = walk(item, bars)
            self.assertEqual((got.i, got.f, got.reason), (bars[5], None, "prior-breach"))

    def test_b08_first_defense_survives_repetition_and_requires_prior_proof(self):
        for short in (False, True):
            item, bars = path(short, extra=((1184, 1194, 1102, 1189),))
            got = walk(item, bars)
            self.assertEqual(got.reactions, bars[7:])
            self.assertEqual(got.f, bars[7])
            bid = 1501 if short else 1099
            stamp = got.f.published_ms
            q = Quote(seq=got.f.order, order=got.f.order, source_ms=stamp, receipt_ms=stamp,
                      bid=bid, ask=bid + 10)
            self.assertTrue(known(got.i, q))
            self.assertFalse(known(got.f, q))
            self.assertTrue(known(got.f, replace(q, seq=q.seq + 1, order=q.order + 1)))

    def test_first_adjacent_centers_and_batched_proofs(self):
        item, bars = path(False, {2: (1160, 1172, 1100, 1130), 3: (1130, 1140, 1110, 1120)})
        got = walk(item, bars[:4])
        self.assertEqual((got.k_pivot.center, got.l_pivot.center), (bars[1], bars[2]))
        simultaneous = walk(item, bars[:2] + (together(bars[2], bars[3]), bars[3]))
        self.assertEqual(simultaneous.reason, "simultaneous-pair")
        item, bars = path(False)
        no_i = walk(item, bars[:4] + (together(bars[4], bars[5]), bars[5]))
        self.assertIsNone(no_i.i)
        self.assertEqual(walk(no_i, bars[6:]).i, bars[7])

    def test_discontinuity_and_ambiguous_defense_reject(self):
        item, bars = path(False, {6: (1186, 1196, 1112, 1181)})
        with self.assertRaisesRegex(InputError, "missing-ie-child"):
            advance(item, bars[1])
        with self.assertRaisesRegex(InputError, "discontinuous-ie-child"):
            walk(item, (bars[0], bars[2]))
        with self.assertRaisesRegex(InputError, "ambiguous-ie-defense"):
            lag = replace(bars[5], published_from_ms=bars[6].start_ms)
            walk(item, bars[:5] + (lag, bars[6]))
