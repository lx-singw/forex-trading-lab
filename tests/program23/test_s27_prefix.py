"""S27. Causality on invented, executable paths for all 30 educator policies."""

from copy import deepcopy
from dataclasses import replace
import unittest

from forex_demo_lab.program23 import InputError, Quote
from forex_demo_lab.program23.evidence import encode

from . import confirm_tapes, turtle_tapes, week_tapes
from .g3_tapes import POLICIES, candidate, fixture


def _alternate(tape, direction):
    """Change every later quote. Preserve identities, clocks, spreads and proof schedule."""
    last = next(e for e in reversed(tape) if isinstance(e, Quote))
    for e in tape:
        if isinstance(e, Quote):
            # Move through the original risk side. Also force a different terminal high.
            shift = 5000 if e is last else -2000 * direction
            yield replace(e, bid=e.bid + shift, ask=e.ask + shift)
        else:
            yield e


def _decisive(row):
    x = row.execution
    return (x.signals or x.prior != x.active or x.fills or row.update.carry
            or x.vetoes or row.update.rejection)


class PrefixTests(unittest.TestCase):
    def check_path(self, policy, source, *, financing=False):
        study, tape = source
        run = candidate(policy, study, "base")
        start = next(i for i, e in enumerate(tape) if e.receipt_ms >= study.funded_ms)
        # Both continuations start from exactly the same invented warmup.
        warm = tuple(run.push(e) for e in tape[:start])
        frozen = tuple(encode(row) for row in warm)
        tape = tape[start:]
        reference = deepcopy(run)
        rows = tuple(reference.push(e) for e in tape)
        final = reference.finish()
        self.assertFalse(final.occupied)
        self.assertGreater(final.fees, 0)
        if financing:
            self.assertNotEqual(final.carry, 0)
        direction = next(s.sign for r in rows for s in r.execution.signals)
        self.assertTrue(any(r.update.entered for r in rows))
        cuts = {i for i, r in enumerate(rows, 1) if _decisive(r)}
        self.assertGreaterEqual(len(cuts), 3)

        # A publishes the H4 parent. B also has its own M15 execution chart.
        forming = {
            "JEA-A": ("H4", confirm_tapes.E, confirm_tapes.E - 2 * confirm_tapes.HOUR),
            "JEA-B": ("M15", confirm_tapes.T + confirm_tapes.M15, confirm_tapes.T + 10000),
        }
        if policy in forming:
            frame, end, first_change = forming[policy]
            pending = next(i for i, e in enumerate(tape) if e.receipt_ms >= first_change)
            cuts.add(pending)

        prior = []
        changed_cash = False
        for i, event in enumerate(tape, 1):
            prior.append(run.push(event))
            if i not in cuts:
                continue
            branch, run = run, deepcopy(run)
            with self.subTest(cutoff=event.order):
                # Snapshot a truncated delivery without any end-of-file actions.
                self.assertEqual((run.state, run.active),
                                 (rows[i - 1].update.state, rows[i - 1].execution.active))
                self.assertIsNone(branch.push(event))
                suffix = tuple(branch.push(e) for e in _alternate(tape[i:], direction))
                alternate = branch.finish()
                self.assertFalse(alternate.occupied)
                changed_cash |= alternate.cash != final.cash
                self.assertNotEqual(suffix[-1].update.step.prefix_digest,
                                    rows[-1].update.step.prefix_digest)
                if policy.startswith("ICT-"):
                    bars = (b for r in suffix for b in r.execution.publication.bars)
                    self.assertGreater(max(b.high for b in bars),
                                       max(e.bid for e in tape if isinstance(e, Quote)))
                if policy in forming and i == pending:
                    self.check_forming_bar(frame, end, rows[:i], rows[i:], suffix)
        self.assertTrue(changed_cash, "at least one changed future must change settlement")
        self.assertEqual(run.finish(), final)
        # Re-encode the receipts retained across each changed future. This checks
        # all fields including chart provenance, reasons, marks, fees and intents.
        for expected, actual in zip(frozen, warm, strict=True):
            self.assertTrue(expected == encode(actual), actual.update.step.order)
        for expected, actual in zip(rows, prior, strict=True):
            self.assertTrue(encode(expected) == encode(actual), actual.update.step.order)

    def check_forming_bar(self, frame, end, prior, original, alternate):
        def final_candle(rows):
            return [b for r in rows for b in r.execution.publication.bars
                    if b.frame == frame and b.end_ms == end]

        self.assertFalse(final_candle(prior))
        before, = final_candle(original)
        after, = final_candle(alternate)
        self.assertEqual((before.open, before.published_ms), (after.open, after.published_ms))
        self.assertNotEqual((before.low, before.close), (after.low, after.close))

    def educator(self, prefix, count):
        policies = [p for p in POLICIES if p.startswith(prefix + "-")]
        self.assertEqual(len(policies), count)
        for policy in policies:
            with self.subTest(policy=policy):
                self.check_path(policy, fixture(policy))

    def test_cl_s10_truncated_and_replaced_suffixes(self):
        self.educator("CL", 3)

    def test_jea_g12_changed_suffix_and_unfinished_h4(self):
        self.educator("JEA", 4)

    def test_ie_v01_successive_decision_prefixes(self):
        self.educator("IE", 4)

    def test_tm_v01_references_charges_and_fills(self):
        self.educator("TM", 7)
        weekend = week_tapes.fixture(extra=1, outcome="gap", exit_ms=7 * 24 * week_tapes.HOUR)
        self.check_path("TM-A", weekend, financing=True)

    def test_ict_v01_changed_bars_and_terminal_high(self):
        self.educator("ICT", 12)


