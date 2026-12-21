"""P23-S09. Replay the same invented instructions through real, reopened storage."""

from dataclasses import replace
from datetime import date
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23 import Clock, Quote
from forex_demo_lab.program23.checkpoint import Checkpoint, Delivery, Plan, RecoveryError
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.simulation import Partition, Signal, Simulator

from .harness import audit, compare, require
from .ledgers import LEDGERS, Fill, Posting
from .test_s08_ledgers import BASE, LATE, MORNING, WED, chart_signal, dollars, horizon, quote


DAY = 86_400_000


def ledger(name):
    """Adapt only S04 inputs. A restart marker carries an ordinary Clock."""
    path = LEDGERS[name]
    order = path.order
    window = horizon(name, order)
    start = MORNING if order.policy == "ICT-A" else LATE
    plan = Plan(order.policy, path.cost, sessions=(Session(WED, start - 3000, window.end_ms),),
                frames=("M5",), known_ms=start - 3001, partition=window)
    signal = chart_signal(order, min(start + 300000, window.last_entry_ms))
    tape = [Delivery(Clock(seq=1, order=1, receipt_ms=start - 2001), signals=(signal,))]
    quotes, clocks = 0, 1
    for n, tick in enumerate(path.tape, 2):
        at = start + tick.ms
        if tick.bid is None:
            clocks += 1
            event = Clock(seq=clocks, order=n, receipt_ms=at)
        else:
            quotes += 1
            event = quote(quotes, n, at, tick)
        rivals = (replace(signal, origin=ord(tick.rival)),) if tick.rival else ()
        tape.append(Delivery(event, signals=rivals))
    return plan, tuple(tape)


def _postings(path, results):
    """Project recovered receipts onto the hand ledger, including residual stops."""
    require(results[0].actions == ("claim",), "missing initial claim")
    retired = False
    for tick, result in zip(path.tape, results[1:], strict=True):
        row = result.update
        state = row.state
        actions = ["restore"] if tick.kind == "restart" else []
        fills, blocked = iter(result.fills), iter(result.blocked)
        for action in result.actions:
            if action in ("entry", "first", "target", "stop", "clock"):
                fill = next(fills)
                require(fill.kind == action, "wrong fill order")
                actions.append(Fill(action, fill.price - BASE, fill.steps))
            elif action == "block":
                actions.append("block:" + chr(next(blocked)))
            elif action == "reject" and row.rejection == "paused" and result.blocked:
                require(state.paused and tick.rival, "unexpected pause rejection")
            else:
                actions.append(action)
        require(next(fills, None) is None and next(blocked, None) is None, "extra action")
        if row.entered:
            require(row.protected == BASE + path.order.stop, "entry stop lost")
        if state.held:
            require(state.stop == BASE + path.order.stop, "residual stop lost")
        retired |= "retire" in actions
        if not actions:
            actions.append("spent" if retired else "flat")
        yield Posting(tuple(actions), state.reserved, state.held, dollars(row.gross),
                      dollars(row.fees), dollars(row.carry), dollars(state.cash),
                      dollars(state.equity), dollars(state.reference), state.paused)


def _serial(plan, tape):
    sim = Simulator(plan.policy, plan.profile, sessions=plan.sessions, frames=plan.frames,
                    known_ms=plan.known_ms, partition=plan.partition,
                    holidays=plan.holidays, max_gap_ms=plan.max_gap_ms)
    for d in tape:
        row = sim.push(d.event, signals=d.signals, price_veto=d.price_veto,
                       invalidated=d.invalidated, free=d.free, covered=d.covered)
        yield row, sim.state, sim.active, sim.halted


def _restarted(plan, tape, serial, width=1):
    with TemporaryDirectory(dir="/tmp") as root:
        folder = Path(root)
        with Checkpoint.create(folder, plan, tape) as cp:
            previous = cp.digest
        expected = tuple(r[0] for r in serial)
        for start in range(0, len(tape), width):
            with Checkpoint.resume(folder, plan, tape) as cp:
                require((cp.cursor, cp.digest) == (start, previous), "changed journal tip")
                require(cp.results == expected[:start], "changed recovered prefix")
                if start:
                    require((cp.state, cp.active, cp.halted) == serial[start - 1][1:],
                            "changed state on resume")
                cp.advance(width)
                end = min(start + width, len(tape))
                require(cp.cursor == end and cp.results == expected[:end], "changed delivery")
                require((cp.state, cp.active, cp.halted) == serial[end - 1][1:],
                        "divergent account or ticket")
                previous = cp.digest
        with Checkpoint.resume(folder, plan, tape) as cp:
            require((cp.cursor, cp.digest, cp.results) == (len(tape), previous, expected),
                    "changed final stream")
            require((cp.state, cp.active, cp.halted) == serial[-1][1:], "changed final state")
            require(not cp.sealed, "unproved slice certified")
            return cp.digest, cp.results


