"""S19. Keep every funded observation aligned while the two policies disagree."""

from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.judas_review import contrast

from .judas_london_tapes import (
    BASE, DAY, EXIT, FIRST, RECOVERY, SECOND, TURN, at, fixture, midnight,
)


MISMATCH = date(2012, 3, 13)


class ContrastTests(unittest.TestCase):
    def test_single_funded_history_only_two_bid_ask_pairs_change_places(self):
        for day in (DAY, MISMATCH):
            ny, left, london, long_left = fixture(day=day)
            ny2, right, london2, long_right = fixture(day=day, high_first=False)
            self.assertEqual((ny, london), (ny2, london2))
            self.assertEqual(ny.sessions, london.sessions[-2:])
            self.assertEqual((ny.partition, ny.funded_ms), (london.partition, london.funded_ms))
            for short, long in ((left, long_left), (right, long_right)):
                self.assertEqual(short[0].source_ms, ny.funded_ms)
                self.assertTrue(all(e.receipt_ms < ny.funded_ms for e in long[:-len(short)]))
                offset = len(long) - len(short)
                aligned = tuple(replace(e, seq=e.seq - offset, order=e.order - offset)
                                for e in long[offset:])
                self.assertTrue(aligned == short)
            differences = [(a, b) for a, b in zip(long_left, long_right, strict=True) if a != b]
            first, second = differences
            for (a, b), when, price in ((first, FIRST, 1601), (second, SECOND, 1290)):
                self.assertEqual(a.source_ms, midnight(day) + when)
                self.assertEqual(a.bid, BASE + price)
                self.assertEqual(a, replace(b, bid=a.bid, ask=a.ask))
            self.assertEqual((first[0].bid, first[0].ask), (second[1].bid, second[1].ask))
            self.assertEqual((second[0].bid, second[0].ask), (first[1].bid, first[1].ask))

    def check_pair(self, day, short, profile, difference_hours, judas_gain, london_gain):
        start = midnight(day)
        for judas_first in (True, False):
            report = contrast(*fixture(day=day, short=short, high_first=judas_first), profile)
            monday, tuesday = report.matches
            self.assertEqual((monday.day, monday.funded), (day - timedelta(days=1), "neither"))
            self.assertEqual(tuesday.day, day)
            j, e = tuesday.judas, tuesday.london
            self.assertEqual((j.path.low, j.path.high), (e.path.box.low, e.path.box.high))
            side = "sell" if short else "buy"
            self.assertEqual((j.path.plan.side, e.path.side), (side, side))
            self.assertEqual(j.path.opening.source_ms, start + at(difference_hours))
            self.assertEqual(j.path.opening.bid, BASE + (1690 if short else 1310))
            self.assertEqual((j.path.box[0].start_ms, j.path.box[-1].end_ms),
                             (start + at(difference_hours) - at(5), start + at(difference_hours)))
            self.assertEqual(e.path.opening.start_ms, start)
            self.assertEqual(e.path.opening.end_ms, start + at(7))
            self.assertEqual(j.path.plan.close, BASE + (1300 if short else 1700))
            self.assertEqual(e.path.history[-1].last.close, BASE + (1450 if short else 1550))
            self.assertEqual(j.path.plan.target, BASE + (1000 if short else 2000))
            self.assertEqual(e.path.target, BASE + (1400 if short else 1600))
            if judas_first:
                self.assertEqual(tuesday.funded, "judas-only")
                self.assertEqual((j.reason, e.reason), ("target", "target-spent"))
                self.assertEqual(j.path.first.source_ms, start + FIRST)
                self.assertEqual(j.path.second.source_ms, start + SECOND)
                self.assertEqual(e.path.witness.source_ms, j.path.first.source_ms)
                self.assertIsNone(e.signal)
                self.assertEqual(j.entry.source_ms, start + RECOVERY + 4000)
                self.assertEqual(j.exit.source_ms, start + EXIT)
                self.assertEqual(j.terms.plan.entry, BASE + (1665 if short else 1342))
                self.assertEqual(j.terms.plan.stop, BASE + (1721 if short else 1289))
                self.assertEqual(j.terms.target, BASE + (1010 if short else 2000))
                self.assertEqual(j.signal.target, j.path.plan.target)
                self.assertEqual((j.net, e.net), (judas_gain, 0))
                delta = judas_gain
            else:
                self.assertEqual(tuesday.funded, "london-only")
                self.assertEqual((j.reason, e.reason), ("wrong-first", "target"))
                self.assertEqual(j.path.first.source_ms, start + FIRST)
                self.assertEqual(j.path.first.bid, e.path.breach.bid)
                self.assertIsNone(j.path.second)
                self.assertIsNone(j.signal)
                self.assertEqual(e.path.breach.source_ms, start + FIRST)
                self.assertEqual(e.entry.source_ms, start + TURN + 4000)
                self.assertEqual(e.exit.source_ms, start + SECOND)
                self.assertEqual(e.terms.plan.entry, BASE + (1655 if short else 1352))
                self.assertEqual(e.terms.plan.stop, BASE + (1721 if short else 1289))
                self.assertEqual(e.terms.target, BASE + (1410 if short else 1600))
                self.assertEqual(e.signal.target, e.path.target)
                self.assertEqual((j.net, e.net), (0, london_gain))
                delta = -london_gain
            self.assertEqual(report.daily_difference, (0, 0, delta))

    def test_opposite_requirements_on_the_same_edges(self):
        self.check_pair(DAY, False, "base", 5, F("260.40"), F("81.94"))

    def test_adverse_mirror_while_london_and_new_york_offsets_diverge(self):
        self.check_pair(MISMATCH, True, "adverse", 4, F("225.75"), F("70.50"))

    def test_contrast_cannot_mix_paths_clocks_or_entry_cutoffs(self):
        ny, tape, london, full = fixture()
        _, _, _, reversed_path = fixture(high_first=False)
        late = tuple(replace(e, receipt_ms=e.receipt_ms + 1) if type(e) is Watermark
                     and e.until_ms == midnight() + TURN else e for e in full)
        spread = tuple(replace(e, ask=e.ask + 1) if type(e) is Quote
                       and e.source_ms == midnight() + RECOVERY + 4000 else e for e in tape)
        other = replace(london.partition, last_entry_ms=london.partition.last_entry_ms - 1)
        for a, b, c in ((tape, london, reversed_path), (tape, london, late),
                        (spread, london, full), (tape, replace(london, partition=other), full)):
            with self.assertRaisesRegex(InputError, "incompatible-contrast"):
                contrast(ny, a, b, c, "base")
