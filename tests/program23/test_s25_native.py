"""Differential S25 tests against the hash-bound 008/019B/028/030 and 113–115 rules."""

from dataclasses import asdict, replace
from datetime import datetime
from fractions import Fraction as F
from itertools import product
import unittest

from forex_demo_lab.program23.challenger_native import Reference
from forex_demo_lab.program23.challenger_review import compare
from forex_demo_lab.program23.challengers import MEMBERS, POLICIES, VOTES, arbitrate, read
from forex_demo_lab.program23.events import Quote
from forex_demo_lab.program23.hourly import HOUR

from . import challenger_reference as frozen
from . import challenger_tapes as tapes
from .test_s25_signals import REENTRY, TREND, bars


def projection(number, expected):
    # All discrete decisions below are exact. Only tolerate conversion residue
    # from archived floating prices (points), feature values, USD and ratios.
    if abs(F(number) - expected) > F(1, 10**9):
        raise AssertionError(f"unexpected frozen numeric residual {number} vs {expected}")


def check_signal(old, trace):
    if (old["side"], old["reason"]) != (trace.side, trace.reason):
        raise AssertionError(f"unexpected {trace.policy} frozen decision {old} vs {trace}")
    projection(old["stop_distance"] * 100000, trace.distance)
    features = old["features"]
    if trace.policy in VOTES:
        if (features["rule"] != trace.policy or tuple(features["supporters"]) != trace.supporters
                or tuple(m.policy for m in trace.members) != MEMBERS):
            raise AssertionError("inconsistent arbitration")
        for member in trace.members:
            check_signal(features["votes"][member.policy], member)
        return
    evidence = dict(trace.features)
    for key, value in features.items():
        if key in ("sma50", "sma200", "channel_low", "channel_high"):
            projection(value * 100000, evidence.pop(key))
        elif key in ("previous_z", "current_z"):
            projection(value * abs(value), evidence.pop(key + "_signed_square"))
        elif key == "efficiency_ratio":
            projection(value, evidence.pop(key))
        elif evidence.pop(key) != value:
            raise AssertionError(f"unexpected {trace.policy} feature {key}")
    # 008 returns only the current channel. S25 independently exposes both.
    if set(evidence) != ({"previous_channel_low", "previous_channel_high"}
                         if "channel_low" in features else set()):
        raise AssertionError(f"unexpected remaining {trace.policy} features {evidence}")


class FrozenSignalTests(unittest.TestCase):
    def test_raw_signals_and_abstentions_before_and_after_warmup(self):
        samples = (
            [0] * 201, [0] * 200 + [40], [0] * 199 + [-20, 0],
            [0] * 199 + [40, 90], [0] * 199 + [-20, 17], [0] * 199 + [-20, 10],
            [0] * 180 + [2] * 20 + [55], [0] + [1] * 150 + [0] * 49 + [49],
            [0] + [1] * 150 + [0] * 49 + [50], [0] * 151 + [103] * 28 + [116] + [100] * 20 + [135],
        )
        for side in (-1, 1):
            histories = [bars(sample, side, width=25) for sample in samples]
            histories.append(bars(samples[0], side))
            histories.extend(histories[1][-n:] if n else () for n in (0, 14, 20, 21, 22, 50, 51, 200))
            for i, h in enumerate(histories):
                for policy in ("C00", *POLICIES):
                    if len(h) < 201 and policy in VOTES:
                        continue  # 115 suppresses arbitration before all three members are ready.
                    with self.subTest(side=side, path=i, policy=policy):
                        check_signal(asdict(frozen.decide(h, policy)), read(h, policy))

    def test_all_54_frozen_arbitrations_with_unequal_distances(self):
        base = read(bars([0] * 200 + [20]), "AGREE2").members
        for policy, sides in product(VOTES, product((-1, 0, 1), repeat=3)):
            members = tuple(replace(m, side=s, ranges=(n,) * 14)
                            for m, s, n in zip(base, sides, (4, 13, 9), strict=True))
            old = frozen.arbitrate(policy, tuple((m.side, int(m.distance)) for m in members))
            result = arbitrate(policy, members)
            self.assertEqual((result.side, result.reason, result.supporters),
                             (old.side, old.reason, tuple(old.features["supporters"])))
            projection(old.stop_distance * 100000, result.distance)

    def test_binary_thresholds_are_classified_before_account_filters(self):
        # CPython 3.12 on 1.11000 ± point offsets. No epsilon in S25 decisions.
        for closes, name, expected in ((REENTRY, "current", 1), ((*REENTRY[1:], 1), "previous", 0)):
            h = bars(closes)
            old, exact = frozen.decide(h, "C03"), read(h, "C03")
            self.assertLess(old.features[name + "_z"], -2)
            self.assertEqual(dict(exact.features)[name + "_z_signed_square"], -4)
            self.assertEqual((old.side, exact.side), (1 - expected, expected))

        h = bars([0] * 20 + [8, -4])
        old, exact = frozen.decide(h, "C04"), read(h, "C04")
        self.assertGreater(old.features["efficiency_ratio"], .20)
        self.assertEqual(dict(exact.features)["efficiency_ratio"], F(1, 5))
        self.assertEqual((old.features["selected_mode"], dict(exact.features)["selected_mode"]),
                         ("neutral", "range"))

        h = bars([0] * 179 + list(TREND))
        self.assertLess(frozen.decide(h, "C04").features["efficiency_ratio"], .35)
        self.assertEqual(dict(read(h, "C04").features)["efficiency_ratio"], F(7, 20))
        for policy in ("C04", "C05", "C07", "UNANIMOUS"):
            self.assertEqual((frozen.decide(h, policy).side, read(h, policy).side), (0, 1))

        h = bars([0] + [4] * 150 + [0] * 49 + [200])
        old = frozen.decide(h, "C06").features
        self.assertGreater(old["sma50"], old["sma200"])
        self.assertEqual(read(h, "C01").current, 0)
        for policy in ("C01", "C06", "C08", "UNANIMOUS"):
            self.assertEqual((frozen.decide(h, policy).side, read(h, policy).side), (1, 0))
        self.assertEqual((frozen.decide(h, "AGREE2").side, read(h, "AGREE2").side), (1, 1))
        self.assertEqual(read(h, "AGREE2").supporters, ("C00", "C05"))