def audited_ledgers():
    """Compare the entire event stream before auditing all durable S04 postings."""
    for name, path in LEDGERS.items():
        plan, tape = ledger(name)
        serial = tuple(_serial(plan, tape))
        single = _restarted(plan, tape, serial, len(tape))
        require(_restarted(plan, tape, serial, 2) == single, f"{name} split mismatch")
        restored = _restarted(plan, tape, serial)
        require(restored == single, f"{name} restart mismatch")
        observed = tuple(_postings(path, restored[1]))
        compare(name, path.expected, observed)
        audit(name, replace(path, expected=observed))
        yield name, observed


def recovered(plan, tape):
    return _restarted(plan, tape, tuple(_serial(plan, tape)))[1]


def _price(seq, order, at, bid, **kwargs):
    return Delivery(Quote(seq=seq, order=order, source_ms=at, receipt_ms=at,
                          bid=bid, ask=bid + 10), **kwargs)


def _clock(seq, order, at, *signals):
    return Delivery(Clock(seq=seq, order=order, receipt_ms=at), signals=signals)


def _plan(policy, sessions):
    end = sessions[-1].end_ms
    return Plan(policy, "base", sessions=sessions, frames=("H1",),
                known_ms=sessions[0].start_ms - 1, partition=Partition(end - 2, end - 1, end))


