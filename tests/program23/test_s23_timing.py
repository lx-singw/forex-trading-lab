"""S23. One market attempt. Distinguish holding a boundary from testing it once."""

from copy import deepcopy
from dataclasses import replace
from functools import lru_cache
import unittest

from forex_demo_lab.program23.events import InputError, Quote
from forex_demo_lab.program23.expansion import Candidate
from forex_demo_lab.program23.expansion_review import _outcomes

from . import box_tapes as box, slow_tapes as slow


@lru_cache(maxsize=2)
def prefix(source):
    panel, tape = source.fixture()
    end = slow.END if source is slow else box.midnight() + box.END
    cell = Candidate(panel, "JEA-C" if source is slow else "ICT-E", "base")
    early = tuple(e for e in tape if e.receipt_ms < end)
    return panel, early, cell, tuple(cell.push(e) for e in early)


def execute(source, *changes, outcome="target", missing=False):
    panel, tape = source.fixture(overrides=changes, outcome=outcome)
    before, early, original, rows = prefix(source)
    if panel != before or early != tape[:len(early)]:
        raise AssertionError("changed pre-confirmation tape")
    cell, tail = deepcopy(original), []
    for e in tape[len(early):]:
        if missing and type(e) is Quote and e.source_ms >= panel.partition.liquidate_ms:
            e = replace(e, tradeable=False)
        tail.append(cell.push(e))
        if cell.halted:
            break
    if missing:
        return cell, tail[-1]
    rows += tuple(tail)
    return _outcomes(panel, "base", rows, cell.finish())[-1], tail


class TimingTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def refused(self, reason, source, *changes, **options):
        o, rows = execute(source, *changes, **options)
        self.assertEqual(o.reason, reason)
        self.assertFalse(o.fills or o.net or any(r.update.state.held for r in rows))
        self.assertEqual(sum(len(r.execution.signals) for r in rows), 1)
        self.assertFalse(rows[-1].update.state.occupied)
        return o

    def test_wait_through_the_exact_ready_time_on_both_clocks(self):
        for source, end, delay, attempt, width in (
                (slow, slow.END, 100, slow.ENTRY, slow.M10),
                (box, box.midnight() + box.END, 1000, box.midnight() + box.ATTEMPT, box.M15)):
            o, rows = execute(source)
            proof, = (r for r in rows if r.execution.signals)
            self.assertEqual(proof.update.step.event.receipt_ms, end + delay)
            self.assertEqual((o.signal.watch_ms, o.signal.expires_ms), (end, end + width))
            self.assertEqual(o.ready_ms, end + delay + 2000)
            tie, = (r for r in rows if r.update.step.event.receipt_ms == o.ready_ms)
            self.assertEqual(tie.execution.actions, ("wait",))
            self.assertEqual(o.entry.source_ms, attempt)

    def test_c06_return_to_k_only_disqualifies_at_the_attempt(self):
        for bid in (1250, 1251):
            o, _ = execute(slow, (slow.END + 2000, bid, 10))
            self.assertEqual(o.entry.source_ms, slow.ENTRY)
            failed = self.refused("stale-shelf", slow, (slow.ENTRY, bid, 10),
                                  (slow.ENTRY + 1, 1230, 10))
            self.assertEqual(failed.decision.source_ms, slow.ENTRY)

    def test_chart_stop_includes_one_tick_before_and_after_c_publication(self):
        for delay in (1, 2000):
            stamp = slow.END + delay
            o, _ = execute(slow, (stamp, 1360, 10))
            self.assertEqual(o.geometry.stop, slow.BASE + 1371)
            self.refused("lost-anchor", slow, (stamp, 1361, 10))
            # Before c publishes, the frozen destination can retire the
            # watch itself. Afterwards it cancels the waiting market order.
            spent, rows = execute(slow, (stamp, 800, 10))
            self.assertEqual(spent.reason, "target-spent")
            self.assertFalse(spent.fills or spent.net or rows[-1].update.state.occupied)
            self.assertEqual(bool(spent.signal), delay > 100)

    def test_e07_post_publication_reentry_is_terminal_even_if_price_recovers(self):
        for delay in (2000, 3000, 4000):
            t = box.END + delay
            lost = self.refused("lost-expansion", box, (t, 1350, 10), (t + 1, 1400, 10))
            self.assertEqual(lost.decision.source_ms, box.midnight() + t)
        self.refused("target-spent", box, (box.END + 2000, 2000, 10))
        self.refused("adverse-retest", box, (box.END + 2000, 1200, 10))

    def test_first_wide_quote_consumes_the_only_order(self):
        for source, t, bid in ((slow, slow.ENTRY, 1230), (box, box.ATTEMPT, 1400)):
            self.refused("spread", source, (t, bid, 16), (t + 1, bid, 10))
            trade, _ = execute(source, (t, bid, 15))
            self.assertEqual(trade.reason, "target")

    def test_next_m10_boundary_is_already_too_late(self):
        o = self.refused("deadline", slow, outcome="quiet")
        self.assertEqual(o.decision.receipt_ms, o.signal.expires_ms)

    def test_no_final_price_preserves_the_unsettled_position(self):
        cell, last = execute(slow, outcome="clock", missing=True)
        self.assertTrue(cell.halted)
        self.assertEqual(last.execution.actions, ("unresolved",))
        self.assertEqual((cell.state.held, cell.state.stop), (16, slow.BASE + 1371))
        with self.assertRaisesRegex(InputError, "inactive-expansion"):
            cell.finish()

    def test_wrong_panel_or_policy_never_selects_another_detector(self):
        for source, policy, lag in ((slow, "ICT-E", 0), (box, "JEA-C", 0),
                                    (slow, "JEA-C", 1), (box, "ICT-D", 0)):
            with self.assertRaisesRegex(InputError, "invalid-expansion-plan"):
                Candidate(source.fixture()[0], policy, "base", opening_lag_ms=lag)
