"""S27. Check each original cash row against two distinct S08 quote paths."""

from dataclasses import replace
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import unittest

from forex_demo_lab.program23 import Clock, Quote, Watermark
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.simulation import Partition, Signal, Simulator

from .g3_ledger import audit


ROOT = Path(__file__).resolve().parents[2]
BASE = 110000
MIDNIGHT = 7 * 86400000  # Thursday, 8 January 1970 UTC
PROFILES = ("base", "adverse")

# Fabricated bid figures from the strategy cards and WALKTHROUGHs, before
# pricing. Each tuple gives the activation bid, limit, anchor and chart target.
JEA = {
    "A": (1120, 1080, 980, 1600),
    "B": (1190, 1100, 1030, 1600),
    "C": (1230, None, 1360, 800),  # the chapter uses the sale
    "D": (1270, None, 1050, 2100),
}
MAYNE = {
    "A": (1140, None, 1050, 1900),
    "B": (1504, 1460, 1290, 2000),
    "C": (2020, 1850, 1620, 2500),
    "D": (1504, 1420, 1290, 2000),
    "E": (1240, None, 1180, 1600),
}
ICT = {
    "A": (1400, 1340, 1180, 2000),
    "B": (1390, 1267, 1180, 2000),
    "C": (1490, 1450, 1320, 2000),
    "D": (1390, None, 1260, 2000),
    "E": (1400, None, 1150, 2000),
    "F": (1390, 1320, 1180, 2000),
    "G": (1190, None, 1150, 2000),
    "H": (1400, 1340, 1180, 2000),
}


def chapter(collection):
    """Read only the pinned Phase 0 chapter. Keep the answer key out of S08."""
    name = f"docs/{collection}/EXECUTION.md"
    pins = (ROOT / "docs/strategy-program/s01/sources.sha256").read_text(encoding="utf-8")
    source = (ROOT / name).read_bytes()
    if f"{sha256(source).hexdigest()}  {name}" not in pins.splitlines():
        raise AssertionError("changed cash examples")
    for line in source.decode().splitlines():
        if line.startswith("| "):
            yield tuple(x.strip().removeprefix("$") for x in line.split("|")[1:-1])


def mirror(points, pivot=3000):
    return tuple(pivot - p if p is not None else None for p in points)


def replay(policy, profile, side, prices, outcome, *, overnight=False):
    start = MIDNIGHT - (6000 if overnight else 11 * 3600000)
    end = start + 10000
    session = Session(date(1970, 1, 7), start, end)
    engine = Simulator(policy, profile, sessions=(session,), frames=("M5",),
                       known_ms=start - 1, partition=Partition(end - 2000, end - 1000, end))
    bid, limit, anchor, target = prices
    signal = Signal(1, side, BASE + anchor, BASE + target, end - 2000,
                    limit=BASE + limit if limit is not None else None)
    tape = [Clock(seq=1, order=1, receipt_ms=start)]

    def tick(delta, price, spread=10):
        now = start + delta
        seq = 1 + sum(isinstance(e, Quote) for e in tape)
        tape.append(Quote(seq=seq, order=len(tape) + 1, source_ms=now, receipt_ms=now,
                          bid=BASE + price, ask=BASE + price + spread))

    tick(2001, bid)
    sign = 1 if side == "buy" else -1
    if limit is not None:
        tick(3000, limit - (10 if sign == 1 and not policy.startswith("CL-") else 0))
    if policy.startswith("CL-"):
        tick(4000, 1300 if sign == 1 else 1100)  # through the first cap
    else:
        tick(4000, (limit or bid) + sign * 15)
    if overnight:
        tape.append(Clock(seq=2, order=len(tape) + 1, receipt_ms=MIDNIGHT))
    terminal = target if outcome == "target" else anchor - sign
    tick(7000, terminal)
    tape.append(Watermark(seq=1 + sum(isinstance(e, Quote) for e in tape),
                          order=len(tape) + 1, until_ms=end, receipt_ms=end))
    rows = [engine.push(tape[0], signals=(signal,))]
    rows.extend(engine.push(e) for e in tape[1:])
    engine.require_complete()
    if audit(policy, profile, rows, funded_ms=start, events=tape) != len(tape):
        raise AssertionError("missing event")
    return rows, tape