class EquivalenceTests(unittest.TestCase):
    def test_all_ledgers_at_every_boundary(self):
        rows = dict(audited_ledgers())
        self.assertEqual(rows.keys(), LEDGERS.keys())
        self.assertEqual((len(rows), sum(map(len, rows.values()))), (22, 78))

    def test_unsettled_liability_survives(self):
        for name, qty, stop in (("missing-settlement", 22, 110979), ("no-clock-exit", 14, 111179)):
            plan, tape = ledger(name)
            with TemporaryDirectory(dir="/tmp") as root:
                folder = Path(root)
                with Checkpoint.create(folder, plan, tape) as cp:
                    cp.advance(len(tape))
                    state = cp.state
                with Checkpoint.resume(folder, plan, tape) as cp:
                    self.assertTrue(cp.halted)
                    self.assertEqual((state.held, state.stop, state.equity), (qty, stop, None))
                    self.assertIn("unresolved-settlement", state.incidents)
                    self.assertEqual(cp.state, state)
                    with self.assertRaises(RecoveryError):
                        cp.seal()
                    self.assertFalse(cp.sealed)

    def test_rivals_spent_through_partial(self):
        plan, tape = ledger("fill-before-high")
        first = tape[0].signals[0]
        b, c, d, e = (replace(first, origin=n) for n in range(2, 6))
        tape = (tape[0], _clock(2, 2, LATE - 1, b, c),
                _price(1, 3, LATE, 111140), _price(2, 4, LATE + 1000, 111085),
                _price(3, 5, LATE + 2000, 111287), _clock(3, 6, LATE + 2100, d, e),
                _price(4, 7, LATE + 3000, 110999),
                _price(5, 8, LATE + 4000, 111140, signals=(first, b, c, d, e)))
        rows = recovered(plan, tape)
        self.assertEqual((rows[1].update.state.waiting, rows[1].blocked), (1, (2, 3)))
        self.assertEqual((rows[5].update.state.held, rows[5].blocked), (11, (4, 5)))
        self.assertEqual(rows[-1].blocked, (1, 2, 3, 4, 5))
        self.assertIsNone(rows[-1].selected)
        self.assertFalse(rows[-1].update.state.occupied)
        self.assertEqual(rows[-1].update.state.cash, F("10008.80"))

    def test_split_capacity_recovery(self):
        # One 0.01-lot step requires 111.095 margin plus 0.035 opening fee.
        for name, cash in (("fill-before-high", "10000.80"), ("both-capped", "10005.33")):
            plan, tape = ledger(name)
            thin = tape[:1] + (replace(tape[1], free=F("111.13")),) + tape[2:]
            rejected = recovered(plan, thin)
            self.assertEqual(rejected[1].update.rejection, "insufficient-margin")
            self.assertFalse(any(r.fills for r in rejected))
            self.assertEqual(rejected[-1].update.state.cash, 10000)
            funded = tape[:1] + (replace(tape[1], free=F("333.39")),) + tape[2:]
            rows = recovered(plan, funded)
            self.assertEqual(rows[1].update.state.reserved, 2)
            self.assertEqual([f.steps for r in rows for f in r.fills], [2, 1, 1])
            if name == "fill-before-high":
                self.assertEqual(rows[3].update.state.held, 1)
                self.assertEqual(rows[3].update.state.unpaid_exit_fee, F("0.035"))
                self.assertEqual(rows[4].before.stop, 110999)
            else:
                self.assertEqual(rows[3].update.exited, (1, 1))
            final = rows[-1].update.state
            self.assertEqual((final.held, final.cash, final.fees), (0, F(cash), F("0.14")))

    def test_redelivery_through_latch(self):
        plan, tape = ledger("market-wednesday")
        rival = replace(tape[0].signals[0], origin=2)
        tape = tape[:-1] + (_price(2, 5, LATE + 11000, 110600),
                            _clock(4, 6, LATE + 11001, rival))
        repeated = tuple(d for d in tape for _ in range(2)) + tape
        rows = recovered(plan, repeated)
        self.assertEqual(rows[:12:2], recovered(plan, tape))
        self.assertEqual(rows[1:12:2] + rows[12:], (None,) * 12)
        final = rows[10]
        self.assertEqual((final.blocked, final.vetoes), ((2,), ("paused",)))
        a = final.update.state
        self.assertEqual((a.carry, a.cash, a.pauses, a.held), (F("1.89"), F("9889.54"), 1, 0))

    def test_ict_redelivery(self):
        plan, tape = ledger("clock-exit")
        claim, reserve, entry, exit_quote = tape
        rows = recovered(plan, (claim, reserve, reserve, entry, entry, exit_quote, exit_quote))
        self.assertEqual((rows[2], rows[4], rows[6]), (None, None, None))
        self.assertEqual((rows[1].update.state.reserved, rows[3].update.state.held), (14, 14))
        self.assertEqual(rows[5].before.stop, 111179)
        self.assertEqual((rows[5].update.state.cash, rows[5].update.state.fees),
                         (F("10007.14"), F("0.98")))

    def test_weekend_gap(self):
        # Friday close and a declared break through Monday 00:00 UTC.
        friday, monday = 8 * DAY, 11 * DAY
        plan = _plan("IE-A", (Session(date(1970, 1, 9), friday, friday + DAY),
                              Session(date(1970, 1, 12), monday, monday + 60000)))
        signal = Signal(1, "buy", 111000, 111600, friday + 60000)
        paths = []
        for explicit in (True, False):
            clocks = tuple(_clock(i + 1, i + 2, friday + i * DAY) for i in range(1, 4))
            tape = (_clock(1, 1, friday, signal), _price(1, 2, friday + 2001, 111096))
            if explicit:
                tape += clocks
            tape += (_price(2, len(tape) + 1, monday + 1, 110600),)
            rows = recovered(plan, tape)
            boundaries = [b for r in rows for b in r.update.boundaries]
            self.assertEqual([b.day for b in boundaries], [9, 10, 11])
            self.assertEqual([b.carry for b in boundaries], [F("0.63"), 0, 0])
            self.assertEqual([b.held for b in boundaries], [21, 21, 21])
            self.assertEqual(rows[-1].fills[0].price, 110598)
            state = rows[-1].update.state
            self.assertEqual((state.reference, state.cash), (F("9994.96"), F("9890.80")))
            paths.append((boundaries, state))
        self.assertEqual(*paths)

    def test_comparator_carry(self):
        # ICT/X19 exercises generic comparator funding with an injected position.
        monday = 11 * DAY
        plan = _plan("C00", (Session(WED, LATE - 3000, 9 * DAY),
                             Session(date(1970, 1, 12), monday, monday + 60000)))
        signal = Signal(1, "buy", 109, 0, LATE + 60000)
        tape = (_clock(1, 1, LATE - 2001, signal), _price(1, 2, LATE, 110988, free=2221))
        for i in range(5):
            clock = _clock(i + 2, i + 3, (7 + i) * DAY)
            tape += (clock, clock)
        rows = recovered(plan, tape + (_price(2, 8, monday + 1, 110509),))
        boundaries = [b for r in rows if r for b in r.update.boundaries]
        self.assertEqual([b.carry for b in boundaries], [F("1.8"), F("0.6"), F("0.6"), 0, 0])
        self.assertEqual([b.day for b in boundaries], [7, 8, 9, 10, 11])
        self.assertEqual(rows[-1].fills[0].price, 110507)
        self.assertEqual(rows[-1].update.state.cash, 9897)

    def test_floating_latch_recovery(self):
        # A prior gain permits a 1% retracement without crossing protection.
        mon, tue, wed = 4 * DAY, 5 * DAY, 6 * DAY
        signal = Signal(1, "buy", 110892, 117500, mon + 60000)
        tape = (_clock(1, 1, mon, signal), _price(1, 2, mon + 2001, 110988, free=2221),
                _price(2, 3, tue - 1, 116009), _clock(2, 4, tue),
                _price(3, 5, tue + 1, 115462), _price(4, 6, tue + 2, 116012),
                _clock(3, 7, wed), _price(5, 8, wed + 1, 110891))
        for policy in ("IE-A", "TM-A"):
            plan = _plan(policy, (Session(date(1970, 1, 5), mon, wed + 60000),))
            rows = recovered(plan, tape)
            loss, recovered_mark, reset = (r.update.state for r in rows[4:7])
            self.assertEqual((loss.reference, loss.equity, loss.paused), (11000, 10890, True))
            self.assertEqual((recovered_mark.equity, recovered_mark.paused), (11000, True))
            for state in (loss, recovered_mark, reset):
                self.assertEqual((state.held, state.stop, state.pauses), (20, 110891, 1))
            self.assertEqual((reset.reference, reset.equity, reset.paused),
                             (11000, F("10999.40"), False))
            self.assertEqual(reset.carry, F("1.20"))
            self.assertEqual(rows[-1].fills[0].kind, "stop")
