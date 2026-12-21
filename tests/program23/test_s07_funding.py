"""S07 single-slot, exact cash, exposure and committed fill invariants."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote
from forex_demo_lab.program23.funding import Book, Exit, Plan


CL = Plan(1, "buy", 111095, 110999, split=True)
JEA = Plan(1, "buy", 111080, 110979)


def q(n, bid, ask=None, *, at=None, order=None):
    t = n if at is None else at
    return Quote(seq=n, order=n if order is None else order, source_ms=t, receipt_ms=t,
                 bid=bid, ask=bid + 10 if ask is None else ask)


def opened():
    book = Book("base", funded_ms=0)
    book.post(q(1, 111140), plan=CL)
    book.post(q(2, 111085), enter=True)
    return book


class FundingTests(unittest.TestCase):
    def test_reservation_and_executable_equity(self):
        # JEA/X10. Reserving capital is not a cash posting.
        book = Book("base", funded_ms=0)
        held = book.post(q(1, 111280), plan=JEA).state
        self.assertEqual((held.cash, held.equity, held.reserved, held.held), (10000, 10000, 22, 0))
        self.assertEqual((held.margin, held.reserved_fee, held.free),
                         (F("2443.76"), F("0.77"), F("7555.47")))
        self.assertEqual((held.reserved_risk, held.unpaid_exit_fee), (F("24.20"), 0))
        row = book.post(q(2, 111070), enter=True)
        self.assertEqual((row.entered, row.protected, row.fees), (22, JEA.stop, F("0.77")))
        self.assertEqual((row.state.cash, row.state.equity, row.state.free),
                         (F("9999.23"), F("9995.82"), F("7552.06")))
        self.assertEqual((row.state.reserved, row.state.reserved_fee), (0, 0))
        self.assertEqual((row.state.reserved_risk, row.state.unpaid_exit_fee), (0, F("0.77")))
        close = book.post(q(3, 111070), exits=(Exit("clock", 111068),))
        self.assertEqual(close.state.free, row.state.equity)
        self.assertEqual((close.gross, close.fees), (F("-2.64"), F("0.77")))
        self.assertFalse(close.state.occupied)

    def test_slot_during_latency_and_until_after_release(self):
        book = Book("base", funded_ms=0)
        pending = book.post(Clock(seq=1, order=1, receipt_ms=0), claim=1).state
        self.assertEqual((pending.waiting, pending.reserved, pending.margin), (1, 0, 0))
        self.assertEqual(book.post(q(1, 111140, order=2), claim=2).rejection, "busy")
        self.assertEqual(book.post(q(2, 111140, order=3), plan=CL).state.reserved, 22)
        self.assertEqual(book.post(q(3, 111140, order=4), plan=CL).rejection, "consumed")
        book.post(q(4, 111085, order=5), enter=True)
        row = book.post(q(5, 111287, order=6), exits=(Exit("first", 111287),), claim=3)
        self.assertEqual((row.rejection, row.state.held, row.state.stop), ("busy", 11, CL.stop))
        self.assertEqual((row.state.margin, row.state.fees), (F("1222.045"), F("1.155")))
        self.assertEqual(row.state.unpaid_exit_fee, F("0.385"))
        done = book.post(q(6, 110999, order=7), exits=(Exit("stop", 110997),), claim=4)
        self.assertEqual((done.rejection, done.state.cash), ("busy", F("10008.80")))
        for i in range(1, 5):
            self.assertEqual(book.post(q(6 + i, 111140, order=7 + i), claim=i).rejection,
                             "consumed")
        self.assertEqual(book.post(q(11, 111140, order=12), claim=5).state.waiting, 5)

    def test_expiry_releases_deposit_before_boundary_quote(self):
        book = Book("base", funded_ms=0)
        book.post(q(1, 111140), plan=CL)
        expired = book.post(q(2, 110900), cancel=True, claim=2)
        self.assertEqual((expired.rejection, expired.state.free, expired.entered), ("busy", 10000, 0))
        self.assertFalse(expired.state.occupied)
        self.assertEqual(book.post(q(3, 111140), plan=CL).rejection, "consumed")

    def test_declines_consume_without_touching_cash(self):
        for quote, avail, reason in ((q(1, 111070), None, "marketable"),
                                     (q(1, 111100, 111116), None, "spread"),
                                     (q(1, 111100), 100, "insufficient-margin")):
            book = Book("base", funded_ms=0)
            result = book.post(quote, plan=CL, free=avail)
            self.assertEqual((result.rejection, result.state.free), (reason, 10000))
            self.assertEqual(book.post(q(2, 111140), plan=CL).rejection, "consumed")
        book = Book("base", funded_ms=0)
        self.assertEqual(book.post(q(1, 111140, 111155), plan=CL).state.reserved, 22)

    def test_committed_shortfall_and_wide_gap_preserve_loss(self):
        book = Book("base", funded_ms=0)
        initial = book.post(q(1, 111280), plan=JEA).state
        gap = book.post(q(2, 110900, 110980), enter=True, free=0,
                        exits=(Exit("stop", 110898),))
        self.assertEqual((gap.entered, gap.protected, gap.exited), (22, JEA.stop, (22,)))
        self.assertEqual((gap.state.cash, gap.fees), (F("9958.42"), F("1.54")))
        self.assertGreater(10000 - gap.state.equity, initial.commitment.size.risk)
        self.assertEqual(gap.state.incidents, ("committed-margin",))
        self.assertEqual(book.post(q(3, 111280), claim=2).rejection, "incident")

    def test_capped_fills_cannot_create_a_phantom_peak(self):
        book = opened()
        row = book.post(q(3, 119000), exits=(Exit("first", 111287), Exit("target", 111450)))
        self.assertEqual((row.exited, row.state.cash), ((11, 11), F("10058.63")))
        self.assertEqual((row.state.peak, row.state.max_drawdown, row.state.drawdown),
                         (row.state.cash, F("4.18") / 10000, 0))
        self.assertEqual(row.state.last_recovery_ms, 3)

    def test_unsupported_fill_paths_are_atomic_failures(self):
        for bid, exits in (
            (110999, ()), (110999, (Exit("clock", 110997),)),
            (110999, (Exit("stop", 110999),)), (111287, ()),
            (111300, (Exit("first", 111286),)), (111500, (Exit("target", 111450),)),
            (111500, (Exit("first", 111287), Exit("target", 111287))),
            (111287, (Exit("first", 111287), Exit("target", 111450))),
            (111500, (Exit("first", 111287), Exit("first", 111287))),
        ):
            with self.subTest(bid=bid, exits=exits):
                book = opened()
                prior = book.state
                with self.assertRaises(InputError):
                    book.post(q(3, bid), exits=exits)
                self.assertEqual(book.state, prior)
                self.assertTrue(book.halted)
        for bid, enter in ((111140, True), (110900, False)):
            book = Book("base", funded_ms=0)
            book.post(q(1, 111140), plan=CL)
            with self.assertRaises(InputError):
                book.post(q(2, bid), enter=enter)
            self.assertEqual(book.state.reserved, 22)

    def test_decision_and_snapshot_isolation(self):
        book = Book("base", funded_ms=0)
        plan = replace(CL, weight=F(1, 2))
        event = q(1, 111140)
        row = book.post(event, plan=plan)
        object.__setattr__(plan, "entry", 1)
        object.__setattr__(row.state.commitment.plan, "stop", 1)
        object.__setattr__(row.state.equity, "_numerator", 1)
        self.assertEqual((book.state.equity, book.state.commitment.plan.stop), (10000, CL.stop))
        self.assertEqual(Book("base", funded_ms=0).state.equity, 10000)
        self.assertIsNone(book.post(event, plan=replace(CL, weight=F(1, 2))))
        with self.assertRaisesRegex(InputError, "conflicting-posting"):
            book.post(event, plan=CL)
        self.assertTrue(book.halted)

    def test_unsupported_instructions(self):
        for params in (dict(origin=True), dict(side="flat"), dict(stop=CL.entry),
                       dict(weight=0.5), dict(cap_steps=101), dict(split=1)):
            with self.assertRaises(InputError):
                replace(CL, **params)
        for kwargs in (dict(plan=CL, claim=1), dict(enter=True), dict(exits=[]),
                       dict(unresolved=True), dict(free=1.0), dict(cancel=True),
                       dict(enter=True, plan=CL), dict(covered=False), dict(claim=False)):
            book = Book("base", funded_ms=0)
            with self.assertRaises(InputError):
                book.post(q(1, 111140), **kwargs)
            self.assertTrue(book.halted)
            self.assertFalse(book.state.occupied)
        for event in (Clock(seq=1, order=1, receipt_ms=1), replace(q(1, 111140), tradeable=False)):
            with self.assertRaisesRegex(InputError, "missing-executable-quote"):
                Book("base", funded_ms=0).post(event, plan=CL)
