"""CL-A/B publication, first-contact and execution priority on altered raw tapes."""

from copy import deepcopy
from dataclasses import replace
import unittest

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.comlucro import Candidate

from .cl_tapes import BASE, C, E, HOUR, M15, T, fixture


NOON = E + 4 * HOUR


def _ordered(events):
    return tuple(replace(e, seq=n, order=n)
                 for n, e in enumerate(sorted(events, key=lambda e: e.receipt_ms), 1))


def _decisions(rows):
    return [o for row in rows for o in row.events if o.stage == "decision"]


def _fills(rows):
    return [f.kind for row in rows for f in row.execution.fills]


def _at(rows, stamp):
    return next(row for row in rows if row.update.step.event.receipt_ms == stamp)


def _working(fill):
    """Move the same turn to 11:00 so its effective limit straddles noon."""
    _, tape = fixture(outcome="miss", overrides=(
        # Bid closes through P. A widened ask still hasn't traded at 1095.
        (NOON - 1, 849, 250),
        (NOON, 1084 if fill else 1140, 10),
        (NOON + 101, 1084, 10),
        (NOON + 102, 1450, 10),
    ))
    moved = [e for e in tape if type(e) is Watermark or not T <= e.source_ms < NOON - 1]
    quotes = [e for e in tape if type(e) is Quote and T <= e.source_ms < C + M15]
    for t in range(T, T + 2 * HOUR, M15):
        moved.append(replace(quotes[0], source_ms=t, receipt_ms=t))
    for e in quotes:
        t = e.source_ms + 2 * HOUR
        moved.append(replace(e, source_ms=t, receipt_ms=t))
    return _ordered(moved)


class PriorityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel, tape = fixture()
        cls.prefix = tuple(e for e in tape if e.receipt_ms < E)
        cls.warm = {}

    def _run(self, tape, policy="CL-A"):
        self.assertTrue(tape[:len(self.prefix)] == self.prefix)
        if policy not in self.warm:
            base = Candidate(self.panel, policy, "base")
            for event in self.prefix:
                base.push(event)
            self.warm[policy] = base
        run = deepcopy(self.warm[policy])
        rows = [run.push(e) for e in tape[len(self.prefix):]]
        self.assertFalse(run.finish().occupied)
        return rows

    def test_a04_first_without_sweep_later_return_cannot_repair(self):
        # Equality at J on t's close prevents a sweep but leaves a valid block.
        patch = ((T + 30000, 1060, 10),)
        good = self._run(fixture(overrides=patch)[1])
        decision, = _decisions(good)
        self.assertEqual((decision.turn.sweep, decision.choice), ("failed", "CL-A"))
        self.assertEqual(_fills(good), ["entry", "first", "target"])

        # Prepend an earlier visit closing through the H4 gap's far edge.
        patch += ((T - M15 + 10000, 1000, 10), (T - M15 + 20000, 969, 10))
        failed = self._run(fixture(overrides=patch)[1])
        retired, = _decisions(failed)
        self.assertEqual(retired.parent.key, decision.parent.key)
        self.assertEqual(retired.turn.start_ms, T - M15)
        self.assertEqual((retired.choice, retired.reason), ("neither", "parent-edge"))
        self.assertFalse(_fills(failed))

    def test_s09_parent_vetoes_delayed_child_on_same_proof(self):
        # c is complete at 09:45 but its watermark is withheld until the
        # next H4 proof. The last bid before noon is below protected P.
        _, tape = fixture(outcome="miss", overrides=((NOON - 1, 849, 10),))
        rows = self._run(_ordered(e for e in tape if type(e) is not Watermark
                                  or not C <= e.until_ms < NOON))
        proof = _at(rows, NOON + 100)
        parent, child, *_ = proof.execution.publication.bars
        self.assertEqual((parent.frame, parent.close), ("H4", BASE + 849))
        self.assertEqual((child.frame, child.end_ms, child.close), ("M15", C, BASE + 1140))
        decision, = _decisions(rows)
        self.assertIn(decision, proof.events)
        self.assertEqual((decision.choice, decision.reason), ("neither", "lost-context"))
        self.assertIsNone(decision.leg)
        self.assertFalse(any(r.execution.signals or r.update.state.occupied for r in rows))

    def test_s09_existing_fill_before_parent_loss(self):
        for fill in (True, False):
            rows = self._run(_working(fill))
            decision, = _decisions(rows)
            self.assertEqual(decision.choice, "CL-A")
            self.assertTrue(_at(rows, NOON - 1).update.state.reserved)
            quote, proof = _at(rows, NOON), _at(rows, NOON + 100)
            h4 = proof.execution.publication.bars[0]
            self.assertEqual((h4.frame, h4.close), ("H4", BASE + 849))
            self.assertLess(quote.update.step.event.order, proof.update.step.event.order)
            if fill:
                self.assertEqual(quote.execution.actions, ("entry", "protect"))
                self.assertEqual(quote.update.protected, BASE + 999)
                self.assertTrue(proof.update.state.held)
                self.assertEqual(proof.execution.active, quote.execution.active)
                self.assertEqual(_fills(rows), ["entry", "first", "target"])
            else:
                self.assertTrue(quote.update.state.reserved)
                self.assertEqual(proof.execution.vetoes, ("invalidated",))
                self.assertFalse(proof.update.state.occupied)
                self.assertFalse(_fills(rows))

    def test_adverse_close_before_activation_even_in_same_batch(self):
        # With U at 850, 965 loses the parent edge 970 without reaching X.
        # No price veto can substitute for the published-close check.
        _, tape = fixture("CL-B", outcome="miss", overrides=(
            (T + 11000, 850, 10), (C + M15 - 1, 965, 10),
            (C + M15 + 2101, 1140, 10), (C + M15 + 3000, 954, 10),
            (C + M15 + 3500, 1450, 10)))
        confirmation = next(e for e in tape if type(e) is Watermark and e.until_ms == C)
        delayed = [e for e in tape if e != confirmation]
        for together in (True, False):
            if not together:
                delayed.append(replace(confirmation, receipt_ms=C + M15 - 1000))
            rows = self._run(_ordered(delayed), "CL-B")
            decision, = _decisions(rows)
            self.assertEqual((decision.choice, decision.leg.limit), ("CL-B", BASE + 954))
            proof = _at(rows, C + M15 + 100)
            if together:
                self.assertEqual([(o.stage, o.reason) for o in proof.events],
                                 [("decision", ""), ("cancel", "parent-edge")])
                self.assertFalse(proof.execution.signals)
            else:
                self.assertTrue(proof.execution.before.waiting)
                self.assertEqual(proof.execution.vetoes, ("invalidated",))
            self.assertFalse(proof.update.state.occupied)
            self.assertFalse(_fills(rows))

    def test_earlier_session_break_retires_working_limit(self):
        close = C + M15
        panel, tape = fixture(outcome="miss")
        day, next_day = panel.sessions[-2:]
        calendar = (*panel.sessions[:-2], replace(day, end_ms=close, regular=False), next_day)
        run = Candidate(replace(panel, sessions=calendar), "CL-A", "base")
        opening = next_day.start_ms
        changed = [e for e in tape if not close <= e.receipt_ms < opening]
        changed.append(Watermark(seq=1, order=1, receipt_ms=close, until_ms=close))
        rows = []
        for e in _ordered(changed):
            if e.receipt_ms == opening:
                e = replace(e, bid=BASE + 1084, ask=BASE + 1094)
            rows.append(run.push(e))
        self.assertEqual(run.finish().cash, 10000)
        proof = _at(rows, close)
        self.assertTrue(proof.execution.before.reserved)
        self.assertEqual(proof.execution.prior.signal.expires_ms, close)
        self.assertEqual(proof.execution.vetoes, ("deadline",))
        self.assertFalse(_at(rows, opening).update.state.occupied)
        self.assertFalse(_fills(rows))
