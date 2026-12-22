"""S25. Frozen hourly decisions on completed EURUSD bid bars in integer points.

These are raw, uncensored readings. The account separately requires 201
observed hours and handles contiguity, executable prices, costs and capacity.
"""

from dataclasses import dataclass
from fractions import Fraction

from .bars import Bar
from .events import InputError
from .hourly import HISTORY, Reading, cross


MEMBERS = ("C00", "C05", "C06")
VOTES = ("UNANIMOUS", "AGREE2")
POLICIES = ("C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", *VOTES)


@dataclass(frozen=True, slots=True)
class Trace(Reading):
    """Feature prices and distances are in points. Members retain their own evidence."""

    policy: str
    features: tuple[tuple[str, int | str | Fraction], ...] = ()
    members: tuple["Trace", ...] = ()
    supporters: tuple[str, ...] = ()


def _trace(base, policy, side, reason, ranges=(), features=(), previous=None, current=None):
    return Trace(base.origin, base.end_ms, base.count, previous, current,
                 ranges, side, reason, policy, features)


def _means(history):
    return (Fraction(sum(b.close for b in history[-50:]), 50),
            Fraction(sum(b.close for b in history[-200:]), 200))


def _breakout(history):
    previous, current = history[-22:-2], history[-21:-1]
    old, new = history[-2].close, history[-1].close
    prior_high, prior_low = max(b.high for b in previous), min(b.low for b in previous)
    high, low = max(b.high for b in current), min(b.low for b in current)
    side = 1 if old <= prior_high and new > high else -1 if old >= prior_low and new < low else 0
    features = (("channel_high", high), ("channel_low", low),
                ("previous_channel_high", prior_high), ("previous_channel_low", prior_low))
    return side, "channel_breakout" if side else "no_breakout", features


def _signed_square(closes):
    """Preserve z ordering and sign exactly. A population threshold of ±2 maps to ±4."""
    total = sum(closes)
    scaled_variance = 20 * sum(x * x for x in closes) - total * total
    if not scaled_variance:
        return None
    delta = 20 * closes[-1] - total
    return Fraction(delta * abs(delta), scaled_variance)


def _reentry(history):
    closes = tuple(b.close for b in history[-21:])
    old, new = _signed_square(closes[:-1]), _signed_square(closes[1:])
    if old is None or new is None:
        return 0, "zero_price_deviation", ()
    side = 1 if old < -4 <= new else -1 if old > 4 >= new else 0
    features = (("previous_z_signed_square", old), ("current_z_signed_square", new))
    return side, "range_reentry" if side else "no_reentry", features


def _selector(history):
    closes = tuple(b.close for b in history[-21:])
    path = sum(abs(a - b) for a, b in zip(closes, closes[1:]))
    if not path:
        return 0, "zero_price_path", ()
    ratio = Fraction(abs(closes[-1] - closes[0]), path)
    mode = "trend" if ratio >= Fraction(7, 20) else "range" if ratio <= Fraction(1, 5) else "neutral"
    features = (("efficiency_ratio", ratio), ("selected_mode", mode))
    if mode == "neutral":
        return 0, "selector_neutral", features
    side, reason, detail = _breakout(history) if mode == "trend" else _reentry(history)
    return side, f"selector_{mode}:{reason}", features + detail


def _single(history, policy, base):
    # 030 changes only the simulated exit rule. Keep 028's raw reasons.
    rule = {"C07": "C05", "C08": "C06"}.get(policy, policy)
    minimum = {"C00": 51, "C02": 22, "C03": 21, "C04": 22}.get(rule, HISTORY)
    if base.count < minimum:
        return _trace(base, policy, 0, "warmup")
    ranges = base.ranges or tuple(max(b.high, a.close) - min(b.low, a.close)
                                  for a, b in zip(history[-15:-1], history[-14:], strict=True))
    if rule == "C00":
        return _trace(base, policy, base.side, base.reason, ranges,
                      (("fast", 20), ("slow", 50)), base.previous, base.current)
    if rule == "C01":
        old_fast, old_slow = _means(history[:-1])
        fast, slow = _means(history)
        previous, current = old_fast - old_slow, fast - slow
        side = 1 if previous <= 0 < current else -1 if previous >= 0 > current else 0
        return _trace(base, policy, side, "sma_cross" if side else "no_cross",
                      ranges, (("fast", 50), ("slow", 200)), previous, current)

    if not sum(ranges):
        side, reason, features = 0, "zero_or_invalid_atr", ()
    elif rule in ("C02", "C06"):
        side, reason, features = _breakout(history)
    elif rule == "C03":
        side, reason, features = _reentry(history)
    else:
        side, reason, features = _selector(history)

    if rule == "C05":
        if dict(features).get("selected_mode") == "trend":
            reason = "trend_only:" + reason
        else:
            side, reason = 0, "trend_only_abstain:" + reason
    elif rule == "C06":
        fast, slow = _means(history)
        direction = (fast > slow) - (fast < slow)
        features += (("sma50", fast), ("sma200", slow), ("slow_direction", direction))
        if side and side == direction:
            reason = "confirmed_breakout"
        else:
            reason = "slow_direction_disagreement" if side else "no_breakout"
            side = 0
    return _trace(base, policy, side, reason, ranges, features)


def arbitrate(rule: str, members: tuple[Trace, ...]) -> Trace:
    """Frozen 115 rule on C00/C05/C06 in that order. No pooled capital."""
    if (type(rule) is not str or rule not in VOTES or type(members) is not tuple
            or any(type(m) is not Trace for m in members)
            or tuple(m.policy for m in members) != MEMBERS):
        raise InputError("invalid-hourly-votes")
    first = members[0]
    key = first.origin, first.end_ms, first.count
    for m in members:
        if ((m.origin, m.end_ms, m.count) != key
                or any(type(k) is not int for k in (m.origin, m.end_ms, m.count)) or m.count < HISTORY
                or type(m.reason) is not str or type(m.features) is not tuple
                or any(type(f) is not tuple or len(f) != 2 or type(f[0]) is not str
                       or type(f[1]) not in (int, str, Fraction) for f in m.features)
                or type(m.side) is not int or m.side not in (-1, 0, 1)
                or type(m.ranges) is not tuple or len(m.ranges) != 14
                or any(type(x) is not int or x < 0 for x in m.ranges)
                or m.side and m.distance <= 0):
            raise InputError("invalid-hourly-member")
    active = tuple(m for m in members if m.side)
    side, ranges, supporters = 0, (), ()
    if len({m.side for m in active}) > 1:
        reason = "conflicting_votes"
    elif len(active) < (3 if rule == "UNANIMOUS" else 2):
        reason = "insufficient_agreement"
    else:
        reason = "unanimous_agreement" if rule == "UNANIMOUS" else "two_or_more_agree"
        side = active[0].side
        supporters = tuple(m.policy for m in active)
        ranges = max(active, key=lambda m: m.distance).ranges
    return Trace(*key, None, None, ranges, side, reason, rule, (), members, supporters)


def read(history: tuple[Bar, ...], policy: str) -> Trace:
    """Evaluate one policy without consulting future quotes or an account."""
    if type(policy) is not str or policy not in ("C00", *POLICIES):
        raise InputError("invalid-hourly-policy")
    base = cross(history)  # S10 validates the entire series and supplies C00.
    if policy not in VOTES:
        return _single(history, policy, base)
    if base.count < HISTORY:
        return _trace(base, policy, 0, "warmup")
    return arbitrate(policy, tuple(_single(history, name, base) for name in MEMBERS))
