"""Let S08 choose every fill on the independent S04 accounting tapes.

The prior intent and partition are fixed before the first decision. Only the
test consumes S04 postings and action labels. A restart copies in-memory
state. Crash and durable checkpoint tests belong to S09.
"""

from copy import deepcopy
from dataclasses import replace
from datetime import date
from decimal import Context, Decimal as D, Inexact, localcontext
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote, Watermark
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.civil import Session, sessions
from forex_demo_lab.program23.simulation import Partition, Signal, Simulator

from .harness import audit, compare, require
from .ledgers import CL, CL_SHORT, IE, JEA, LEDGERS, TM_B, Event, Fill, Posting


BASE = 110000
WED = date(1970, 1, 7)
# 23:59:50 UTC on Wednesday, or 08:50:04 New York for ICT-A.
LATE = 7 * 86400000 - 10000
MORNING = 6 * 86400000 + (13 * 3600 + 50 * 60 + 4) * 1000
BRIEF = Partition(LATE + 2000, LATE + 2000, LATE + 3000)


def horizon(name, order):
    """The short settlement witness has a predeclared close, even on a prefix."""
    if name == "missing-settlement":
        return BRIEF
    end = MORNING + 8 * 3600000 if order.policy == "ICT-A" else LATE + 3600000
    return Partition(end - 1000, end - 1000, end)


def chart_signal(order, expiry):
    # Undo the translations in the S04 order terms. Every short illustration
    # and every CL buy in these fixtures specifies ten points at activation.
    # Never infer a spread from a later observation.
    short = order.side == "sell"
    x = order.limit
    if order.policy == "CL-A" and not short:
        x -= 10
    return Signal(origin=1, side=order.side,
                  anchor=BASE + order.stop + (-11 if short else 1),
                  target=BASE + order.target - (10 if short else 0),
                  expires_ms=expiry, limit=None if x is None else BASE + x)


def armed(profile, order, window, *, start=LATE, calendar=None):
    if calendar is None:
        calendar = (Session(WED, start - 3000, window.end_ms),)
    sim = Simulator(order.policy, profile, sessions=calendar, frames=("M5",),
                    known_ms=calendar[0].start_ms - 1, partition=window)
    signal = chart_signal(order, min(start + 300000, window.last_entry_ms))
    sim.push(Clock(seq=1, order=1, receipt_ms=start - 2001), signals=(signal,))
    require(sim.state.waiting == signal.origin and not sim.state.held, "initial intent")
    return sim, signal


def quote(seq, order, at, tick):
    return Quote(seq=seq, order=order, receipt_ms=at, source_ms=at,
                 bid=BASE + tick.bid, ask=BASE + tick.ask)


def dollars(value):
    if value is None:
        return None
    with localcontext(Context(prec=64, traps=[Inexact])):
        return D(value.numerator) / value.denominator


def replay(profile, order, tape, *, window):
    """Translate simulator observations back into the original S04 record format."""
    start = MORNING if order.policy == "ICT-A" else LATE
    sim, signal = armed(profile, order, window, start=start)
    quotes, clocks = 0, 1
    retired = False
    for n, tick in enumerate(tape, 2):
        at = start + tick.ms
        if tick.kind == "restart":
            previous = sim.state
            sim = deepcopy(sim)
            require(previous == sim.state, "restore changed account")
        if tick.bid is None:
            clocks += 1
            event = Clock(seq=clocks, order=n, receipt_ms=at)
        else:
            quotes += 1
            event = quote(quotes, n, at, tick)
        rivals = (replace(signal, origin=ord(tick.rival)),) if tick.rival else ()
        result = sim.push(event, signals=rivals)
        row = result.update
        state = row.state
        actions = ["restore"] if tick.kind == "restart" else []
        fills, blocked = iter(result.fills), iter(result.blocked)
        for action in result.actions:
            if action in ("entry", "first", "target", "stop", "clock"):
                fill = next(fills, None)
                require(fill and fill.kind == action, "fill out of order")
                actions.append(Fill(fill.kind, fill.price - BASE, fill.steps))
            elif action == "protect":
                require(row.protected == BASE + order.stop, "missing entry protection")
                actions.append(action)
            elif action == "block":
                actions.append("block:" + chr(next(blocked)))
            elif action == "reject" and row.rejection == "paused" and result.blocked:
                # S04 records one block for the rival rejected by the day latch.
                require(state.paused and tick.rival, "unexpected pause rejection")
            else:
                actions.append(action)
        require(next(fills, None) is None and next(blocked, None) is None, "unreported action")
        retired |= "retire" in actions
        if not actions:
            actions.append("spent" if retired else "flat")
        if state.held:
            require(state.stop == BASE + order.stop, "lost residual protection")
        yield Posting(tuple(actions), state.reserved, state.held, dollars(row.gross),
                      dollars(row.fees), dollars(row.carry), dollars(state.cash),
                      dollars(state.equity), dollars(state.reference), state.paused)


