"""S13 B03-B06. Controlled chart proof windows for the M15 child."""

from copy import deepcopy
from dataclasses import replace
import unittest

from forex_demo_lab.program23.bars import Bar, Publication
from forex_demo_lab.program23.events import InputError, Watermark
from forex_demo_lab.program23.intents import Ticket
from forex_demo_lab.program23.jea_a import Contact, Origin
from forex_demo_lab.program23.jea_b import Confirmed, _advance, _contact, _proposal
from forex_demo_lab.program23.jea_turn import freeze
from forex_demo_lab.program23.jea_zones import parent, zone
from forex_demo_lab.program23.sequence import Step

from .confirm_tapes import BASE, CARD, E, M15, T, fixture
from .test_s11_zones import H4, bid, daily, example


def _origin(number=10000, offset=0):
    bars = example()
    shift = E + offset - bars[-1].end_ms
    source = tuple(replace(b, start_ms=b.start_ms + shift, end_ms=b.end_ms + shift,
                           published_ms=b.published_ms + shift) for b in bars)
    return Origin(number, parent(source), zone(daily(1600)), bid(20, E + offset, 1280),
                  E + offset + 8 * H4, ())


def _quarter(i, values):
    opening, high, low, close = values
    start = T + i * M15
    return Bar(symbol="EURUSD", frame="M15", slot=i + 100, start_ms=start, end_ms=start + M15,
               open=opening, high=high, low=low, close=close, order=i + 100,
               published_ms=start + M15 + 100)


def _prefix(extra=None):
    highs = {-14: 1190, -9: 1140}
    if extra is not None:
        highs[extra] = 1135
    return tuple(_quarter(i, (1110, highs.get(i, 1120), 1090, 1110))
                 for i in range(-18, 0))


def _proof(bars):
    last = bars[-1]
    bars = tuple(replace(bar, order=last.order, published_ms=last.published_ms) for bar in bars)
    event = Watermark(order=last.order, seq=last.order, receipt_ms=last.published_ms,
                      until_ms=last.end_ms)
    step = Step(last.order, event, (), (("EURUSD", last.end_ms),), last.end_ms, "")
    return Publication(step, (), bars, ())


ORIGIN = _origin()
VISIT = Contact(10000, bid(99, T + 11000, 1080), False)


class ChildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel, _ = fixture()

    def _scenario(self, candles, origin=ORIGIN):
        # Exercise the actual monitoring and proposal path. Publish the entire
        # suffix together so later bars cannot rescue a failed first break.
        engine = Confirmed(self.panel, "base")
        engine._origins[origin.number] = origin
        engine._quarters.extend(_prefix())
        events = []
        engine._parents(origin.mark, (origin,), (), 0, events)
        engine._parents(VISIT.quote, (), (VISIT,), 0, events)
        proof = _proof(tuple(_quarter(i, row) for i, row in enumerate(candles)))
        signals, _ = engine._children(proof, None, events)
        return events, signals

    def test_b03_frozen_pair(self):
        for center in (-3, -2):
            # Last right neighbor is the previous bucket published inside t,
            # or t itself. Neither proof may change the pair frozen at t start.
            prefix = _prefix(center)
            t = _quarter(0, CARD[0])
            child = _contact(ORIGIN, VISIT, prefix)
            self.assertEqual(tuple(p.level for p in child.pivots), (1190, 1140))
            self.assertLess(child.k.published_ms, T)
            self.assertEqual(freeze(prefix + (t,), t.published_ms + 1, "buy")[-1].level, 1135)
            self.assertIs(_advance(ORIGIN, child, prefix + (t,)), child)

        prefix = _prefix(-3)
        tied = prefix[:-1] + (replace(prefix[-1], published_ms=T),)
        self.assertEqual(_contact(ORIGIN, VISIT, tied).k.level, 1140)
        uncertain = prefix[:-2] + (replace(prefix[-2], published_ms=T,
                                          published_from_ms=T - 1),)
        with self.assertRaisesRegex(InputError, "ambiguous-publication-cutoff"):
            _contact(ORIGIN, VISIT, uncertain)
        # The last unproven pre-t close must still invalidate an already broken k.
        for price in (1140, 1141):
            late = _quarter(-1, (1110, 1150, 1100, price))
            child = _contact(ORIGIN, VISIT, prefix[:-1])
            history = prefix[:-1] + (late, _quarter(0, CARD[0]))
            updated = _advance(ORIGIN, child, history)
            self.assertEqual(updated.reason, "broken-k" if price == 1141 else "")
        self.assertEqual(_contact(ORIGIN, VISIT, ()).reason, "no-pair")
        self.assertEqual(_contact(ORIGIN, replace(VISIT, through=True), ()).reason, "jump-through")
        tied = replace(VISIT, quote=bid(99, E + 1, 1080))
        self.assertEqual(_contact(ORIGIN, tied, ()).reason, "before-parent")

    def test_b04_first_break_clock(self):
        for i, reason in ((0, "contact-break"), (1, "early-break"), (9, "late-break")):
            candles = (CARD[0],) * i + CARD[2:] + CARD
            events, signals = self._scenario(candles)
            self.assertEqual((events[-1].stage, events[-1].reason), ("retire", reason))
            self.assertFalse(signals)
        for i in (2, 8):
            events, signals = self._scenario((CARD[0],) * (i - 2) + CARD)
            self.assertEqual([e.stage for e in events],
                             ["monitor", "contact", "break", "separation"])
            self.assertEqual(events[-1].breakout.start_ms, T + i * M15)
            self.assertEqual(events[-1].zone.end_ms, T + (i + 2) * M15)
            self.assertEqual(signals[0].expires_ms, T + (i + 6) * M15)
            self.assertEqual(signals[0].watch_ms, T + (i + 2) * M15)
            earlier = replace(ORIGIN, deadline_ms=T + (i + 3) * M15)
            self.assertEqual(_proposal(earlier, events[-1]).expires_ms, earlier.deadline_ms)
        # A wick or close at k does not start the break clock. A strict
        # adverse close beyond parent Y cancels even during separation.
        for price in (979, 980):
            t = (1090, 1150, 970, price)
            events, signals = self._scenario((t, (1060, 1150, 1040, 1140)) + CARD)
            self.assertEqual(events[-1].reason, "parent-close" if price == 979 else "")
            self.assertEqual(len(signals), int(price == 980))
        adverse = CARD[:-1] + ((1170, 1210, 970, 979),)
        self.assertEqual(self._scenario(adverse)[0][-1].reason, "parent-close")

    def test_b05_overlap_and_first_failure(self):
        for low in (1081, 1080, 1079):
            candles = (CARD[0], (1090, 1100, low, 1090), (1090, 1098, low + 1, 1090),
                       (1090, 1190, 1060, 1170), CARD[-1])
            events, signals = self._scenario(candles)
            self.assertEqual(events[-1].reason, "no-overlap" if low >= 1080 else "")
            self.assertEqual(len(signals), int(low == 1079))
        failures = (
            (CARD[:-1] + ((1170, 1210, 1100, 1190),), "formation"),
            (CARD[:2] + ((1100, 1190, 1060, 1150), CARD[-1]), "formation"),
            (((1090, 1140, 1030, 1050), CARD[1], (1080, 1210, 1060, 1200),
              (1200, 1220, 1150, 1190)), "base-at-k"),
        )
        for candles, reason in failures:
            events, signals = self._scenario(candles + CARD)
            self.assertEqual(events[-1].reason, reason)
            self.assertEqual(events[-1].breakout.start_ms, T + 2 * M15)
            self.assertFalse(signals)

    def test_unfilled_child_protections(self):
        _, (signal,) = self._scenario(CARD)
        ticket = Ticket(signal, T + 4 * M15 + 2100, self.panel.partition.liquidate_ms,
                        self.panel.partition.end_ms)
        for low in (980, 979):
            engine = Confirmed(self.panel, "base")
            engine._origins[ORIGIN.number] = ORIGIN
            # This unfilled slot remains subject to parent Y, not child Y.
            # One adverse close still counts even when the next close recovers.
            proof = _proof((_quarter(4, (1190, 1195, low, low)),
                            _quarter(5, (low, 1200, low, 1190))))
            self.assertEqual(engine._children(proof, ticket, []), ((), low < 980))
        events = []
        for i, price in enumerate((1100, 1099, 1091, 1100)):
            self.assertFalse(engine._bounce(bid(i + 1, T + 4 * M15 + 3000 + i, price),
                                            signal, events))
        self.assertEqual([e.stage for e in events], ["visit"])
        self.assertTrue(engine._bounce(bid(5, T + 4 * M15 + 3010, 1101), signal, events))
        self.assertEqual(events[-1].reason, "visit-ended")
        # A gap with a tradable ask belongs to S08 entry and protection.
        fresh = Confirmed(self.panel, "base")
        gap = bid(1, T + 4 * M15 + 3000, 1029)
        self.assertFalse(fresh._bounce(gap, signal, []))
        self.assertTrue(fresh._bounce(replace(gap, ask=1101), signal, events))
        self.assertEqual(events[-1].reason, "jump-through-child")

    def test_b06_supersession_preserves_descriptive_watches(self):
        engine = Confirmed(self.panel, "base")
        events = []
        engine._quarters.extend(_prefix())
        next_parent = _origin(10001, H4)
        self.assertNotEqual(ORIGIN.parent.zone.key, next_parent.parent.zone.key)
        for origin in (ORIGIN, next_parent):
            engine._origins[origin.number] = origin
            engine._watch.add(origin.number)
            engine._parents(origin.mark, (origin,), (), 0, events)
        self.assertEqual([(e.number, e.stage, e.reason) for e in events],
                         [(10000, "monitor", ""), (10000, "retire", "superseded"),
                          (10001, "monitor", "")])
        engine._quotes.append(VISIT.quote)
        visits = tuple(engine._contacts(VISIT.quote))
        self.assertEqual(visits, (VISIT, replace(VISIT, number=10001)))
        engine._parents(VISIT.quote, (), visits, 0, events)
        self.assertEqual((events[-1].stage, events[-1].number), ("contact", 10001))
        self.assertEqual(tuple(engine._contacts(VISIT.quote)), ())
        self.assertEqual(tuple(engine._monitoring), (10001,))
        self.assertEqual(tuple(engine._origins.values()), (ORIGIN, next_parent))
        # A later ineligible key cannot dislodge the active confirmation.
        bad = replace(_origin(10002, 4 * H4), target=None, vetoes=("no-target",))
        engine._parents(bad.mark, (bad,), (), 0, events)
        self.assertEqual(tuple(engine._monitoring), (10001,))
        engine._parents(bid(120, next_parent.deadline_ms, 1600), (), (), 0, events)
        self.assertEqual(events[-1].reason, "deadline")
        self.assertFalse(engine._monitoring)

    def test_b06_direction_loss_before_contact(self):
        engine = Confirmed(self.panel, "base")
        events = []
        engine._origins[ORIGIN.number] = ORIGIN
        engine._parents(ORIGIN.mark, (ORIGIN,), (), 0, events)
        # A delayed H4 close below original P is irreversible. A later close
        # in the same proof back above P must not revive this monitor.
        bars = example()
        shift = E - bars[-1].end_ms
        engine._hours.extend(replace(b, start_ms=b.start_ms + shift, end_ms=b.end_ms + shift,
                                     published_ms=b.published_ms + shift) for b in bars)
        for i, close in enumerate((929, 1280)):
            engine._hours.append(replace(engine._hours[17], slot=18 + i, start_ms=E + i * H4,
                                         end_ms=E + (i + 1) * H4, published_ms=E + 2 * H4,
                                         order=20, low=929, close=close))
        engine._parents(bid(21, E + 2 * H4, 1280), (), (), len(bars), events)
        self.assertEqual(events[-1].reason, "lost-direction")
        self.assertFalse(engine._monitoring)