def _ordered_breach(first, second):
    """Two explicitly sequenced bids in the same millisecond of the raid."""
    stamp = turtle_tapes.midnight() + turtle_tapes.BREACH
    study, tape = turtle_tapes.fixture(overrides=((turtle_tapes.BREACH, first, 10),))
    index = next(i for i, e in enumerate(tape) if e.receipt_ms == stamp)
    extra = replace(tape[index], bid=turtle_tapes.BASE + second, ask=turtle_tapes.BASE + second + 10)
    events = tape[:index + 1] + (extra,) + tape[index + 1:]
    return study, tuple(replace(e, seq=i, order=i) for i, e in enumerate(events, 1)), index


class IdentityTests(unittest.TestCase):
    def test_ict_q12_same_ohlc_opposite_order_changes_eligibility(self):
        def play(first, second):
            study, tape, index = _ordered_breach(first, second)
            a, b = tape[index:index + 2]
            self.assertEqual((a.source_ms, a.receipt_ms), (b.source_ms, b.receipt_ms))
            self.assertNotEqual(a.key, b.key)
            run = candidate("ICT-G", study, "base")
            rows = tuple(run.push(e) for e in tape)
            final = run.finish()
            self.assertFalse(final.occupied)
            bars = [(bar.frame, bar.start_ms, bar.open, bar.high, bar.low, bar.close, bar.count)
                    for r in rows for bar in r.execution.publication.bars]
            self.assertTrue(any(b[:2] == ("M5", turtle_tapes.midnight() + turtle_tapes.RAID)
                                for b in bars))
            return bars, rows[index:], [f.kind for r in rows for f in r.execution.fills]

        # Above J then below J leaves the raid open until the next gap contact.
        # Below J then above J retires it before any contact can be made.
        bars, admitted, fills = play(1225, 1219)
        same, retired, none = play(1219, 1225)
        self.assertEqual(bars, same)
        self.assertNotEqual(admitted[0].update.step.prefix_digest,
                            retired[0].update.step.prefix_digest)
        self.assertEqual(admitted[1].events[-1].stage, "breach")
        self.assertEqual(retired[1].events[-1].reason, "returned-before-contact")
        self.assertEqual((fills, none), (["entry", "target"], []))
        self.assertFalse(any(r.execution.signals for r in retired))

    def test_ict_q12_uncertain_order_or_reused_identity_blocks_qualification(self):
        study, tape, index = _ordered_breach(1225, 1219)
        a, b = tape[index:index + 2]
        run = candidate("ICT-G", study, "base")
        for event in tape[:index]:
            run.push(event)
        # Receipt intervals overlap, even though nominal receipt order agrees.
        uncertain = (replace(a, receipt_ms=a.receipt_ms + 1, receipt_error_ms=1),
                     replace(b, receipt_ms=b.receipt_ms + 2, receipt_error_ms=1))
        for first, second, reason in (
                (*uncertain, "receipt-inversion"),
                (a, replace(b, seq=a.seq, order=a.order), "conflicting-identity"),
                (a, replace(b, seq=b.seq + 1), "missing-sequence")):
            with self.subTest(reason=reason):
                path = deepcopy(run)
                path.push(first)
                self.assertIsNone(path.push(first))
                with self.assertRaisesRegex(InputError, reason):
                    path.push(second)
                self.assertTrue(path.halted)
                self.assertFalse(path.state.occupied)
                with self.assertRaisesRegex(InputError, "inactive-turtle"):
                    path.finish()

    def test_ict_q12_uncertainty_across_readiness_cannot_qualify(self):
        t = turtle_tapes.CONTACT + 2001
        study, tape = turtle_tapes.fixture(overrides=((t, 1190, 10),))
        run = candidate("ICT-G", study, "base")
        for event in tape:
            if event.receipt_ms == turtle_tapes.midnight() + t:
                break
            last = run.push(event)
        self.assertEqual(last.execution.actions, ("wait",))
        self.assertEqual(event.source_ms, run.active.ready_ms + 1)
        # Earliest source equals the deadline. Nominal source and receipt clear it.
        unproven = replace(event, source_error_ms=1, receipt_ms=event.receipt_ms + 1)
        with self.assertRaisesRegex(InputError, "ambiguous-readiness"):
            run.push(unproven)
        self.assertTrue(run.halted)
        self.assertFalse(run.state.held)
