"""S18. Friday proof, first eligible Sunday quote and the cost of holding TM-A."""

from dataclasses import replace
from datetime import date
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError, Quote
from forex_demo_lab.program23.fourth import Candidate
from forex_demo_lab.program23.fourth_review import run

from .week_tapes import BASE, HOUR, MONDAY, fixture, reopen


def account(profile="base", **options):
    return run(*fixture(**options), "TM-A", profile)


class OpeningTests(unittest.TestCase):
    def test_a05_lost_swing_or_spent_target_survives_no_recovery(self):
        for short in (False, True):
            for publication in (None, -500, 1000):
                for bid, why in ((1090, "lost-level"), (1100, "lost-level"),
                                 (1900, "target-spent")):
                    changes = ((0, bid, 10), (1, 1140, 10), (4000, 1140, 10))
                    book = account(publication=publication, short=short, overrides=changes)
                    trade = book.outcomes[0]
                    self.assertEqual(trade.reason, why)
                    self.assertEqual((book.state.cash, trade.fills), (10000, ()))
                    if publication == 1000:
                        self.assertIsNone(trade.signal)
                        witness = trade.path.witness
                    else:
                        self.assertIsNotNone(trade.signal)
                        witness = trade.decision
                    self.assertEqual(witness.source_ms, reopen())
                    self.assertFalse(any(r.execution.fills for r in book.rows))

    def test_a06_first_actionable_quote_reprices_room_once(self):
        for short in (False, True):
            for bid, spread, reason in ((1800, 10, "room"), (1140, 16, "spread")):
                result = account(short=short, overrides=((0, bid, spread),))
                item = result.outcomes[0]
                self.assertEqual(item.reason, reason)
                self.assertEqual(item.decision.source_ms, reopen())
                self.assertGreater(item.decision.source_ms, item.path.week.published_ms)
                self.assertEqual(item.path.week.close, BASE + (1850 if short else 1150))
                self.assertFalse(item.entry or result.state.occupied)
                self.assertEqual((result.state.cash, result.state.fees), (10000, 0))

    def test_worked_entry_at_first_regular_quote_after_both_offset_changes(self):
        for monday, profile, long, short_price, qty, risk, net in (
                (MONDAY, "base", 1152, 1858, 22, "24.64", "163.02"),
                (date(2000, 10, 23), "adverse", 1155, 1855, 20, "24.20", "147.00")):
            for short in (False, True):
                book = account(profile, monday=monday, short=short,
                               warmup=120 if not short and profile == "base" else 5)
                item = book.outcomes[0]
                opening = reopen(monday)
                self.assertEqual(item.reason, "target")
                self.assertEqual(item.entry.source_ms, opening)
                self.assertEqual(item.signal.expires_ms, opening + HOUR)
                self.assertEqual(item.ready_ms, item.path.week.end_ms + 3000)
                self.assertLess(item.ready_ms, opening)
                self.assertEqual(item.terms.plan.entry, BASE + (short_price if short else long))
                self.assertEqual(item.terms.plan.stop, BASE + (1961 if short else 1049))
                self.assertEqual(item.terms.target, BASE + (1110 if short else 1900))
                self.assertEqual((item.size.steps, item.size.risk), (qty, F(risk)))
                self.assertEqual((item.net, item.carry), (F(net), 0))
                self.assertEqual(sum(d.change for d in book.days), item.net)
                self.assertEqual(book.rows[item.entry.order - 1].execution.actions,
                                 ("roll", "roll", "entry", "protect"))

    def test_publication_after_open_has_its_own_strict_delay_and_no_extra_hour(self):
        item = account(publication=0).outcomes[0]
        self.assertEqual(item.ready_ms, reopen() + 2000)
        self.assertEqual(item.entry.source_ms, reopen() + 3000)
        for lead in (2001, 2002):
            changes = ((HOUR - 1, 1140, 10), (HOUR, 1140, 10))
            result = account(publication=HOUR - lead, overrides=changes, exit_ms=HOUR + 1)
            item = result.outcomes[0]
            self.assertEqual(item.signal.expires_ms, reopen() + HOUR)
            if lead == 2001:
                self.assertEqual((item.reason, item.entry), ("deadline", None))
                self.assertEqual(item.decision.source_ms, reopen() + HOUR)
            else:
                self.assertEqual(item.entry.source_ms, reopen() + HOUR - 1)

    def test_earlier_partition_and_ambiguous_readiness(self):
        study, tape = fixture(publication=0)
        stop = reopen() + 3000
        limited = replace(study, partition=replace(study.partition, last_entry_ms=stop))
        missed = run(limited, tape, "TM-A", "base").outcomes[0]
        self.assertEqual((missed.reason, missed.entry), ("deadline", None))
        self.assertEqual(missed.decision.source_ms, stop)
        engine = Candidate(study, "TM-A", "base")
        for event in tape:
            if type(event) is Quote and event.source_ms == stop:
                event = replace(event, source_ms=stop - 999, source_error_ms=1)
                with self.assertRaisesRegex(InputError, "ambiguous-readiness"):
                    engine.push(event)
                break
            engine.push(event)
        self.assertTrue(engine.halted)
        self.assertFalse(engine.state.held)
        with self.assertRaisesRegex(InputError, "inactive-f4"):
            engine.finish()

    def test_x12_gap_past_objective_caps_fill_and_peak(self):
        for short in (False, True):
            book = account(short=short, outcome="jump")
            item = book.outcomes[0]
            self.assertEqual(item.exit.bid, BASE + (900 if short else 2100))
            self.assertEqual(item.fills[-1].price, BASE + (1110 if short else 1900))
            self.assertEqual(book.state.peak, F("10163.02"))
            self.assertEqual(max(r.update.state.peak for r in book.rows), book.state.cash)
            ordinary = account(short=short)
            self.assertEqual((book.days, book.state.cash), (ordinary.days, ordinary.state.cash))

    def test_two_r_equality_uses_slipped_market_price(self):
        history = ((-2, (1500, 1901, 1250, 1500)),)
        equal = account(history=history, overrides=((0, 1321, 10),), outcome="jump").outcomes[0]
        self.assertEqual((equal.room, equal.fills[0].price), (2, BASE + 1333))
        below = account(history=history, overrides=((0, 1322, 10),)).outcomes[0]
        self.assertEqual((below.reason, below.entry), ("room", None))

    def test_stop_gap_and_triple_carry_survive_weekend(self):
        for short, carry in ((False, "4.62"), (True, "2.31")):
            normal = account(short=short, outcome="stop").outcomes[0]
            self.assertEqual(normal.net, -F("24.64"))
            book = account(short=short, outcome="gap", exit_ms=7 * 24 * HOUR, extra=1)
            item = book.outcomes[0]
            self.assertEqual((item.reason, item.weekly_closes), ("stop", 1))
            self.assertEqual(item.fills[-1].price, BASE + (2012 if short else 998))
            self.assertEqual(item.carry, F(carry))
            self.assertEqual(item.net, -F("35.42") - F(carry))
            self.assertEqual(sum(d.change for d in book.days), item.net)
            charged = [b.carry for r in book.rows for b in r.update.boundaries if b.carry]
            self.assertEqual(sorted(charged), [F(carry) / 7] * 4 + [3 * F(carry) / 7])
        clock = account(outcome="clock").outcomes[0]
        self.assertEqual((clock.reason, clock.carry, clock.net), ("clock", F("3.96"), F("48.62")))

    def test_later_weekly_signal_is_visible_but_cannot_add_units(self):
        # Week two makes a fresh 1110 low, confirmed at week three's end.
        # Week four tests it while the first trade's stop at 1049 stays intact.
        day = 24 * HOUR
        changes = ((9 * day, 1110, 10), (23 * day, 1080, 10))
        book = account(outcome="clock", extra=4, overrides=changes)
        first, other = (o for o in book.outcomes if o.signal)
        self.assertEqual((first.reason, first.weekly_closes), ("clock", 4))
        self.assertEqual((other.path.low.level, other.path.week.low), (BASE + 1110, BASE + 1080))
        self.assertEqual((other.reason, other.fills, other.net), ("occupied", (), 0))
        self.assertEqual([f.kind for r in book.rows for f in r.execution.fills], ["entry", "clock"])
        self.assertEqual(max(r.update.state.held for r in book.rows), 22)
