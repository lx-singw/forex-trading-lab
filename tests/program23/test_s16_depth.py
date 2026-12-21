"""IE-C from first contact to the only permitted delayed market decision."""

from copy import deepcopy
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import Quote
from forex_demo_lab.program23.inter_equity import Candidate
from forex_demo_lab.program23.pilot import _days

from .ie_tapes import BASE, END, EXIT, HOUR, O, U, W, at, fixture


@lru_cache(maxsize=4)
def prefix(policy, short):
    """Cache only the identical immutable observations through publication of O."""
    panel, tape = fixture(compact=True, short=short)
    engine = Candidate(panel, policy, "base")
    prior = tuple(q for q in tape if q.receipt_ms <= END + 1000)
    return panel, prior, engine, tuple(engine.push(q) for q in prior)


def run(*changes, policy="IE-C", short=False):
    overrides = tuple((t, bid, 10) for t, bid in changes)
    panel, tape = fixture(compact=True, short=short, overrides=overrides)
    previous, prior, shared, rows = prefix(policy, short)
    if previous != panel or prior != tape[:len(prior)]:
        raise AssertionError("different warmup")
    cell = deepcopy(shared)
    rows += tuple(cell.push(q) for q in tape[len(rows):])
    final = cell.finish()
    _days(panel, "base", rows, final)
    return rows


def quote(rows, t):
    return next(row for row in rows if isinstance(row.update.step.event, Quote)
                and row.update.step.event.source_ms == t)


def paths(rows):
    return tuple(p for r in rows for p in r.events if p.parent.o.start_ms == O)


def orders(rows):
    return tuple(s for r in rows for s in r.execution.signals)


def entries(rows):
    return tuple(f.price - BASE for r in rows for f in r.execution.fills if f.kind == "entry")


class DepthTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_c05_first_exact_touch_before_i_is_permanent(self):
        for short in (False, True):
            touch = at(8, 5)
            rows = run((touch, 1040), short=short)
            lost, = quote(rows, touch).events
            self.assertEqual(lost.lost_z, quote(rows, touch).update.step.event)
            final = paths(rows)[-1]
            self.assertEqual((final.u.source_ms, final.w, final.reason), (U, None, "block-spent"))
            self.assertIsNotNone(final.turn.i)
            self.assertEqual(final.triggers, ("IE-S", "IE-A", "IE-B"))
            self.assertEqual((orders(rows), entries(rows)), ((), ()))

    def test_c06_one_point_short_then_recovery_to_k(self):
        for short in (False, True):
            rows = run((W, 1041), (W + 3000, 1180), (W + 4000, 1040),
                       (W + 7000, 1036), short=short)
            self.assertFalse(quote(rows, W).events)
            final = paths(rows)[-1]
            self.assertEqual((final.u.source_ms, final.w, final.reason), (U, None, "recovered-k"))
            self.assertEqual(final.witness, quote(rows, W + 3000).update.step.event)
            self.assertEqual((orders(rows), entries(rows)), ((), ()))

    def test_c07_simultaneous_u_w_still_needs_a_delayed_quote(self):
        for short in (False, True):
            rows = run((U - 1000, 1101), (U, 1038), (U + 2000, 1037),
                       (U + 3000, 1036), short=short)
            jumped, = quote(rows, U).events
            self.assertEqual(jumped.u, jumped.w)
            self.assertEqual(jumped.triggers, ("IE-S", "IE-A", "IE-B", "IE-C"))
            self.assertEqual(quote(rows, U).update.state.waiting, jumped.number)
            self.assertEqual(quote(rows, U + 2000).update.state.waiting, jumped.number)
            self.assertEqual(quote(rows, U + 3000).execution.actions, ("entry", "protect"))
            self.assertEqual(entries(rows), (1562 if short else 1048,))
            self.assertEqual(len(orders(rows)), 1)
            invalid = run((U - 1000, 1101), (U, 1000), short=short)
            failed, = quote(invalid, U).events
            self.assertEqual((failed.reason, failed.triggers), ("lost-y", ()))
            self.assertEqual((orders(invalid), entries(invalid)), ((), ()))

    def test_c08_c_survives_a_cancellation_or_fill(self):
        for offset in (1000, 4000):
            reclaim = (U + offset, 1110)
            a, c = (run(reclaim, policy=policy) for policy in ("IE-A", "IE-C"))
            self.assertTrue(paths(a) == paths(c))
            self.assertEqual(len(orders(a)), 1)
            self.assertEqual(len(orders(c)), 1)
            self.assertEqual(orders(a)[0].origin, orders(c)[0].origin)
            self.assertEqual(entries(c), (1048,))
            self.assertEqual((paths(c)[-1].u.source_ms, paths(c)[-1].w.source_ms), (U, W))
            if offset == 1000:
                self.assertEqual(quote(a, U + offset).execution.vetoes, ("lost-line",))
                self.assertEqual(entries(a), ())
            else:
                self.assertEqual(entries(a), (1108,))
                self.assertEqual(quote(a, W).update.state.held, 21)

    def test_c09_first_u_fixes_both_contact_and_entry_expiry(self):
        # Reclaim L, then breach it a second time while still short of Z.
        # The original contact window must expire even on this second path.
        hold = ((W, 1110), (W + 3000, 1099), (EXIT, 1101), (at(11, 20), 1600))
        end = U + HOUR
        late = run(*hold, (end, 1040), (end + 3000, 1036))
        missed = paths(late)[-1]
        self.assertEqual((missed.u.source_ms, missed.w, missed.reason), (U, None, "contact-expired"))
        self.assertEqual((orders(late), entries(late)), ((), ()))
        for offset in (-1, 0, 1):
            rows = run(*hold, (end - 3000, 1040), (end + offset, 1036))
            decision = quote(rows, end + offset)
            signal, = orders(rows)
            self.assertEqual(signal.expires_ms, end)
            self.assertEqual(paths(rows)[-1].w.source_ms, end - 3000)
            if offset < 0:
                self.assertEqual(entries(rows), (1048,))
            else:
                self.assertEqual(decision.execution.vetoes, ("deadline",))
                self.assertEqual(entries(rows), ())

    def test_c10_escape_cancels_once_but_paid_ask_may_exceed_z(self):
        for short in (False, True):
            bounced = run((W + 1000, 1041), (W + 6000, 1036), short=short)
            self.assertEqual(quote(bounced, W + 1000).execution.vetoes, ("lost-line",))
            self.assertEqual((len(orders(bounced)), entries(bounced)), (1, ()))
            rows = run(short=short)
            signal, = orders(rows)
            decision = quote(rows, W + 3000)
            q = decision.update.step.event
            self.assertEqual((q.bid - BASE, q.ask - BASE), (1564, 1574) if short else (1036, 1046))
            self.assertEqual(signal.line - BASE, 1560 if short else 1040)
            self.assertEqual(entries(rows), (1562 if short else 1048,))
            self.assertEqual(decision.update.protected - BASE, 1611 if short else 999)