def check_state(sim, state):
    for observed, expected in (
        (sim.balance, state.cash), (sim.last_equity, state.equity),
        (sim.day_start_equity, state.reference),
        (sim.peak_tick_equity, state.peak), (sim.max_tick_drawdown, state.max_drawdown),
        (sum(t["gross_pnl"] for t in sim.trades), state.gross),
    ):
        projection(observed, expected)
    p, q = sim.position, state.position
    if (sim.paused, p is None, sim.finished) != (state.paused, q is None, state.finished):
        raise AssertionError("unexpected frozen account state")
    projection(sum(t["commission"] for t in sim.trades) + (p.entry_commission if p else 0), state.fees)
    projection(sum(t["swap"] for t in sim.trades) + (p.swap if p else 0), -state.carry)
    if p:
        if ((p.side, F(str(p.lots)) * 100, round(datetime.fromisoformat(p.opened).timestamp() * 1000))
                != (q.side, q.steps, q.opened_ms)):
            raise AssertionError("unexpected frozen position")
        projection(p.entry * 100000, q.entry)
        projection(p.stop * 100000, q.stop)
        projection(p.target * 100000, q.target)
        projection(p.entry * p.lots * sim.config.contract_size / sim.config.leverage, q.margin)


def check_frozen(report, *, restart=False):
    """Compare all ticks, including abstentions. Archived classes build their own H1 bars."""
    plan = report.plan
    sim = frozen.engine(plan.policy, plan.profile, plan.funded_ms)
    voting = plan.policy in VOTES
    attempts = rejections = 0
    previous = None
    fills, exits, moves = [], [], []
    for row in report.rows:
        if row is None:
            continue
        event = row.publication.step.event
        if not isinstance(event, Quote) or not event.tradeable:
            continue
        decisions = sim.decisions if voting else sim.decision_log
        count = len(decisions)
        if not frozen.step(sim, event, plan.profile, previous=previous):
            raise AssertionError("unexpected repeated reference tick")
        previous = event
        step = row.native
        if step is None:
            continue
        tick = sim.last_tick
        if tick["time_msc"] != step.quote.source_ms:
            raise AssertionError("unexpected native observation time")
        projection(tick["bid"] * 100000, step.quote.bid)
        projection(tick["ask"] * 100000, step.quote.ask)
        offered = step.opening and step.reason not in ("warmup", "busy", "gap")
        if len(decisions) - count != int(offered):
            raise AssertionError("unexpected native dispatch")
        if offered:
            old = decisions[-1]
            if old["hour_msc" if voting else "hour_start_ms"] != row.opening.end_ms:
                raise AssertionError("unexpected decision time")
            check_signal(old, row.opening)
        elif step.reason == "busy":
            check_signal(asdict(frozen.uncensored(sim, plan.profile)), row.opening)
        attempts += int(step.attempt)
        rejections += int(step.reason == "spread")
        if (attempts, rejections) != (sim.signals_observed, sim.spread_rejections):
            raise AssertionError("unexpected attempt or spread rejection")
        if step.entered:
            fills.append(tick["sequence"])
            if voting:
                check = sim.entry_checks[-1]
                if not check["opened"] or check["sequence"] != tick["sequence"]:
                    raise AssertionError("unexpected combination entry")
                projection(check["risk_budget"], step.budget)
        if step.exited:
            exits.append((tick["sequence"], step))
        if row.native_move:
            moves.append((tick["sequence"], row.native_move))
        check_state(sim, step.state)
        if restart and (step.entered or row.native_move):
            restored = frozen.restore(sim)
            if restored.checkpoint() != sim.checkpoint():
                raise AssertionError("native checkpoint changed on restart")
            sim = restored

    sim.finish()
    if report.final.exited:
        exits.append((sim.last_tick["sequence"], report.final))
    check_state(sim, report.final.state)
    trades = zip(sim.trades, fills, exits, strict=True)
    for index, (trade, entry, (exit_sequence, step)) in enumerate(trades):
        if hasattr(sim, "fill_lineage") and sim.fill_lineage[index] != dict(
                trade_index=index, entry_sequence=entry, exit_sequence=exit_sequence):
            raise AssertionError("unexpected frozen fill sequences")
        if trade["reason"] != {"target": "target_tick", "stop": "stop_tick",
                                "end_of_sample": "end_of_sample"}[step.exit_kind]:
            raise AssertionError("unexpected frozen exit")
        if round(datetime.fromisoformat(trade["closed"]).timestamp() * 1000) != step.quote.source_ms:
            raise AssertionError("unexpected frozen close time")
        projection(trade["exit"] * 100000, step.exit_price)
        projection(trade["gross_pnl"], step.gross)
    arms = [p["arm"] for p in getattr(sim, "protection_lineage", ()) if p["arm"]]
    for arm, (sequence, move) in zip(arms, moves, strict=True):
        if (arm["sequence"], arm["time_msc"]) != (sequence, move.quote.source_ms):
            raise AssertionError("unexpected frozen amendment time")
        projection(arm["old_stop"] * 100000, move.old_stop)
        projection(arm["new_stop"] * 100000, move.new_stop)
        projection(arm["initial_risk"], move.risk)
        projection(arm["trigger_net"], move.net)
        projection(arm["accrued_swap"], -move.carry)
    return sim


