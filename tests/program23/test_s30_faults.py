"""G4. Exercise the integrated detectors on local invented mutations only."""

from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from forex_demo_lab.program23 import (
    Clock, InputError, Quote, dispatch, funding, inference, outcomes, pivots,
    postings, raid_review, reporting, study,
)
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.checkpoint import Checkpoint, Delivery, RecoveryError
from forex_demo_lab.program23.simulation import Simulator

from . import peer_tapes, raid_tapes
from .g3_ledger import audit
from .test_s06_pivots import candle
from .test_s09_equivalence import ledger
from .test_s09_latch import witness


def replay(plan, tape):
    sim = plan.build()
    return tuple(d.apply(sim) for d in tape)


def verify(plan, tape, rows):
    return audit(plan.policy, plan.profile, rows, events=tuple(d.event for d in tape))


def check_split(available, reserved):
    # CL-A base witness only. USD 111.095 margin + 0.035 opening fee per step.
    # Risk allows 22 steps. Enumerate legal even quantities in thousandths of USD.
    legal = max(n for n in range(0, 23, 2) if 111130 * n <= 1000 * available)
    if reserved != legal:
        raise AssertionError(f"capacity expected {legal} steps, reserved {reserved}")


class FaultTests(TestCase):
    def test_later_peer_extension_cannot_rewrite_raid(self):
        panel, eur = raid_tapes.fixture()
        negative = peer_tapes.fixture(panel, "negative")
        primary = raid_review.run(panel, eur, "ICT-A", "base", peer=negative)
        filtered = raid_review.run(panel, eur, "ICT-H", "base", peer=negative)
        cutoff = primary.outcomes[-1].published_ms
        self.assertTrue(primary.outcomes[-1].fills)
        verdict = filtered.outcomes[-1].peer
        self.assertEqual((verdict.status, verdict.cutoff_ms), ("negative", cutoff))
        self.assertTrue(filtered.comparable)
        self.assertFalse(filtered.outcomes[-1].signal)

        # Move a later low strictly through the pound reference, preserving spread.
        tape = list(negative.tape)
        i = next(i for i, e in enumerate(tape) if type(e) is Quote and e.source_ms > cutoff)
        self.assertGreater(tape[i].receipt_ms, cutoff)
        delta = tape[i].bid - verdict.reference + 1
        self.assertGreater(delta, 0)
        tape[i] = replace(tape[i], bid=tape[i].bid - delta, ask=tape[i].ask - delta)
        changed = replace(negative, tape=tuple(tape))
        for original in (primary, filtered):
            observed = raid_review.run(panel, eur, original.policy, "base", peer=changed)
            self.assertNotEqual(observed.peer_digest, original.peer_digest)
            self.assertTrue(replace(observed, peer_digest=original.peer_digest) == original)

        # A peer delivery outside the approved session invalidates comparison.
        first = tape[0]
        early = panel.sessions[0].start_ms - 1
        self.assertLess(early, first.source_ms)
        shifted = replace(first, source_ms=early, receipt_ms=early)
        feed = replace(negative, tape=(shifted, *negative.tape[1:]))
        unknown = raid_review.run(panel, eur, "ICT-H", "base", peer=feed)
        self.assertFalse(unknown.comparable)
        self.assertEqual(unknown.outcomes[-1].peer.status, "unknown")
        self.assertFalse(unknown.outcomes[-1].signal)

    def test_future_pivot_unavailable_to_visit(self):
        bars = tuple(candle(i, high=170 if i == 2 else 150, delay=5 if i == 4 else 0)
                     for i in range(5))
        cutoff = bars[-1].end_ms + 1
        self.assertEqual(pivots.pivot_checks(bars, "IE", before_ms=cutoff), ())
        actual, = pivots.pivot_checks(bars, "IE", before_ms=cutoff + 5)
        self.assertEqual((actual.kind, actual.level, actual.published_ms),
                         ("high", 170, cutoff + 4))
        self.assertIsNone(pivots.first_visit(actual, (), before_ms=cutoff + 5))

        # Ignore publication lag, using the right neighbor's nominal end instead.
        with patch.object(Bar, "known_before", lambda bar, at: bar.end_ms < at):
            leaked, = pivots.pivot_checks(bars, "IE", before_ms=cutoff)
        self.assertEqual(leaked, actual)
        with self.assertRaisesRegex(InputError, "^unavailable-pivot$"):
            pivots.first_visit(leaked, (), before_ms=cutoff)

    def test_inclusive_source_clock_changes_event_not_cash(self):
        plan, (claim, entry, target) = ledger("market-sale")
        tie = replace(entry.event, source_ms=claim.event.receipt_ms + 2000)
        tape = (claim, replace(entry, event=tie),
                replace(entry, event=replace(entry.event, seq=2, order=3)),
                replace(target, event=replace(target.event, seq=3, order=4)))
        clean = replay(plan, tape)
        self.assertEqual(verify(plan, tape, clean), 4)
        self.assertEqual(clean[-1].update.state.cash, F("10101.85"))
        self.assertEqual((clean[1].actions, clean[2].actions), (("wait",), ("entry", "protect")))

        def inclusive(quote, ready):
            return quote.source_ms >= ready and quote.receipt_ms > ready

        with patch.object(Quote, "ready_after", inclusive):
            bad = replay(plan, tape)
        self.assertEqual(bad[1].actions, ("entry", "protect"))
        self.assertEqual(clean[-1].update.state.cash, bad[-1].update.state.cash)
        with self.assertRaisesRegex(AssertionError, "^IE-A/base event 2 early activation$"):
            verify(plan, tape, bad)

    def test_market_reversed_quote_sides(self):
        prices = dispatch.prices

        def reversed_sides(policy, profile, quote, **kwargs):
            terms, why = prices(policy, profile, quote, **kwargs)
            # Preserve the base two-point slippage, reverse only the side paid.
            wrong = quote.bid + 2 if terms.plan.sign == 1 else quote.ask - 2
            return replace(terms, plan=replace(terms.plan, entry=wrong)), why

        for name, expected in (("market-wednesday", 111108), ("market-sale", 111502)):
            with self.subTest(name=name):
                plan, tape = ledger(name)
                clean = replay(plan, tape)
                self.assertEqual(verify(plan, tape, clean), len(tape))
                self.assertEqual(clean[1].fills[0].price, expected)
                sim = plan.build()
                tape[0].apply(sim)
                with patch.object(dispatch, "prices", reversed_sides):
                    with self.assertRaisesRegex(InputError, "^invalid-market-price$"):
                        tape[1].apply(sim)
                self.assertTrue(sim.halted)
                self.assertEqual((sim.state.cash, sim.state.held), (10000, 0))

    def test_deleted_wednesday_financing(self):
        plan, tape = ledger("market-wednesday")
        clean = replay(plan, tape)
        self.assertEqual(verify(plan, tape, clean), 5)
        self.assertEqual(clean[2].update.carry, F("1.89"))
        advance = funding.advance

        def erase(state, day, rates):
            new, _ = advance(state, day, replace(rates, long=F(0)))
            return new, ()

        with patch.object(funding, "advance", erase):
            bad = replay(plan, tape)
        self.assertEqual(bad[2].update.boundaries, ())
        self.assertEqual(bad[-1].update.state.cash - clean[-1].update.state.cash, F("1.89"))
        missing = "^IE-A/base event 3 midnights expected 1, observed 0$"
        with self.assertRaisesRegex(AssertionError, missing):
            verify(plan, tape, bad)

    def test_bypassed_split_margin(self):
        plan, tape = ledger("fill-before-high")
        size = postings.size

        def ignore_capacity(*args, **kwargs):
            return size(*args, **dict(kwargs, free=None))

        for free, expected in ((F("111.13"), 0), (F("333.39"), 2)):
            with self.subTest(free=free):
                activation = (tape[0], replace(tape[1], free=free))
                clean = replay(plan, activation)[1].update
                check_split(free, clean.state.reserved)
                self.assertEqual(clean.state.reserved, expected)
                with patch.object(postings, "size", ignore_capacity):
                    bad = replay(plan, activation)[1].update
                self.assertEqual(bad.state.reserved, 22)
                reason = f"^capacity expected {expected} steps, reserved 22$"
                with self.assertRaisesRegex(AssertionError, reason):
                    check_split(free, bad.state.reserved)

    def test_spent_signal_rejected_by_funding_book(self):
        plan, tape = ledger("fill-before-high")
        retry = Delivery(Clock(seq=2, order=7, receipt_ms=tape[-1].event.receipt_ms + 1),
                         signals=tape[0].signals)
        clean = replay(plan, (*tape, retry))[-1]
        self.assertEqual((clean.selected, clean.blocked), (None, (1,)))
        sim = plan.build()
        for d in tape:
            d.apply(sim)
        self.assertFalse(sim.state.occupied)
        self.assertEqual(sim._consumed, {1})
        sim._consumed.clear()
        bad = retry.apply(sim)
        self.assertEqual((bad.selected, bad.update.rejection, bad.blocked), (1, "consumed", (1,)))
        self.assertFalse(bad.fills or sim.state.occupied)
        self.assertEqual(sim.state, clean.update.state)

    def test_pause_cleared_on_restore(self):
        folder = Path(self.enterContext(TemporaryDirectory(dir="/tmp")))
        args = folder, *witness("CL-A", close=False)
        with Checkpoint.create(*args) as cp:
            cp.advance(14)
            tip, original = cp.digest, cp.state
            self.assertEqual((original.equity, original.held, original.paused), (9960, 10, True))
        push = Simulator.push

        def clear_pause(sim, *args, **kwargs):
            row = push(sim, *args, **kwargs)
            if sim.state.paused and sim.state.equity == 9960:
                # Keep the public and internal states consistent with each other.
                sim._book._state = replace(sim.state, paused=False)
                return replace(row, update=replace(row.update, state=sim.state))
            return row

        with patch.object(Simulator, "push", clear_pause):
            with self.assertRaisesRegex(RecoveryError, "^replay-mismatch$"):
                with Checkpoint.resume(*args, expected_tip=tip):
                    self.fail("unlatched residual admitted")
        with Checkpoint.resume(*args, expected_tip=tip) as cp:
            self.assertEqual((cp.digest, cp.state), (tip, original))
            cp.advance(1)
            self.assertIsNone(cp.results[-1])
            self.assertEqual(cp.state, original)

    def test_failed_question_removed_from_holm_and_report(self):
        calendar = study.Calendar("validation", (4, 5))
        ledgers = tuple(outcomes.example(p, "validation", "adverse", calendar.days,
                                         (1, -1) if p in study.CANDIDATES else (0, 0))
                        for p in study.CORE)
        damaged = tuple(replace(row, outage_days=(5,)) if row.policy == "ICT-A0" else row
                        for row in ledgers)
        report = study.build(calendar, damaged)
        self.assertTrue(reporting.machine(report))
        key = "ICT-A>ICT-A0"
        failed, = (q for q in report.questions if q.id == key)
        self.assertEqual(failed.reason, "ICT-A0/invalid/unobserved-prices")
        self.assertEqual(len(report.questions), 57)
        self.assertEqual(tuple(r.block for r in report.runs), (20, 5, 60))
        for run in report.runs:
            # 46 CASH/C00 pairs plus six surviving comparisons against idle
            # matched policies vary. Four candidate pairs have identical marks.
            self.assertEqual(sum(r.status == "tested" for r in run.results), 52)
            self.assertEqual({r.id for r in run.results if r.status == "zero-variance"},
                             {"JEA-B>JEA-A", "IE-B>IE-A", "IE-C>IE-A", "ICT-H>ICT-A"})
            missing, = (r for r in run.results if r.status == "missing")
            self.assertEqual((missing.id, missing.p, missing.reject), (key, 1, False))
            probabilities = {r.id: r.p for r in run.results}
            self.assertEqual(len(inference.holm(probabilities)), 57)
            del probabilities[key]
            with self.assertRaisesRegex(InputError, "^invalid-inference-slots$"):
                inference.holm(probabilities)
            shortened = replace(run, results=tuple(r for r in run.results if r.id != key))
            runs = tuple(shortened if x is run else x for x in report.runs)
            with self.assertRaisesRegex(InputError, "^incomplete-report$"):
                reporting.machine(replace(report, runs=runs))
        dropped = tuple(q for q in report.questions if q.id != key)
        with self.assertRaisesRegex(InputError, "^incomplete-report$"):
            reporting.machine(replace(report, questions=dropped))
