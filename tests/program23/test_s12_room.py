"""Independent ICT-C room, missed return, cost and causality witnesses."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import InputError
from forex_demo_lab.program23.silver import Silver
from forex_demo_lab.program23.silver_review import assess

from .ict_tapes import BASE, WALK, at, bars, fixture, shape


def evaluate(quotes, proofs=((at(10, 15), 1000),), *, profile="base", **kw):
    return assess(*fixture(quotes=quotes, proofs=proofs, **kw), "ICT-C", profile)


class RoomTests(unittest.TestCase):
    def test_c03_first_aligned_gap_consumes_before_sizing(self):
        first = bars(at(10), shape(1851, 1777))
        second = bars(at(10, 20), shape(1800, 1730))
        quotes = first + second + ((at(10, 35, 4000), 1830, 10), (at(10, 36), 1790, 10))
        # In a single late batch or two releases the first 149 cannot be replaced.
        for proofs in (((at(10, 35), 1000),), ((at(10, 15), 1000), (at(10, 35), 1000))):
            r = evaluate(quotes, proofs)
            hour = r.windows[-2]
            self.assertEqual((hour.attempt.chart_room, hour.reason), (149, "chart-room"))
            self.assertTrue(any(g.near == BASE + 1800 and reason == "already-selected"
                                for row in r.rows for g, reason in row.ignored))
            self.assertFalse(any(row.update.state.occupied for row in r.rows))
        for anchor, reason in ((1775, "room"), (1776, "target")):
            report = evaluate(bars(at(10), shape(1850, anchor)) + (
                (at(10, 15, 4000), 1880, 10), (at(10, 16), 1840, 10), (at(10, 17), 2000, 10)))
            hour = report.windows[-2]
            self.assertEqual((hour.attempt.chart_room, hour.room.reward, hour.reason),
                             (150, 150, reason))
            self.assertEqual(hour.room.distance, 1851 - anchor)

    def test_c04_actual_distance_and_reward_after_spread(self):
        quotes = bars(at(10), shape(1840, 1761)) + (
            (at(10, 15, 4000), 1870, 10), (at(10, 15, 4001), 1870, 1), (at(10, 16), 1830, 10))
        long = evaluate(quotes).windows[-2]
        short = evaluate(quotes, short=True).windows[-2]
        self.assertEqual(long.attempt.chart_room, short.attempt.chart_room)
        self.assertEqual((long.room.distance, long.room.reward, long.reason), (80, 160, "clock"))
        self.assertEqual((short.attempt.chart_room, short.room.distance, short.room.reward),
                         (160, 90, 150))
        self.assertEqual((short.reason, short.entry, short.steps), ("room", None, 0))

    def test_missed_first_hour_reprices_remaining_room_independently(self):
        quotes = (bars(at(3), WALK) + ((at(3, 15, 1000), 1450, 10),)
                  + bars(at(3, 20), WALK) + bars(at(10), shape(1851, 1777))
                  + bars(at(14), shape(1850, 1776)) + (
                      (at(14, 15, 4000), 1880, 10), (at(14, 16), 1840, 10)))
        proofs = tuple((at(h, m), 1000) for h, m in ((3, 15), (3, 35), (10, 15), (14, 15)))
        report = evaluate(quotes, proofs)
        first, next_hour, last = report.windows[-3:]
        self.assertEqual([h.reason for h in (first, next_hour, last)],
                         ["missed-entry", "chart-room", "clock"])
        self.assertEqual([h.attempt.chart_room for h in (first, next_hour, last)], [550, 149, 150])
        self.assertEqual(len({h.plan.key for h in (first, next_hour, last)}), 1)
        self.assertEqual((last.room.distance, last.room.reward), (75, 150))
        self.assertFalse(first.room or next_hour.room)
        self.assertTrue(any(reason == "already-selected" for row in report.rows
                            for _, reason in row.ignored))

    def test_walkthrough_and_translated_mirror(self):
        for short, cost, stop, target, qty, risk, net in (
                (False, "base", 1319, 2000, 17, "23.80", "92.31"),
                (False, "adverse", 1319, 2000, 17, "24.82", "91.80"),
                (True, "base", 1691, 1010, 16, "24.00", "85.28"),
                (True, "adverse", 1691, 1010, 16, "24.96", "84.80")):
            quotes = bars(at(10), WALK) + ((at(10, 15, 4000), 1490, 10),
                                           (at(10, 16), 1440, 10), (at(11, 20), 2010, 10))
            r = evaluate(quotes, profile=cost, short=short, reference=(2000, 800, 1700))
            h = r.windows[-2]
            self.assertEqual(h.attempt.gap.near, BASE + (1550 if short else 1450))
            self.assertEqual((h.room.stop, h.room.objective), (BASE + stop, BASE + target))
            armed = r.rows[h.room.quote.order - 1]
            self.assertEqual((armed.update.state.reserved_risk, h.steps), (F(risk), qty))
            self.assertEqual((h.reason, h.net, r.state.cash), ("target", F(net), 10000 + F(net)))

    def test_active_bid_only_bounce_keeps_limit(self):
        r = evaluate(bars(at(10), WALK) + (
            (at(10, 15, 4000), 1490, 10), (at(10, 16), 1450, 10),
            (at(10, 17), 1460, 10), (at(10, 50), 1430, 20)))
        h = r.windows[-2]
        self.assertEqual((h.entry.ask, h.entry.bid), (BASE + 1450, BASE + 1430))
        self.assertEqual(h.entry.source_ms - h.window.start_ms, at(0, 50))
        self.assertEqual(h.reason, "clock")

    def test_in_partition_plan_and_target_consumed_during_proof_delay(self):
        study, tape = fixture(quotes=((at(-8, 1), 2000, 10), (at(-8, 2), 1400, 10))
                              + bars(at(10), WALK), plan_delay=at(0, 3),
                              proofs=((at(10, 15), 100),))
        valid = assess(study, tape, "ICT-C", "base")
        self.assertEqual(valid.windows[-2].reason, "target-spent")
        reached, = (q for row in valid.rows for _, q in row.touches)
        self.assertLess(reached.receipt_ms, valid.windows[-2].plan.published_ms)
        late = replace(study, funded_ms=valid.windows[-2].plan.start_ms + 1)
        invalid = assess(late, tape, "ICT-C", "base")
        self.assertEqual(invalid.windows[-2].reason, "outside-partition")

    def test_fault_and_duplicate_are_distinct(self):
        study, tape = fixture(quotes=bars(at(10), WALK), proofs=((at(10, 15), 100),))
        run = Silver(study)
        for event in tape:
            row = run.push(event)
            if row.attempts:
                self.assertIsNone(run.push(event))
                key = row.attempts[0].key
                object.__setattr__(row.attempts[0].gap, "near", 1)
                # The key identifies the source triple, independently of derived prices.
                self.assertEqual(row.attempts[0].key, key)
                object.__setattr__(row.attempts[0].gap.bars[-1], "prefix_digest", "other")
                self.assertNotEqual(row.attempts[0].key, key)
                self.assertEqual(run.active.signal.limit, BASE + 1450)
                with self.assertRaises(InputError):
                    run.push(replace(event, until_ms=event.until_ms - 1))
                self.assertTrue(run.halted)
                break
        else:
            self.fail("missing attempt")

    def test_uncertain_optional_map_never_gates_a_timed_gap(self):
        study, tape = fixture(quotes=((at(8, 30, 3), 1400, 10),) + bars(at(10)) + (
            (at(10, 15, 4000), 1490, 10), (at(10, 16), 1440, 10), (at(10, 30), 1319, 10)),
            proofs=((at(8, 25), 300000), (at(10, 15), 1000)))
        changed = tuple(replace(e, receipt_error_ms=1) if getattr(e, "until_ms", None)
                        == e.receipt_ms - 300000 else e for e in tape)
        self.assertNotEqual(changed, tape)
        report = assess(study, changed, "ICT-C", "base")
        hour = report.windows[-2]
        self.assertIsNone(hour.context.raid)
        self.assertIsNone(hour.context.close_beyond_k)
        self.assertEqual((hour.reason, report.state.cash), ("stop", F("9976.20")))

    def test_next_plan_checks_the_prior_close_before_its_proof(self):
        from datetime import timedelta
        from .ict_tapes import DAY

        # Tuesday H/L/Z = 1550/1319/1500. Keep Tuesday's funded stop
        # independent of Wednesday's pre-proof target contact.
        wednesday, next_tape = fixture(day=DAY + timedelta(days=1), quotes=(
            bars(at(10), shape(1340, 1291)) + ((at(10, 15, 4000), 1370, 10),
                                               (at(10, 16), 1330, 10), (at(11), 1550, 10))),
            proofs=((at(10, 15), 1000),))
        # Floor 9976.20 / 400 / (50 + 2 + 7) to 0.42 lots, then earn 210 less 7 per lot.
        win = F("9976.20") + F(".42") * (210 - 7)
        for mark, reason, ending in ((1549, "target", win), (1550, "target-spent", F("9976.20"))):
            study, tape = fixture(quotes=bars(at(10), WALK) + (
                (at(10, 15, 4000), 1490, 10), (at(10, 16), 1440, 10),
                (at(10, 30), 1319, 10), (at(15, 55), 1500, 10),
                (at(16), mark, 10), (at(16, 5), 1400, 10)),
                proofs=((at(10, 15), 1000), (at(16), 100)))
            extra = (e for e in next_tape if e.receipt_ms >= study.partition.end_ms)
            entire = tape + tuple(replace(e, order=i, seq=i)
                                  for i, e in enumerate(extra, len(tape) + 1))
            joined = replace(study, sessions=study.sessions + wednesday.sessions[-1:],
                             partition=wednesday.partition)
            report = assess(joined, entire, "ICT-C", "base")
            self.assertEqual(report.windows[-5].reason, "stop")
            self.assertEqual(report.windows[-2].plan.target, BASE + 1550)
            self.assertEqual(report.windows[-2].reason, reason)
            self.assertEqual(report.state.cash, ending)