def open_pair(policy, profile, *, side=1, pattern="all", spread=10, count=201):
    """Focused dispatch witness on one invented opening, before any suffix."""
    plan, tape = tapes.fixture(policy, profile, side=side, pattern=pattern, spread=spread, count=count)
    sim = frozen.engine(policy, profile, plan.funded_ms)
    previous = None
    for q in tape:
        frozen.step(sim, q, profile, previous=previous)
        previous = q
        if q.source_ms == plan.funded_ms:
            break
    exact = Reference(plan)
    history = tapes.bars(pattern, side=side, count=count)
    return sim, exact, exact.push(q, read(history, policy))


def after(first, offset, bid):
    return replace(first, seq=first.seq + offset, order=first.order + offset,
                   source_ms=first.source_ms + offset, receipt_ms=first.receipt_ms + offset,
                   bid=bid, ask=bid + 10)


class FrozenAccountTests(unittest.TestCase):
    def test_short_fills_at_both_costs_across_all_ten_policies(self):
        for policy, profile in product(POLICIES, ("base", "adverse")):
            with self.subTest(policy=policy, profile=profile):
                report = compare(*tapes.fixture(policy, profile, side=-1))
                sim = check_frozen(report, restart=True)
                trade, = sim.trades
                self.assertEqual((trade["side"], trade["reason"]), (-1, "target_tick"))
                self.assertEqual(report.counts("native", -1).fills, 1)
                self.assertEqual(report.counts("common", -1).fills, 1)
                self.assertFalse(any(row.native_move for row in report.rows))

    def test_common_dispatch_warmup_abstentions_and_no_spread_retries(self):
        for policy in POLICIES:
            with self.subTest(policy=policy):
                for count in (200, 201):
                    sim, _, row = open_pair(policy, "base", pattern="flat", count=count)
                    log = sim.decisions if policy in VOTES else sim.decision_log
                    self.assertEqual(len(log), int(count == 201))
                    self.assertFalse(row.attempt or sim.signals_observed)
                    if log:
                        self.assertEqual((log[0]["side"], log[0]["reason"]), (0, row.reason))
                    else:
                        self.assertEqual(row.reason, "warmup")
                    check_state(sim, row.state)
                pattern = "reversion" if policy == "C03" else "all"
                sim, exact, row = open_pair(policy, "adverse", pattern=pattern, spread=16)
                self.assertEqual((sim.spread_rejections, row.reason), (1, "spread"))
                q = after(row.quote, 1, tapes.FIRST)
                frozen.step(sim, q, "adverse")
                hold = exact.push(q)
                self.assertEqual((sim.signals_observed, hold.reason, hold.entered), (1, "hold", 0))
                check_state(sim, hold.state)

    def test_030_exact_half_r_binary_residue_restart_and_gap(self):
        for policy, side, profile in product(("C07", "C08"), (-1, 1), ("base", "adverse")):
            with self.subTest(policy=policy, side=side, profile=profile):
                sim, exact, row = open_pair(policy, profile, side=side)
                check_state(sim, row.state)
                pos = row.state.position
                friction = 9 if profile == "base" else 15
                threshold = pos.entry + side * (50 + friction) - (10 if side < 0 else 0)
                for i, delta in enumerate((-1, 0, 1, 2), 1):
                    q = after(row.quote, i, threshold + side * delta)
                    frozen.step(sim, q, profile)
                    step = exact.push(q)
                    arm, move = sim.pending_protection["arm"], exact.last_move
                    self.assertEqual(move is not None, delta == 0)
                    if move:
                        self.assertEqual((2 * move.net, move.new_stop, move.target),
                                         (move.risk, pos.entry + side * friction, pos.target))
                    if profile == "adverse" and delta == 0:
                        # The 030 binary entry and risk fall on opposite sides
                        # of the exact tie. The next point restores agreement.
                        self.assertIsNone(arm)
                        p = sim.position
                        price = (q.bid if side == 1 else q.ask) / 100000
                        net = side * (price - side * .00005 - p.entry) * p.lots * 100000 - 10 * p.lots
                        self.assertLess(net, sim.pending_protection["initial_risk"] / 2)
                        projection(net, move.net)
                        continue
                    self.assertEqual(arm is not None, delta >= 0)
                    if arm:
                        self.assertEqual(arm["time_msc"], tapes.OPEN + (2 if profile == "base" else 3))
                    check_state(sim, step.state)
                    if delta == 1:
                        sim = frozen.restore(sim)
                q = after(row.quote, HOUR, pos.entry - side * 500)
                frozen.step(sim, q, profile)
                closed = exact.push(q)
                self.assertEqual((closed.reason, closed.exit_kind, closed.state.paused),
                                 ("busy", "stop", True))
                self.assertLess(sim.trades[0]["net_pnl"], -100)
                self.assertEqual(len(sim.protection_lineage), 1)
                check_state(sim, closed.state)

    def test_030_after_wednesday_carry_then_gap_through_amendment(self):
        for policy, profile, side in product(("C07", "C08"), ("base", "adverse"), (-1, 1)):
            with self.subTest(policy=policy, profile=profile, side=side):
                # Cross clearly beyond half risk only after the financing debit.
                # Keep a fractional short offset in the native base case.
                start = tapes.FIRST
                plan, tape = tapes.fixture(policy, profile, side=side, total=701, tail=(
                    (2101, start, 10), (HOUR, start + side * 119, 10),
                    (HOUR + 1000, start - side * 45, 10)))
                report = compare(plan, tape)
                sim = check_frozen(report, restart=True)
                arm = sim.protection_lineage[0]["arm"]
                self.assertEqual(arm["time_msc"], tapes.OPEN + HOUR)
                self.assertLess(arm["accrued_swap"], 0)
                self.assertLess(sim.trades[0]["net_pnl"], 0)
                self.assertEqual(sim.trades[0]["reason"], "stop_tick")