def ohlc(tape, field):
    values = [getattr(tick, field) for tick in tape]
    return values[0], max(values), min(values), values[-1]


def opening(order):
    if order is IE:
        return (Event(0, 1096, 1106),)
    if order is JEA:
        return (Event(0, 1280, 1290), Event(1000, 1070, 1080))
    if order is TM_B:
        return (Event(0, 1500, 1510), Event(1000, 1450, 1460))
    raise AssertionError("unsupported opening fixture")


class LedgerTests(unittest.TestCase):
    def test_all_22_ledgers_and_78_postings(self):
        count = 0
        for name, path in LEDGERS.items():
            with self.subTest(name=name):
                rows = tuple(replay(path.cost, path.order, path.tape, window=horizon(name, path.order)))
                compare(name, path.expected, rows)
                audit(name, replace(path, expected=rows))
                count += len(rows)
        self.assertEqual((len(LEDGERS), count), (22, 78))

    def test_all_prefixes(self):
        for name, path in LEDGERS.items():
            window = horizon(name, path.order)
            full = tuple(replay(path.cost, path.order, path.tape, window=window))
            for n in range(1, len(full) + 1):
                with self.subTest(name=name, n=n):
                    compare(name, full[:n], replay(path.cost, path.order, path.tape[:n], window=window))

    def test_identical_ohlc_distinct_split_outcomes(self):
        early = LEDGERS["high-before-fill"].tape
        late = LEDGERS["fill-before-high"].tape
        for field in ("bid", "ask"):
            self.assertEqual(ohlc(early, field), ohlc(late, field))
        end = LATE + 10000
        window = horizon("", CL)
        calendar = (Session(WED, end - 300000, window.end_ms),)
        for tape, cash in ((early, "9976.90"), (late, "10008.80")):
            sim, _ = armed("base", CL, window, calendar=calendar)
            for n, tick in enumerate(tape, 1):
                result = sim.push(quote(n, n + 1, LATE + tick.ms, tick))
                self.assertEqual(result.publication.bars, ())
            self.assertEqual(sim.state.cash, F(cash))
            proof = Watermark(seq=6, order=7, receipt_ms=end, until_ms=end)
            bar, = sim.push(proof).publication.bars
            self.assertEqual((bar.open, bar.high, bar.low, bar.close),
                             tuple(BASE + p for p in ohlc(early, "bid")))
            self.assertEqual(sim.state.cash, F(cash))

    def test_cl_worked_examples(self):
        # CL/E07. Mirror executable sides about 1205. No look-ahead into the
        # quote following the decision, including for the gap through a stop.
        for order in (CL, CL_SHORT):
            for profile, fee, debit, nets in (
                ("base", "1.54", ("0.99", "0.495"), ("58.63", "8.80", "-23.10", "-44.88")),
                ("adverse", "2.20", ("1.98", "0.99"), ("57.97", "7.81", "-24.42", "-46.20")),
            ):
                def tick(at, bid):
                    if order.side == "buy":
                        return Event(at, bid, bid + 10)
                    return Event(at, 2400 - bid, 2410 - bid)

                seed = (tick(0, 1140), tick(1000, 1085))
                for tail, net in zip(((1500,), (1287, 999), (999,), (900,)), nets, strict=True):
                    tape = seed + tuple(tick(2000 + n, bid) for n, bid in enumerate(tail))
                    rows = tuple(replay(profile, order, tape, window=horizon("", order)))
                    self.assertEqual(rows[1].fees, D(fee) / 2)
                    self.assertEqual(sum(row.fees for row in rows), D(fee))
                    self.assertEqual(sum(row.gross for row in rows), D(net) + D(fee))
                    self.assertEqual(rows[-1].cash, D(10000) + D(net))
                    self.assertEqual(rows[-1].equity, rows[-1].cash)
                tape = seed + (tick(2000, 1287), Event(10000, kind="roll"), tick(10001, 999))
                rows = tuple(replay(profile, order, tape, window=horizon("", order)))
                self.assertEqual((rows[2].fees, rows[-1].fees), (D(fee) / 4, D(fee) / 4))
                self.assertEqual(rows[3].carry, D(debit[0] if order.side == "buy" else debit[1]))
                self.assertEqual(rows[-1].cash, 10000 + D(nets[1]) - rows[3].carry)

    def test_target_and_stop_order_for_full_exits(self):
        for order, high, low, win, loss in ((JEA, 1700, 900, "10112.86", "9958.42"),
                                           (TM_B, 2100, 1200, "10069.29", "9965.03")):
            shapes = []
            for a, b, payout in ((high, low, win), (low, high, loss)):
                tape = opening(order) + (Event(2000, a, a + 10), Event(3000, b, b + 10),
                                         Event(4000, 1390, 1400))
                shapes.append((ohlc(tape, "bid"), ohlc(tape, "ask")))
                rows = tuple(replay("base", order, tape, window=horizon("", order)))
                self.assertEqual(rows[-1].cash, D(payout))
                self.assertEqual(rows[2].actions[0].kind, "target" if a == high else "stop")
            self.assertEqual(*shapes)

    def test_ohlc_alone_unresolved(self):
        for order in (JEA, TM_B):
            sim, _ = armed("base", order, horizon("", order))
            for n, tick in enumerate(opening(order), 1):
                sim.push(quote(n, n + 1, LATE + tick.ms, tick))
            prior = sim.state
            self.assertGreater(prior.held, 0)
            bar = Bar(symbol="EURUSD", frame="M5", start_ms=LATE + 10000, end_ms=LATE + 310000,
                      slot=1, open=111500, high=112100, low=110900, close=111390,
                      published_ms=LATE + 310000, order=4)
            with self.assertRaises(InputError):
                sim.push(bar)
            self.assertTrue(sim.halted)
            self.assertEqual(sim.state, prior)
            with self.assertRaises(InputError):
                sim.require_complete()

    def test_wednesday_partial_and_weekend_gap(self):
        # CL/E09. Move the first exit from before to after the same rollover.
        roll = Event(10000, kind="roll")
        for tail, expected in (((Event(2000, 1287, 1297), roll), "0.99"),
                               ((roll, Event(10001, 1287, 1297)), "1.98")):
            tape = (Event(0, 1140, 1150), Event(1000, 1085, 1095)) + tail
            rows = tuple(replay("base", CL, tape, window=horizon("", CL)))
            self.assertEqual(sum(r.carry for r in rows), D(expected))
            self.assertEqual(rows[-1].held, 11)

        # A real scheduled Friday break interrupts the synthetic price tape.
        # Only Friday's debit accrues before the Sunday reopening observation.
        week = sessions(date(2026, 3, 2), 2)
        close, reopen = week[4].end_ms, week[5].start_ms
        start = close - 10000
        end = reopen + 3600000
        calendar = (Session(week[4].day, start - 3000, close), Session(week[5].day, reopen, end))
        window = Partition(end - 1000, end - 1000, end)
        sim, _ = armed("base", CL, window, start=start, calendar=calendar)
        for n, tick in enumerate(LEDGERS["split-carry"].tape[:3], 1):
            sim.push(quote(n, n + 1, start + tick.ms, tick))
        final = sim.push(quote(4, 5, reopen, Event(0, 100, 110)))
        self.assertEqual([r.carry for r in final.update.boundaries], [F("0.33"), 0])
        self.assertEqual(final.update.state.reference, F("10040.15"))
        self.assertEqual((final.fills[0].kind, final.fills[0].price), ("stop", BASE + 98))
        self.assertEqual((sim.state.cash, sim.state.paused), (F("9909.58"), True))

    def test_protection_before_forced(self):
        for order, loss_bid in ((JEA, 900), (IE, 900), (TM_B, 1200)):
            tape = opening(order) + (Event(2000, loss_bid, loss_bid + 10),)
            rows = tuple(replay("base", order, tape, window=BRIEF))
            self.assertEqual(rows[-1].actions, (Fill("stop", loss_bid - 2, rows[-2].held),))
            self.assertEqual(rows[-1].held, 0)

    def test_missing_settlement_cannot_borrow(self):
        for order in (JEA, IE, TM_B):
            sim, _ = armed("base", order, BRIEF)
            for n, tick in enumerate(opening(order), 1):
                sim.push(quote(n, n + 1, LATE + tick.ms, tick))
            prior = sim.state
            result = sim.push(Clock(seq=2, order=len(opening(order)) + 2, receipt_ms=BRIEF.end_ms))
            self.assertIn("unresolved", result.actions)
            self.assertEqual((sim.state.held, sim.state.equity), (prior.held, None))
            self.assertTrue(sim.halted)
            with self.assertRaises(InputError):
                sim.push(quote(len(opening(order)) + 1, len(opening(order)) + 3,
                               BRIEF.end_ms + 1, Event(0, 2000, 2010)))
            with self.assertRaises(InputError):
                sim.require_complete()
            self.assertEqual((sim.state.held, sim.state.cash), (prior.held, prior.cash))
