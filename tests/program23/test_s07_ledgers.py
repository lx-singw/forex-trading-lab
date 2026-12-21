"""Replay only the injected S04 accounting slices, independently of the answer key.

The adapter supplies pretranslated levels and simulated fills to the funding
book. General strategy execution and durable recovery remain S08 and S09 work.
"""

from copy import deepcopy
from decimal import Context, Decimal, Inexact, localcontext
import unittest

from forex_demo_lab.program23 import Clock, Quote
from forex_demo_lab.program23.funding import Book, Exit, Plan
from forex_demo_lab.program23.sizing import costs

from .harness import Divergence, compare, require
from .ledgers import Fill, LEDGERS, Posting


BASE = 110000
# 1970-01-07 is a Wednesday. The ICT example begins at 08:50:04 New York.
WED = 6 * 86400000
NY_MORNING = WED + (13 * 3600 + 50 * 60 + 4) * 1000


def dollars(value):
    """The S04 oracle requires Decimal. Reject any inexact conversion."""
    if value is None:
        return None
    with localcontext(Context(prec=64, traps=[Inexact])):
        return Decimal(value.numerator) / value.denominator


def exits_at(order, tick, sign, slip, first_paid):
    mark = tick.bid if sign == 1 else tick.ask
    slipped = BASE + mark - sign * slip
    if (mark - order.stop) * sign <= 0:
        return (Exit("stop", slipped),)
    exits = []
    if order.first is not None and not first_paid and (mark - order.first) * sign >= 0:
        exits.append(Exit("first", BASE + order.first))
    if (mark - order.target) * sign >= 0:
        exits.append(Exit("target", BASE + order.target))
    elif tick.kind == "close":
        exits.append(Exit("clock", slipped))
    return tuple(exits)


def replay(profile, order, tape):
    """Supply only the current delivery, using original source and receipt times."""
    start = NY_MORNING if order.policy == "ICT-A" else WED + 86390000
    book = Book(profile, funded_ms=start)
    slip = costs(profile).slip
    sign = 1 if order.side == "buy" else -1
    quotes = clocks = 0
    visited = spent = first_paid = False
    for n, tick in enumerate(tape, 1):
        at = start + tick.ms
        before = book.state
        actions = []
        if tick.kind in ("roll", "restart", "end"):
            clocks += 1
            if tick.kind == "restart":
                book = deepcopy(book)
                require(book.state == before, "in-memory funding restore diverged")
            event = Clock(seq=clocks, order=n, receipt_ms=at)
            update = book.post(event, unresolved=tick.kind == "end")
            actions.append({"restart": "restore", "roll": "roll", "end": "unresolved"}[tick.kind])
        else:
            quotes += 1
            event = Quote(seq=quotes, order=n, source_ms=at, receipt_ms=at,
                          bid=BASE + tick.bid, ask=BASE + tick.ask)
            pay = tick.ask if sign == 1 else tick.bid
            entry = order.limit if order.limit is not None else pay + sign * slip
            plan = None
            if n == 1 or tick.rival:
                plan = Plan(origin=n, side=order.side, entry=BASE + entry,
                            stop=BASE + order.stop, split=order.first is not None)
            enter = ((n == 1 and order.limit is None)
                     or (before.reserved > 0 and (pay - entry) * sign <= 0))
            exits = exits_at(order, tick, sign, slip, first_paid) if before.held or enter else ()

            # Both JeaFx visit witnesses use a buy limit at the upper bid edge.
            cancel = False
            if before.reserved and not enter:
                if order.policy == "JEA-A" and visited and tick.bid > entry:
                    cancel = spent = True
                    actions.append("retire")
                elif order.policy == "JEA-A" and not visited and tick.bid <= entry:
                    visited = True
                    actions.append("visit")
                else:
                    actions.append("wait")
            update = book.post(event, plan=plan, enter=enter, exits=exits, cancel=cancel)
            if n == 1 and update.state.reserved:
                actions.append("reserve")
            if update.entered:
                actions.append(Fill("entry", entry, update.entered))
                if update.protected == BASE + order.stop:
                    actions.append("protect")
            for fill, qty in zip(exits, update.exited, strict=True):
                actions.append(Fill(fill.kind, fill.price - BASE, qty))
                first_paid |= fill.kind == "first"
            if update.state.paused and not before.paused:
                actions.append("pause")
            if tick.rival and update.rejection == ("paused" if before.paused else "busy"):
                actions.append("block:" + tick.rival)
            if not actions:
                actions.append("spent" if spent else "flat")

        state = update.state
        if state.held:
            require(state.stop == BASE + order.stop, "lost or changed protection")
        yield Posting(tuple(actions), state.reserved, state.held, dollars(update.gross),
                      dollars(update.fees), dollars(update.carry), dollars(state.cash),
                      dollars(state.equity), dollars(state.reference), state.paused)


class LedgerTests(unittest.TestCase):
    def test_all_22_ledgers_and_78_postings(self):
        observed = 0
        for name, path in LEDGERS.items():
            with self.subTest(name=name):
                rows = tuple(replay(path.cost, path.order, path.tape))
                compare(name, path.expected, rows)
                observed += len(rows)
        self.assertEqual((len(LEDGERS), observed), (22, 78))

    def test_every_prefix_matches_replay(self):
        for name, path in LEDGERS.items():
            full = tuple(replay(path.cost, path.order, path.tape))
            for end in range(1, len(path.tape) + 1):
                with self.subTest(name=name, end=end):
                    compare(name, full[:end], replay(path.cost, path.order, path.tape[:end]))

    def test_cash_mutation_detected(self):
        path = LEDGERS["both-capped"]
        rows = list(replay(path.cost, path.order, path.tape))
        rows[-1] = rows[-1]._replace(cash=rows[-1].cash + Decimal("0.01"))
        with self.assertRaisesRegex(Divergence, "both-capped step 3 cash"):
            compare("both-capped", path.expected, rows)

    def test_altered_stop_and_financing_clock(self):
        # JEA/X10. Move the exit onto midnight. Only the live 22 steps owe
        # Wednesday financing. The prior mark, not the closing quote, sets D.
        path = LEDGERS["visit-to-target"]
        tape = path.tape[:-1]
        for bid, cash in ((1650, "10110.88"), (900, "9956.44")):
            last = path.tape[-1]._replace(ms=10000, bid=bid, ask=bid + 10)
            rows = tuple(replay(path.cost, path.order, (*tape, last)))
            compare("JEA/X10", path.expected[:-1], rows[:-1])
            self.assertEqual(rows[-1].reference, Decimal("9995.82"))
            self.assertEqual(rows[-1].carry, Decimal("1.98"))
            self.assertEqual(rows[-1].fees, Decimal("0.77"))
            self.assertEqual(rows[-1].cash, Decimal(cash))
            self.assertEqual(rows[-1].equity, rows[-1].cash)