class ChildExecutionTests(unittest.TestCase):
    end = T + 4 * M15

    @classmethod
    def setUpClass(cls):
        # Fork the same raw prefix just before e ends. Each suffix still
        # goes through both charts, the S08 simulator and final settlement.
        panel, tape = fixture()
        cls.prefix = tuple(e for e in tape if e.receipt_ms < cls.end)
        cls.runup = Confirmed(panel, "base")
        for event in cls.prefix:
            cls.runup.push(event)

    def suffix(self, *marks):
        panel, tape = fixture(overrides=marks)
        self.assertEqual((panel, tape[:len(self.prefix)]), (self.runup._panel, self.prefix))
        engine = deepcopy(self.runup)
        rows = tuple(engine.push(e) for e in tape[len(self.prefix):])
        self.assertFalse(engine.finish().occupied)
        return rows

    def test_pre_activation_misses(self):
        # The first touch can predate the e proof, tie readiness, or arrive
        # on the activation quote. A wide ask never restores the attempt.
        for offset, level, spread in ((0, 1100, 10), (2100, 1100, 10), (2101, 1029, 72)):
            rows = self.suffix((self.end + offset, level, spread))
            self.assertEqual([v for r in rows for v in r.execution.vetoes], ["missed-entry"])
            self.assertFalse(any(r.update.state.reserved or r.execution.fills for r in rows))

    def test_widened_spread_after_activation(self):
        for width in (72, 71):
            rows = self.suffix((self.end + 3000, 1029, width))
            fills = [f for r in rows for f in r.execution.fills]
            if width == 72:  # No executable ask on the first gap.
                self.assertFalse(fills)
                self.assertIn("jump-through-child", [e.reason for r in rows for e in r.events])
            else:
                self.assertEqual([f.kind for f in fills], ["entry", "stop"])
                self.assertEqual(fills[0].price, BASE + 1100)
                row, = (r for r in rows if r.update.entered)
                self.assertEqual(row.update.protected, BASE + 1029)
                self.assertEqual(tuple(fills), row.execution.fills)

    def test_fourth_following_end_exclusive(self):
        expiry = self.end + 4 * M15
        for delta in (-1, 0):
            rows = self.suffix((self.end + 60000, 1190, 10), (self.end + 300000, 1190, 10),
                               (expiry + delta, 1090, 10), (expiry + 3000, 1600, 10))
            fills = [f.kind for r in rows for f in r.execution.fills]
            self.assertEqual(fills, ["entry", "target"] if delta == -1 else [])
            if not delta:
                row, = (r for r in rows if "expire" in r.execution.actions)
                self.assertEqual(row.update.step.event.receipt_ms, expiry)
                self.assertEqual(row.execution.vetoes, ("deadline",))
