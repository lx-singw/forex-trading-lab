"""Partition boundaries, scheduled closures, priority and terminal evidence."""

from dataclasses import replace
from datetime import date, time
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote, Watermark
from forex_demo_lab.program23.civil import LONDON, NY, Session, civil_ms, sessions
from forex_demo_lab.program23.simulation import Partition, Signal, Simulator

from .timing import SCENARIOS


DAY = date(2026, 3, 12)
PART = Partition(800000, 850000, 900000)
BUY = Signal(1, "buy", 110980, 111600, 890000, limit=111080)
MARKET = replace(BUY, limit=None)
CL = Signal(1, "buy", 111000, 111450, 890000, limit=111085)


def sim(policy="JEA-A", *, part=PART, days=None):
    days = days or (Session(DAY, 0, part.end_ms),)
    return Simulator(policy, "base", sessions=days, frames=("M5",),
                     known_ms=days[0].start_ms - 1, partition=part)


def quote(seq, at_ms, bid, *, order=None, source=None):
    return Quote(seq=seq, order=seq + 1 if order is None else order, receipt_ms=at_ms,
                 source_ms=at_ms if source is None else source, bid=bid, ask=bid + 10)


def waiting(policy="JEA-A", signal=BUY):
    engine = sim(policy)
    engine.push(Clock(seq=1, order=1, receipt_ms=0), signals=(signal,))
    return engine


def position(policy="JEA-A", signal=BUY):
    engine = waiting(policy, signal)
    engine.push(quote(1, 2001, 111140))
    engine.push(quote(2, 2002, 111070))
    return engine


