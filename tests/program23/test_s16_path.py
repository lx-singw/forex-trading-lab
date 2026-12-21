"""IE-S and Da Vinci in real delivery order on the invented Wednesday tape."""

from dataclasses import replace
from fractions import Fraction
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import InputError, Quote
from forex_demo_lab.program23.ie_path import Register
from forex_demo_lab.program23.ie_review import run
from forex_demo_lab.program23.inter_equity import Candidate

from .ie_tapes import BASE, EXIT, HOUR, M15, O, U, W, at, fixture


def stream(**kw):
    panel, tape = fixture(compact=True, **kw)
    chart = Chart(panel.sessions, ("H4", "H1", "M15"), known_ms=panel.known_ms)
    register = Register(panel)
    return tuple(item for e in tape if e.receipt_ms <= at(14, 1)
                 for item in register.observe(chart.push(e)) if item.parent.o.start_ms == O)


def cell(policy="IE-A", **kw):
    book = run(*fixture(compact=True, **kw), policy, "base")
    item, = (o for o in book.outcomes if o.path.parent.o.start_ms == O)
    return book, item


class PathTests(unittest.TestCase):
    def test_a03_wick_above_k_without_break(self):
        case = dict(overrides=((at(9, 30, 30), 1180, 10), (at(10, 0, 30), 1180, 10)))
        _, sweep = cell("IE-S", **case)
        _, a = cell(**case)
        path = sweep.path
        self.assertEqual([b.high - BASE for b in path.turn.recent], [1190, 1196, 1192])
        self.assertIsNone(path.turn.i)
        self.assertEqual((path.triggers, path.u.source_ms, sweep.reason),
                         (("IE-S",), U, "target"))
        self.assertEqual((a.path, a.reason, a.entry), (path, "no-break", None))

    def test_a05_trap_in_breaking_quarter_before_its_close(self):
        first = at(9, 33)
        book, outcome = cell("IE-S", overrides=((first, 1099, 10), (first + 3000, 1096, 10),
                                               (first + 6000, 1186, 10)))
        later, = (b for r in book.rows for b in r.execution.publication.bars
                  if b.frame == "M15" and b.start_ms == at(9, 30))
        self.assertEqual(later.close, BASE + 1186)
        self.assertEqual((outcome.path.triggers, outcome.entry.source_ms), (("IE-S",), first + 3000))
        self.assertIsNone(outcome.path.turn.i)
        self.assertLess(outcome.entry.order, later.order)
        self.assertEqual(outcome.reason, "target")

    def test_a06_first_breach_precedes_break_proof(self):
        end = at(9, 45)
        path = stream(proofs=((end, U - end),))[-1]
        self.assertEqual((path.u.source_ms, path.triggers, path.reason), (U, ("IE-S",), "no-break"))
        self.assertIsNone(path.turn.i)
        # A distinct prior proof with one millisecond of lead suffices for A.
        before = stream(proofs=((end, U - end - 1),))
        breach, = (x for x in before if x.stage == "breach")
        self.assertEqual((breach.turn.i.published_ms, breach.triggers), (U - 1, ("IE-S", "IE-A")))

    def test_a07_equality_and_ask_only_penetration_do_not_trigger(self):
        for short in (False, True):
            path = stream(short=short, overrides=((U - 500, 1100, 15),))[-1]
            self.assertEqual(path.u.source_ms, U)
            self.assertEqual(path.u.bid, BASE + (1501 if short else 1099))
            self.assertEqual(path.turn.l, BASE + (1500 if short else 1100))
            self.assertEqual((path.u.bid - path.turn.l) * path.parent.sign, -1)

    def test_a08_reclaim_then_rebreach_cannot_restart(self):
        controls = ((U + 1000, 1100, 10), (U + 3000, 1096, 10))
        book, a = cell(overrides=controls)
        self.assertEqual((a.reason, a.entry, a.decision.source_ms), ("lost-line", None, U + 1000))
        self.assertEqual(sum(len(r.execution.signals) for r in book.rows), 1)
        self.assertEqual((a.path.w.source_ms, a.net, book.state.cash), (W, 0, 10000))
        _, c = cell("IE-C", overrides=controls)
        self.assertEqual(c.entry.source_ms, W + 3000)
        self.assertEqual(c.path, a.path)

    def test_g11_parent_expiry_precedes_u_and_cannot_remove_a_position(self):
        t = at(14)
        inert = tuple((s, 1140, 10) for s in (U, U + 2000, U + 3000, W, W + 3000, EXIT))
        path = stream(overrides=inert + ((t, 1099, 10),))[-1]
        self.assertEqual((path.reason, path.u, path.parent.deadline_ms), ("parent-expired", None, t))
        book, item = cell(overrides=((EXIT, 1140, 10), (t, 1099, 10), (t + 1, 999, 10)))
        row, = (r for r in book.rows if isinstance(r.update.step.event, Quote)
                and r.update.step.event.receipt_ms == t)
        self.assertEqual(row.update.state.held, 21)
        self.assertEqual((item.exit.source_ms, item.reason, item.net),
                         (t + 1, "stop", Fraction("-24.78")))

    def test_v02_same_bid_bar_different_target_and_breach_order(self):
        # Keep open, low, high, close, observation count and spread constant.
        def scenario(first, last):
            book, item = cell(overrides=((at(10, 15, 2), first, 10), (EXIT, last, 10),
                                         (at(10, 29), 1150, 10)))
            b, = (b for r in book.rows for b in r.execution.publication.bars
                  if b.frame == "M15" and b.start_ms == at(10, 15))
            return (b.open, b.high, b.low, b.close, b.count), item

        early, missed = scenario(1600, 1140)
        late, entered = scenario(1140, 1600)
        self.assertEqual(early, late)
        self.assertEqual(missed.path.key, entered.path.key)
        self.assertEqual((missed.reason, missed.trigger, missed.net), ("target-spent", None, 0))
        self.assertEqual((entered.reason, entered.trigger.source_ms, entered.net),
                         ("target", U, Fraction("101.85")))

    def test_no_retry_after_spread_rejection_or_delayed_l(self):
        _, a = cell(overrides=((U + 3000, 1096, 16), (U + 4000, 1095, 9)))
        self.assertEqual((a.reason, a.entry, a.decision.source_ms), ("spread", None, U + 3000))
        end = at(9, 30)
        last = stream(proofs=((end, U - end),))[-1]
        self.assertEqual((last.reason, last.u, last.witness.source_ms), ("stale-l", None, U))

    def test_elapsed_source_clocks_and_uncertainty(self):
        path = stream()[-1]
        u = replace(path.u, source_ms=U - 1000, source_error_ms=1)
        shifted = replace(path, u=u, w=None, triggers=("IE-A",))
        self.assertEqual(shifted.deadlines("IE-A"), (U - 1001 + M15, U - 999 + M15))
        q = replace(u, source_error_ms=0, source_ms=U - 1000 + HOUR, receipt_ms=U - 1000 + HOUR)
        with self.assertRaisesRegex(InputError, "ambiguous-ie-expiry"):
            shifted.on_event(q)
        self.assertEqual(shifted.on_event(replace(q, receipt_ms=q.receipt_ms + 1)).reason,
                         "contact-expired")

    def test_first_deadline_when_next_observation_follows_both(self):
        inert = tuple((s, 1140, 10) for s in (U, U + 2000, U + 3000, W, W + 3000, EXIT))
        for stamp, reason in ((at(12, 59), "contact-expired"), (at(13), "parent-expired")):
            result = stream(overrides=inert + ((stamp, 1099, 10),))[-1]
            self.assertEqual((result.u.source_ms, result.reason), (stamp, reason))

    def test_source_trigger_plus_fifteen_minutes_is_exclusive(self):
        # U is delivered 500ms after its source. A receipt-based deadline
        # would incorrectly accept the second of these decision quotes.
        expiry = U - 500 + M15
        for delta, reason in ((-1, "target"), (0, "deadline")):
            panel, tape = fixture(compact=True, overrides=((expiry + delta, 1096, 10),
                                                          (at(10, 35), 1600, 10)))
            events = []
            for e in tape:
                if type(e) is Quote:
                    if U < e.source_ms < expiry + delta:
                        continue
                    if e.source_ms == U:
                        e = replace(e, source_ms=U - 500)
                events.append(replace(e, seq=len(events) + 1, order=len(events) + 1))
            book = run(panel, tuple(events), "IE-A", "base")
            first, = (o for o in book.outcomes if o.path.parent.o.start_ms == O)
            self.assertEqual((first.signal.expires_ms, first.reason), (expiry, reason))
            self.assertEqual(first.decision.receipt_ms, expiry + delta)

    def test_closed_registry_and_unsealed_history(self):
        p, tape = fixture(compact=True)
        for policy in ("S", "IE-D", "ICT-B"):
            with self.assertRaises(InputError):
                Candidate(p, policy, "base")
        engine = Candidate(p, "IE-S", "base")
        engine.push(tape[0])
        with self.assertRaises(InputError):
            engine.finish()
        self.assertTrue(engine.halted)
        with self.assertRaises(InputError):
            engine.push(tape[1])
