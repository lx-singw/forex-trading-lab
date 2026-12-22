"""S23. TM-E preserves its target, ICT-D takes it first, ICT-E crosses it later."""

from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.expansion_review import contrast

from .edge_tapes import (
    BASE, DAY, EXIT, FIRST, LONDON_S, MODES, NEW_YORK_S, RAID, RECOVERY, TURN, at, fixture, midnight,
)


class EdgeTests(unittest.TestCase):
    def test_same_funded_tape_repeats_the_turn_at_both_local_times(self):
        for mode in MODES:
            ny, tape, london, full = fixture(mode)
            self.assertEqual(ny.funded_ms, london.funded_ms)
            offset = len(full) - len(tape)
            self.assertTrue(all(e.receipt_ms < ny.funded_ms for e in full[:offset]))
            self.assertTrue(tape == tuple(replace(e, seq=e.seq - offset, order=e.order - offset)
                                          for e in full[offset:]))
            turns = []
            for start in (midnight() + LONDON_S, midnight() + at(5) + NEW_YORK_S):
                turns.append([(q.source_ms - start, q.bid, q.ask) for q in tape
                              if isinstance(q, Quote) and start <= q.source_ms <= start + TURN + 4000])
            self.assertEqual(len(turns[0]), 14)
            self.assertEqual(*turns)

    def check_path(self, mode, expected, reasons, *, day=DAY, short=False):
        report = contrast(*fixture(mode, day=day, short=short), "adverse" if short else "base")
        prior, m = report.matches
        self.assertEqual((prior.day, prior.funded), (day - timedelta(days=1), ()))
        self.assertEqual((m.day, m.funded), (day, (expected,) if expected else ()))
        self.assertEqual(m.far_edges, (BASE + 1500,) * 3)
        e, d, t = m.expansion, m.judas, m.london
        self.assertEqual((e.reason, d.reason, t.reason), reasons)
        self.assertEqual((e.path.low, e.path.high), (t.path.box.low, t.path.box.high))
        self.assertEqual((e.path.low, e.path.high), (d.path.low, d.path.high))
        uk = midnight(day)
        zero = uk + at(4 if short else 5)
        self.assertEqual((t.path.opening.start_ms, t.path.opening.end_ms), (uk, uk + at(7)))
        self.assertEqual((d.path.box[0].start_ms, d.path.box[-1].end_ms), (zero - at(5), zero))
        self.assertEqual((e.path.box[0].start_ms, e.path.box[-1].end_ms),
                         (zero + at(7, 30), zero + NEW_YORK_S))
        self.assertEqual(d.path.opening.source_ms, zero)
        self.assertEqual(e.path.opening.source_ms, zero + NEW_YORK_S)
        self.assertEqual(d.path.opening.bid, e.path.opening.bid)
        self.assertEqual(e.path.plan, d.path.plan)
        self.assertEqual(e.path.plan.target, BASE + (950 if short else 2050))
        self.assertEqual(report.e_minus_judas, (0, 0, e.net - d.net))
        self.assertEqual(report.e_minus_london, (0, 0, e.net - t.net))
        for book, o in ((report.expansion, e), (report.judas, d), (report.london, t)):
            self.assertEqual(book.state.cash, 10000 + o.net)
            self.assertFalse(o.carry or book.state.occupied)
            if not o.entry:
                self.assertFalse(o.signal or o.fills or o.net)
        return e, d, t

    def test_untouched_edge_is_londons_destination(self):
        e, d, t = self.check_path("untouched", "TM-E", ("no-expansion", "wrong-first", "target"))
        self.assertEqual(d.path.first.source_ms, midnight() + LONDON_S + RAID)
        self.assertEqual(e.path.s.close, BASE + 1330)
        self.assertIsNone(e.path.m)
        self.assertEqual(t.signal.target, t.path.box.high)
        self.assertEqual(t.entry.source_ms, midnight() + LONDON_S + TURN + 4000)
        self.assertEqual(t.exit.source_ms, midnight() + at(5) + at(8, 5))
        self.assertEqual((t.terms.plan.entry, t.terms.plan.stop, t.terms.target),
                         (BASE + 1352, BASE + 1289, BASE + 1500))
        self.assertEqual((t.size.steps, t.gross, t.fees, t.net), (34, F("50.32"), F("2.38"), F("47.94")))

    def test_prior_strict_breach_only_allows_judas(self):
        e, d, t = self.check_path("first", "ICT-D", ("far-edge", "target", "target-spent"))
        start = midnight() + LONDON_S
        self.assertEqual(d.path.first.source_ms, start + FIRST)
        self.assertEqual(d.path.second.source_ms, start + RAID)
        self.assertEqual(t.path.witness.source_ms, d.path.first.source_ms)
        self.assertEqual(e.path.witness.source_ms, midnight() + at(5) + NEW_YORK_S + FIRST)
        self.assertEqual(e.path.witness.bid, d.path.high + 1)
        self.assertEqual(d.entry.source_ms, start + RECOVERY + 4000)
        self.assertEqual(d.exit.source_ms, midnight() + at(5) + EXIT)
        self.assertEqual((d.terms.plan.entry, d.terms.plan.stop, d.terms.target),
                         (BASE + 1342, BASE + 1289, BASE + 2050))
        self.assertEqual((d.size.steps, d.gross, d.fees, d.net), (40, F("283.20"), F("2.80"), F("280.40")))

    def test_equality_spends_the_edge_but_cannot_supply_a_strict_breach(self):
        e, d, t = self.check_path("equal", None, ("far-edge", "wrong-first", "target-spent"))
        self.assertEqual((e.path.witness.bid, t.path.witness.bid), (BASE + 1500,) * 2)
        self.assertEqual(d.path.first.bid, BASE + 1290)
        self.assertIsNone(d.path.second)

    def expansion(self, day, short):
        e, d, t = self.check_path("expansion", "ICT-E", ("target", "wrong-first", "target-spent"),
                                  day=day, short=short)
        zero = midnight(day) + at(4 if short else 5)
        start = zero + NEW_YORK_S
        self.assertEqual(d.path.first.source_ms, midnight(day) + LONDON_S + RAID)
        self.assertEqual(t.path.witness.source_ms, midnight(day) + LONDON_S + TURN - 60000)
        self.assertEqual(e.path.breach.source_ms, start + RAID)
        self.assertEqual((e.path.s.end_ms, e.path.m.start_ms), (start + RECOVERY,) * 2)
        self.assertEqual((e.path.strength.median, e.path.strength.body), (20, 180))
        self.assertEqual(e.path.m.close, t.path.witness.bid)
        self.assertEqual(e.path.m.published_ms, start + TURN + 1000)
        self.assertEqual((e.ready_ms, e.entry.source_ms), (start + TURN + 3000, start + TURN + 4000))
        self.assertEqual(e.exit.source_ms, zero + EXIT)
        return e

    def test_later_close_through_the_edge_allows_new_york_expansion(self):
        e = self.expansion(DAY, False)
        self.assertEqual((e.geometry.entry, e.geometry.stop, e.geometry.target),
                         (BASE + 1522, BASE + 1289, BASE + 2050))
        self.assertEqual((e.size.steps, e.gross, e.fees, e.net), (10, F("52.80"), F(".70"), F("52.10")))

    def test_reflected_expansion_during_the_us_uk_offset_mismatch(self):
        e = self.expansion(date(2012, 3, 13), True)
        self.assertEqual((e.geometry.entry, e.geometry.stop, e.geometry.target),
                         (BASE + 1485, BASE + 1721, BASE + 960))
        self.assertEqual((e.size.steps, e.gross, e.fees, e.net), (9, F("47.25"), F(".90"), F("46.35")))

    def test_changed_funded_ask_or_publication_invalidates_the_contrast(self):
        ny, tape, uk, full = fixture()
        end = midnight() + at(5) + NEW_YORK_S + TURN
        for kind, when, field in ((Watermark, end + 1000, "receipt_ms"), (Quote, end + 4000, "ask")):
            changed = tuple(replace(e, **{field: getattr(e, field) + 1})
                            if type(e) is kind and e.receipt_ms == when else e for e in full)
            with self.assertRaisesRegex(InputError, "incompatible-contrast"):
                contrast(ny, tape, uk, changed, "base")
