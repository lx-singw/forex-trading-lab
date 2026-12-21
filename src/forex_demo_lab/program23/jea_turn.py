"""Shared opposing correction pivots for the JeaFx B and D confirmations."""

from .bars import Bar
from .events import InputError
from .pivots import PivotCheck, pivot_checks


def freeze(bars: tuple[Bar, ...], t_start_ms: int, side: str) -> tuple[PivotCheck, ...]:
    """The two latest confirmed like extrema, never a better older pair."""
    if side not in ("buy", "sell"):
        raise InputError("invalid-side")
    kind = "high" if side == "buy" else "low"
    points = tuple(p for p in pivot_checks(bars, "JEA", before_ms=t_start_ms)
                   if p.kind == kind)[-2:]
    sign = 1 if side == "buy" else -1
    if len(points) != 2 or (points[0].level - points[1].level) * sign <= 0:
        return ()
    return points


def broken(bars: tuple[Bar, ...], pivot: PivotCheck, side: str) -> bool:
    """Inspect every published intervening close, including any late proof."""
    if side not in ("buy", "sell") or pivot.kind != ("high" if side == "buy" else "low"):
        raise InputError("invalid-turn")
    sign = 1 if side == "buy" else -1
    return any(b.slot > pivot.center.slot and (b.close - pivot.level) * sign > 0 for b in bars)