class CashTests(unittest.TestCase):
    def verify_trade(self, policy, profile, side, prices, distance, lots, loss, *,
                     entry=None, room=None, gain=None, per_lot=None):
        for outcome in ("stop", "target"):
            with self.subTest(policy=policy, side=side, profile=profile, exit=outcome):
                rows, _ = replay(policy, profile, side, prices, outcome)
                first, last = (f for r in rows for f in r.fills)
                self.assertEqual((first.kind, last.kind), ("entry", outcome))
                terms = rows[1].active.terms
                size = rows[1].update.state.commitment.size
                self.assertEqual((first.steps, last.steps, size.steps), (lots * 100,) * 3)
                self.assertEqual((size.budget, size.risk), (25, loss))
                self.assertEqual(abs(first.price - terms.plan.stop), distance)
                if entry is not None:
                    self.assertEqual(first.price - BASE, entry)
                    self.assertEqual(abs(first.price - terms.target), room)
                if per_lot is not None:
                    self.assertEqual(size.risk / lots, per_lot)
                net = rows[-1].update.state.cash - 10000
                self.assertEqual(net, -loss if outcome == "stop" else gain)

    def test_jea_x08(self):
        expected = [row for row in chapter("jeafx") if len(row) == 9 and row[0] in JEA]
        self.assertEqual([r[0] for r in expected], list(JEA))
        for letter, *columns in expected:
            side = "sell" if letter == "C" else "buy"
            for i, profile in enumerate(PROFILES):
                d, per_lot, lots, loss = map(F, columns[4*i:4*i+4])
                # The chapter gives risk only. Compute target net separately
                # from the card's limit or executable market-side quote.
                bid, limit, _, target = JEA[letter]
                paid = limit or (bid - (2, 5)[i] if side == "sell" else bid + (12, 15)[i])
                reward = paid - target - 10 if side == "sell" else target - paid
                gain = lots * (reward - (7, 10)[i])
                self.verify_trade("JEA-" + letter, profile, side, JEA[letter], d, lots, loss,
                                  per_lot=per_lot, entry=paid, room=reward, gain=gain)

    def check_chapter(self, folder, prefix, drawings):
        expected = [row for row in chapter(folder)
                    if len(row) == 8 and row[0] in drawings and row[1] in ("Buy", "Sell")]
        cases = [(letter, side) for letter in drawings for side in ("Buy", "Sell")]
        self.assertEqual([r[:2] for r in expected], cases * 2)
        for i, (letter, direction, *columns) in enumerate(expected):
            profile = PROFILES[i // len(cases)]
            prices = drawings[letter]
            if direction == "Sell":
                prices = mirror(prices)
            entry, d, room, lots, loss, gain = map(F, columns)
            self.verify_trade(prefix + letter, profile, direction.lower(), prices, d, lots,
                              loss, entry=entry, room=room, gain=gain)

    def test_tm_x09(self):
        self.check_chapter("trader-mayne", "TM-", MAYNE)

    def test_ict_x10(self):
        self.check_chapter("ict", "ICT-", ICT)

    def test_cl_v02(self):
        for policy in ("CL-A", "CL-B", "CL-C"):
            for profile in PROFILES:
                for side in ("buy", "sell"):
                    prices = (1160, 1085, 1000, 1450)
                    if side == "sell":
                        prices = mirror(prices, 2400)
                    for outcome in ("stop", "target"):
                        with self.subTest(policy=policy, profile=profile, side=side, exit=outcome):
                            rows, _ = replay(policy, profile, side, prices, outcome, overnight=True)
                            a, b, c = (f for r in rows for f in r.fills)
                            self.assertEqual((a.kind, b.kind, c.kind), ("entry", "first", outcome))
                            self.assertEqual((a.steps, b.steps, c.steps), (22, 11, 11))
                            debit = F("0.99") if side == "buy" else F("0.495")
                            self.assertEqual(rows[-1].update.state.carry,
                                             debit * (2 if profile == "adverse" else 1))

    def test_jea_v02(self):
        for profile in PROFILES:
            for letter, prices in JEA.items():
                for side in ("buy", "sell"):
                    if (side == "sell") != (letter == "C"):
                        points = mirror(prices, 3000 if letter == "D" else 2400)
                    else:
                        points = prices
                    for outcome in ("stop", "target"):
                        with self.subTest(policy=letter, profile=profile, side=side, exit=outcome):
                            rows, _ = replay("JEA-" + letter, profile, side, points,
                                             outcome, overnight=True)
                            final = rows[-1].update.state
                            self.assertGreater(final.carry, 0)
                            self.assertGreater(final.max_drawdown, 0)
                            if letter == "D" and side == "buy" and profile == "base":
                                self.assertEqual(final.carry, F("0.90"))
                                net = F("80.20") if outcome == "target" else F("-25.10")
                                self.assertEqual(final.cash, 10000 + net)

    def test_corrupt_receipts(self):
        rows, tape = replay("CL-A", "base", "buy", (1160, 1085, 1000, 1450),
                            "target", overnight=True)
        partial, roll, final = rows[3:6]
        fill, = partial.fills
        boundary, = roll.update.boundaries

        def change_state(row, **fields):
            state = replace(row.update.state, **fields)
            return replace(row, update=replace(row.update, state=state))

        for i, field, changed in (
            (3, "fills", replace(partial, fills=(replace(fill, price=fill.price + 1),))),
            (3, "postings", replace(partial, update=replace(partial.update, fees=F(0)))),
            (3, "equity", change_state(partial, equity=partial.update.state.equity + F("0.01"))),
            (3, "drawdown", change_state(partial, peak=F(10000))),
            (4, "boundary", replace(roll, update=replace(
                roll.update, boundaries=(replace(boundary, carry=F(0)),)))),
            (5, "drawdown", change_state(final, max_drawdown=F(0))),
        ):
            with self.subTest(field=field, index=i):
                with self.assertRaisesRegex(AssertionError, f"event {i+1} {field}"):
                    audit("CL-A", "base", [*rows[:i], changed, *rows[i+1:]], events=tape)
        self.assertEqual(audit("CL-A", "base", [*rows, None], events=[*tape, tape[2]]),
                         len(rows))
        with self.assertRaisesRegex(AssertionError, "missing receipt"):
            audit("CL-A", "base", [*rows[:-1], None], events=tape)
        tape[2] = replace(tape[2], seq=99)
        with self.assertRaisesRegex(AssertionError, "event 3 source"):
            audit("CL-A", "base", rows, events=tape)
