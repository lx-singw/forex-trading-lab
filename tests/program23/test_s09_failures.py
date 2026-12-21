"""Failures remain visible through reboot. Use only invented, typed instructions."""

from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import Clock, InputError, Quote, Watermark, simulation
from forex_demo_lab.program23.checkpoint import Checkpoint, Delivery, RecoveryError
from forex_demo_lab.program23.civil import Session

from .test_s08_settlement import DAY, PART, quote
from .test_s09_equivalence import ledger, recovered
from .test_s09_integrity import settled


class FailureTests(unittest.TestCase):
    def store(self, plan, tape):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp"))), plan, tape

    def terminal_fault(self, plan, prefix, bad, reason):
        args = self.store(plan, prefix + (bad,))
        with Checkpoint.create(*args) as cp:
            cp.advance(len(prefix))
            state = cp.state, cp.active, cp.results
        with Checkpoint.resume(*args) as cp:
            with self.assertRaisesRegex(RecoveryError, f"^{reason}$"):
                cp.advance(1)
            self.assertEqual(cp.cursor, len(prefix))
            tip = cp.digest
        with Checkpoint.resume(*args, expected_tip=tip) as cp:
            self.assertEqual((cp.state, cp.active, cp.results), state)
            self.assertEqual((cp.halted, cp.failure, cp.sealed), (True, reason, False))
            with self.assertRaises(RecoveryError):
                cp.advance(1)
            with self.assertRaises(RecoveryError):
                cp.seal()
        return state[0]

    def test_clock_faults_while_exposed(self):
        plan, tape = settled()
        for event, reason in (
            (replace(tape[3].event, seq=4), "missing-sequence"),
            (replace(tape[3].event, order=5), "delivery-order"),
            (replace(tape[3].event, source_ms=2001, receipt_ms=2001), "receipt-inversion"),
            (replace(tape[3].event, source_ms=2001), "source-inversion"),
            (replace(tape[3].event, revision=2), "stream-mismatch"),
            (replace(tape[3].event, segment=2), "stream-mismatch"),
        ):
            state = self.terminal_fault(plan, tape[:3], Delivery(event), reason)
            self.assertEqual((state.held, state.stop), (22, 110979))
        self.terminal_fault(plan, tape[:3], replace(tape[3], covered=False), "unsupported-coverage")
        ict, trace = ledger("clock-exit")
        state = self.terminal_fault(ict, trace[:3],
                                    Delivery(replace(trace[3].event, segment=2)), "stream-mismatch")
        self.assertEqual((state.held, state.stop), (14, 111179))

    def test_conflicting_identity_and_crossed_sides(self):
        for name in ("split-carry", "breaker-gap", "market-wednesday", "visit-to-target"):
            plan, tape = ledger(name)
            tick = tape[1]
            for bad in (replace(tick, event=replace(tick.event, ask=tick.event.ask + 1)),
                        replace(tick, invalidated=True), replace(tick, free=F(1, 3)),
                        replace(tick, price_veto=True), replace(tick, signals=tape[0].signals)):
                self.terminal_fault(plan, tape[:2], bad, "conflicting-delivery")
        with self.assertRaisesRegex(InputError, "crossed-quote"):
            Quote(seq=1, order=1, source_ms=1, receipt_ms=1, bid=111000, ask=110990)
        plan, tape = ledger("market-wednesday")
        args = self.store(plan, tape)
        with Checkpoint.create(*args) as cp:
            cp.advance(2)
            tip = cp.digest
        changed = replace(tape[1].event)
        object.__setattr__(changed, "ask", changed.bid - 1)
        with self.assertRaises(RecoveryError), Checkpoint.resume(
                args[0], plan, (tape[0], Delivery(changed), *tape[2:])):
            self.fail("admitted invalid quote")
        with Checkpoint.resume(*args, expected_tip=tip) as cp:
            self.assertEqual(cp.state.held, 21)

    def test_missing_protection_and_unreconciled_fill(self):
        plan, tape = settled()
        original = simulation.Simulator._deliver

        def damaged(sim, *args):
            result = original(sim, *args)
            if result.update.entered:
                if defect == "missing-entry-protection":
                    return replace(result, actions=("entry",))
                return replace(result, update=replace(result.update, fees=F(0)))
            return result

        for defect in ("missing-entry-protection", "unreconciled-book"):
            with patch.object(simulation.Simulator, "_deliver", damaged):
                state = self.terminal_fault(plan, tape[:2], tape[2], defect)
                self.assertEqual((state.reserved, state.held, state.cash), (22, 0, 10000))

    def test_missing_proof_and_margin_incident_block_seal(self):
        plan, tape = settled()
        for trace in (tape[:-1], (*tape[:2], replace(tape[2], free=0), *tape[3:])):
            args = self.store(plan, trace)
            with Checkpoint.create(*args) as cp:
                cp.advance(3)
                self.assertEqual((cp.state.held, cp.state.stop), (22, 110979))
                if len(trace) == 7:
                    self.assertEqual(cp.state.incidents, ("committed-margin",))
            with Checkpoint.resume(*args) as cp:
                cp.advance(4)
                self.assertFalse(cp.state.occupied)
                with self.assertRaisesRegex(RecoveryError, "incomplete-simulation"):
                    cp.seal()
                prior = cp.state
            with Checkpoint.resume(*args) as cp:
                self.assertEqual((cp.halted, cp.sealed, cp.state), (True, False, prior))
                self.assertEqual(cp.failure, "incomplete-simulation")

    def test_missing_or_repriced_exit_with_correct_cash(self):
        plan, tape = settled()
        original = simulation._fills

        def faulty(decision, update):
            fills = original(decision, update)
            if update.exited:
                if defect == "unreconciled-fills":
                    return ()
                return (replace(fills[0], price=fills[0].price + 1),)
            return fills

        for defect in ("unreconciled-fills", "unreconciled-gross"):
            with patch.object(simulation, "_fills", faulty):
                state = self.terminal_fault(plan, tape[:5], tape[5], defect)
                self.assertEqual((state.held, state.stop), (22, 110979))

    def test_session_close_without_executable_side(self):
        plan, tape = settled()
        # A planned closure, then an indicative quote during liquidation.
        # The next partition cannot supply the missing side.
        sessions = (Session(DAY, 0, 300000), Session(DAY.replace(day=13), 600000, 900000))
        for policy in ("CL-A", "JEA-A"):
            plan = replace(plan, policy=policy, sessions=sessions)
            trace = (*tape[:3], Delivery(Clock(seq=2, order=4, receipt_ms=300000)),
                     Delivery(replace(quote(3, 850000, 111200, order=5), tradeable=False)),
                     Delivery(Clock(seq=3, order=6, receipt_ms=PART.end_ms)),
                     Delivery(quote(4, PART.end_ms + 1, 111200, order=7)))
            args = self.store(plan, trace)
            with Checkpoint.create(*args) as cp:
                cp.advance(5)
                self.assertTrue(cp.results[3].publication.closures)
                self.assertTrue(cp.state.held)
                held = cp.state.held, cp.state.stop, cp.state.cash
            with Checkpoint.resume(*args) as cp:
                cp.advance(1)
                self.assertEqual(cp.results[-1].actions, ("unresolved",))
                self.assertTrue(cp.halted)
            with Checkpoint.resume(*args) as cp:
                self.assertEqual((cp.state.held, cp.state.stop, cp.state.cash), held)
                self.assertIsNone(cp.state.equity)
                with self.assertRaises(RecoveryError):
                    cp.advance(1)
                with self.assertRaises(RecoveryError):
                    cp.seal()

    def test_margin_liability_at_failed_deadline(self):
        for name in ("no-clock-exit", "missing-settlement"):
            plan, tape = ledger(name)
            trace = (*tape[:2], replace(tape[2], free=0), tape[3])
            rows = recovered(plan, trace)
            last = rows[-1].update.state
            self.assertEqual(last.incidents, ("committed-margin", "unresolved-settlement"))
            self.assertIsNone(last.equity)
            self.assertEqual(last.held, rows[2].update.state.held)
            self.assertGreater(last.margin, 0)

    def test_pending_time_and_expiry_survive(self):
        plan, tape = ledger("clock-exit")
        claim, reserve, entry, _ = tape
        expires = entry.event.receipt_ms
        claim = replace(claim, signals=(replace(claim.signals[0], expires_ms=expires),))
        trace = (claim, claim, reserve, reserve, entry)
        rows = recovered(plan, trace)
        self.assertEqual(rows[0].active.ready_ms, claim.event.receipt_ms + 2000)
        self.assertEqual(rows[2].active.ready_ms, rows[0].active.ready_ms)
        self.assertEqual(rows[2].active.signal.expires_ms, expires)
        self.assertEqual(rows[2].update.state.reserved, 14)
        self.assertEqual(rows[-1].actions, ("expire",))
        self.assertFalse(rows[-1].update.state.occupied)

    def test_suffix_independence_and_same_millisecond(self):
        plan, tape = settled()
        a = Delivery(quote(3, 2002, 111120))
        b = Delivery(quote(4, 2002, 111130))
        prefix = (*tape[:3], a, b, a)
        rows = recovered(plan, prefix)
        self.assertNotEqual(rows[3].publication.step.prefix_digest,
                            rows[4].publication.step.prefix_digest)
        self.assertIsNone(rows[-1])
        for price in (110900, 111700):
            future = Delivery(quote(5, 2003, price))
            self.assertEqual(recovered(plan, prefix + (future,))[:-1], rows)
        proof = Delivery(Watermark(seq=5, order=6, receipt_ms=300000, until_ms=300000))
        self.assertEqual(recovered(plan, prefix + (proof,))[:-1], rows)

    def test_detached_input_and_observations(self):
        plan, tape = settled()
        args = self.store(plan, tape)
        saved = replace(tape[2].event)
        with Checkpoint.create(*args) as cp:
            object.__setattr__(tape[2].event, "bid", 1)
            cp.advance(3)
            object.__setattr__(cp.state.fees, "_numerator", 999)
            object.__setattr__(cp.results[2].update.state.fees, "_numerator", 777)
            object.__setattr__(cp.active.signal, "origin", 82)
            self.assertEqual((cp.state.fees, cp.active.signal.origin), (F("0.77"), 1))
        restored = (*tape[:2], Delivery(saved), *tape[3:])
        with Checkpoint.resume(args[0], plan, restored) as cp:
            self.assertEqual(cp.results[2].update.state.fees, F("0.77"))