class SettlementTests(unittest.TestCase):
    def test_unfilled_work_expires_on_entry_cutoff(self):
        for policy in ("JEA-A", "CL-A", "TM-B", "ICT-A"):
            for offset in (-1, 0, 1):
                start = civil_ms(DAY, time(8, 50), NY)
                part = Partition(start + 800000, start + 850000, start + 900000)
                engine = sim(policy, part=part, days=(Session(DAY, start, part.end_ms),))
                signal = replace(CL if policy == "CL-A" else BUY, expires_ms=start + 890000)
                engine.push(Clock(seq=1, order=1, receipt_ms=start), signals=(signal,))
                engine.push(quote(1, start + 2001, 111140))
                step = engine.push(quote(2, part.last_entry_ms + offset, 111070))
                self.assertEqual(bool(step.fills), offset < 0)
                self.assertEqual("expire" in step.actions, offset >= 0)
                self.assertFalse(engine.state.reserved)
        for offset in (0, 1):
            engine = waiting("IE-A", MARKET)
            result = engine.push(quote(1, PART.last_entry_ms + offset, 111090))
            self.assertEqual(result.actions, ("expire",))
            self.assertFalse(engine.state.occupied)

    def test_original_fourth_close_and_late_receipt(self):
        for name in ("last-in-window", "on-cutoff", "after-cutoff", "late-receipt"):
            tick, = SCENARIOS[name].tape
            for policy in ("CL-A", "ICT-C"):
                end = civil_ms(DAY, time(11), NY)
                start = end - (3600000 if policy == "CL-A" else 60000)
                part = Partition(end + 5000, end + 6000, end + 7000)
                engine = sim(policy, part=part, days=(Session(DAY, start, part.end_ms),))
                signal = (replace(CL, expires_ms=end) if policy == "CL-A" else
                          Signal(1, "buy", 111180, 112000, end, limit=111340))
                engine.push(Clock(seq=1, order=1, receipt_ms=start), signals=(signal,))
                engine.push(quote(1, start + 2001, 111400))
                bid = 111070 if policy == "CL-A" else 110000 + tick.bid
                result = engine.push(quote(2, end + tick.receipt_ms, bid,
                                           source=end + tick.source_ms))
                allowed = name == "last-in-window"
                self.assertEqual(bool(result.fills), allowed)
                self.assertEqual(result.actions, ("entry", "protect") if allowed else ("expire",))
        engine = waiting("CL-A", replace(CL, expires_ms=600000))
        self.assertEqual(engine.push(quote(1, 600001, 111140)).actions, ("expire",))

    def test_two_clock_liquidation_and_protection_first(self):
        for bid, kind, price in ((110970, "stop", 110968), (111700, "target", 111600),
                                 (111200, "clock", 111198)):
            engine = position()
            result = engine.push(quote(3, PART.liquidate_ms, bid))
            self.assertEqual([(f.kind, f.price) for f in result.fills], [(kind, price)])
            self.assertEqual(result.update.exited, (22,))
            self.assertFalse(engine.state.occupied)
        engine = position()
        old = engine.push(quote(3, 850001, 111090, source=849999))
        self.assertFalse(old.fills)
        closing = engine.push(quote(4, 850002, 111100))
        self.assertEqual(closing.actions, ("clock",))

    def test_ambiguous_close_start_only_matters_for_survivors(self):
        for bid, result in ((110900, "stop"), (111700, "target"), (111090, None)):
            engine = position()
            tick = replace(quote(3, 850002, bid, source=850000), source_error_ms=1)
            if result:
                self.assertEqual(engine.push(tick).actions, (result,))
                self.assertFalse(engine.state.held)
            else:
                with self.assertRaisesRegex(InputError, "ambiguous-liquidation"):
                    engine.push(tick)
                self.assertTrue(engine.halted)
                self.assertEqual(engine.state.held, 22)

    def test_split_before_forced_residual_and_no_duplicate(self):
        engine = position("CL-A", CL)
        observed = quote(3, 850000, 111300)
        result = engine.push(observed)
        self.assertEqual([(f.kind, f.price, f.steps) for f in result.fills],
                         [("first", 111287, 11), ("clock", 111298, 11)])
        self.assertEqual((result.update.fees, engine.state.cash), (F("0.77"), F("10041.91")))
        self.assertIsNone(engine.push(observed))
        self.assertFalse(engine.push(quote(4, 850001, 111450)).fills)
        self.assertEqual(engine.state.cash, result.update.state.cash)

    def test_missing_close_never_uses_the_next_quote(self):
        for at in (PART.end_ms, PART.end_ms + 1, PART.end_ms + 86400000):
            engine = position()
            engine.push(replace(quote(3, 850001, 111050), tradeable=False))
            missing = engine.push(quote(4, at, 111800))
            self.assertEqual((missing.actions, missing.fills), (("unresolved",), ()))
            self.assertIsInstance(missing.update.step.event, Clock)
            self.assertEqual(missing.update.step.event.receipt_ms, PART.end_ms)
            self.assertEqual((engine.state.held, engine.state.stop, engine.state.equity),
                             (22, 110979, None))
            self.assertTrue(engine.halted)
            with self.assertRaises(InputError):
                engine.require_complete()

    def test_local_closes_use_their_own_civil_date(self):
        for policy, zone in (("ICT-D", NY), ("TM-E", LONDON)):
            start = civil_ms(DAY, time(8, 30), zone)
            close = civil_ms(DAY, time(16), zone)
            end = close + 3600000
            for offset, expected in ((0, "clock"), (899999, "clock"), (900000, "unresolved")):
                engine = sim(policy, part=Partition(end - 2, end - 1, end),
                             days=(Session(DAY, start, end),))
                signal = replace(MARKET, expires_ms=close)
                engine.push(Clock(seq=1, order=1, receipt_ms=start), signals=(signal,))
                engine.push(quote(1, start + 2001, 111090))
                self.assertTrue(engine.state.held)
                self.assertFalse(engine.push(quote(2, close - 1, 111200)).fills)
                result = engine.push(quote(3, close + offset, 111200))
                self.assertEqual(result.actions, (expected,))
                self.assertEqual(engine.state.equity is None, expected == "unresolved")

    def test_closure_blocks_new_risk_preserves_stop(self):
        days = (Session(DAY, 0, 300000), Session(date(2026, 3, 13), 600000, 900000))
        for at in (300000, 350000, 599999):
            engine = sim(days=days)
            blocked = engine.push(Clock(seq=1, order=1, receipt_ms=at), signals=(BUY,))
            self.assertEqual((blocked.blocked, blocked.vetoes), ((1,), ("closure",)))
            self.assertFalse(engine.push(quote(1, 600010, 111140)).fills)
            self.assertFalse(engine.state.occupied)
        for filled in (False, True):
            engine = sim(days=days)
            engine.push(Clock(seq=1, order=1, receipt_ms=0), signals=(BUY,))
            engine.push(quote(1, 2001, 111140))
            engine.push(quote(2, 2002, 111070 if filled else 111140))
            result = engine.push(quote(3, 600000, 110900))
            self.assertEqual(result.actions, ("stop",) if filled else ("expire",))
            self.assertFalse(engine.state.occupied)

    def test_tm_weekly_claim_waits_for_regular_reopen(self):
        days = sessions(date(2026, 3, 2), 2)
        start, end = days[0].start_ms, days[-1].end_ms
        engine = Simulator("TM-A", "base", sessions=days, frames=("TM_W1",),
                           known_ms=start - 1, partition=Partition(end - 2, end - 1, end))
        for i, day in enumerate(days[:5], 1):
            engine.push(quote(i, day.start_ms, 111090, order=i))
        close, reopen = days[4].end_ms, days[5].start_ms
        signal = replace(MARKET, frame="TM_W1", expires_ms=reopen + 3600000)
        row = engine.push(Watermark(seq=6, order=6, until_ms=close, receipt_ms=close),
                          signals=(signal,))
        self.assertEqual(row.actions, ("roll", "publish-TM_W1", "claim"))
        self.assertEqual(row.active.ready_ms, close + 2000)
        fill = engine.push(quote(7, reopen, 111090, order=7))
        self.assertEqual(fill.fills[0].price, 111102)

    def test_complete_requires_flat_and_proof_inside_partition(self):
        for delay in (0, 1, 86400000):
            engine = waiting()
            engine.push(quote(1, 2001, 111140))
            engine.push(quote(2, 300000, 111070))
            engine.push(quote(3, 600000, 111100))
            engine.push(quote(4, 850000, 111090))
            self.assertFalse(engine.complete)
            proof = Watermark(seq=5, order=6, until_ms=900000, receipt_ms=900000 + delay)
            if delay:
                before = engine.state
                with self.assertRaisesRegex(InputError, "outside-partition"):
                    engine.push(proof)
                self.assertEqual(engine.state, before)
            else:
                final = engine.push(proof)
                self.assertEqual(len(final.publication.bars), 3)
                engine.require_complete()
                self.assertTrue(engine.complete)
                with self.assertRaisesRegex(InputError, "sealed"):
                    engine.push(proof)
        engine = position()
        with self.assertRaisesRegex(InputError, "incomplete-simulation"):
            engine.require_complete()
        self.assertEqual(engine.state.held, 22)
