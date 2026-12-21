"""P23 synthetic execution deadlines. All intervals exclude the right endpoint."""

from dataclasses import dataclass
from datetime import time
from types import MappingProxyType

from .bars import Bar
from .civil import LONDON, NY, ict_windows, local_at, london_windows
from .events import Clock, Event, InputError, Quote, Watermark, integer
from .grids import WIDTHS


@dataclass(frozen=True, slots=True)
class Partition:
    """Last new commitment, start of liquidation and exclusive final cutoff."""

    last_entry_ms: int
    liquidate_ms: int
    end_ms: int

    def __post_init__(self):
        for value in (self.last_entry_ms, self.liquidate_ms, self.end_ms):
            integer(value)
        if not self.last_entry_ms <= self.liquidate_ms < self.end_ms:
            raise InputError("invalid-partition")

    def window(self, policy: str, at_ms: int) -> tuple[int, int]:
        """Freeze the earlier applicable start and cutoff for an admitted policy."""
        integer(at_ms)
        if type(policy) is not str or not policy:
            raise InputError("invalid-policy")
        if policy.startswith("ICT-"):
            local = ict_windows(local_at(at_ms, NY).date())["exit"]
        elif policy in ("TM-E", "TM-E0"):
            local = london_windows(local_at(at_ms, LONDON).date())["exit"]
        else:
            return self.liquidate_ms, self.end_ms
        return min(local.start_ms, self.liquidate_ms), min(local.end_ms, self.end_ms)


def due(event: Event, boundary_ms: int) -> bool:
    """A deadline tied with receipt takes effect before processing that delivery."""
    integer(boundary_ms)
    if type(event) not in (Quote, Watermark, Clock):
        raise InputError("invalid-delivery")
    lo, hi = event.receipt_bounds
    if lo < boundary_ms <= hi:
        raise InputError("ambiguous-deadline")
    return lo >= boundary_ms


def eligible_close(quote: Quote, start_ms: int, end_ms: int) -> bool:
    """Require both clocks inside the window, including an exact start."""
    integer(start_ms)
    integer(end_ms)
    if type(quote) is not Quote or quote.symbol != "EURUSD" or start_ms >= end_ms:
        raise InputError("invalid-close-window")
    if not quote.tradeable:
        return False
    # S05 proves source <= receipt. Only the two outer bounds can cross
    # the permitted interval when eligibility remains possible.
    source_lo, source_hi = quote.source_bounds
    receipt_lo, receipt_hi = quote.receipt_bounds
    if source_hi < start_ms or receipt_lo >= end_ms:
        return False
    if source_lo < start_ms or receipt_hi >= end_ms:
        raise InputError("ambiguous-liquidation")
    return True


def ie_deadline(policy: str, origin_end_ms: int, u_ms: int, *, w_ms: int | None = None) -> int:
    """IE elapsed clocks use proven source instants of U and (for C) W."""
    integer(origin_end_ms)
    integer(u_ms)
    if type(policy) is not str or policy not in ("IE-S", "IE-A", "IE-B", "IE-C"):
        raise InputError("invalid-ie-policy")
    end = origin_end_ms + 6 * WIDTHS["H1"]
    trigger = u_ms
    if policy == "IE-C":
        integer(w_ms)
        end = min(end, u_ms + WIDTHS["H1"])
        trigger = w_ms
    elif w_ms is not None:
        raise InputError("unexpected-trigger")
    if not origin_end_ms <= u_ms <= trigger < end:
        raise InputError("invalid-ie-trigger")
    result = min(end, trigger + WIDTHS["M15"])
    integer(result)
    return result


def raid_deadline(source_ms: int) -> int:
    """ICT-G and G-return must act in the raid's M5 bucket while S is forming."""
    integer(source_ms)
    raids = ict_windows(local_at(source_ms, NY).date())["raids"]
    if not raids.start_ms <= source_ms < raids.end_ms:
        raise InputError("outside-raid-window")
    width = WIDTHS["M5"]
    return min(source_ms - source_ms % width + width, raids.end_ms)


# The count is how many complete scheduled buckets FOLLOW the confirmation.
_FOLLOWING = MappingProxyType({
    "CL-A": ("M15", 4), "CL-B": ("M15", 4), "CL-C": ("M5", 4),
    "JEA-A": ("H4", 8), "JEA-B": ("M15", 4), "JEA-C": ("M10", 1), "JEA-D": ("H1", 1),
    "TM-B": ("M15", 4), "TM-B50": ("M15", 4), "TM-C": ("H4", 6), "TM-D": ("M5", 6),
    "TM-E": ("M15", 1), "TM-E0": ("M15", 1),
    **{name: ("M5", 4) for name in ("ICT-A", "ICT-A0", "ICT-B", "ICT-B50-ICT", "ICT-F", "ICT-H")},
    "ICT-D": ("M15", 1), "ICT-E": ("M15", 1),
    **{f"C0{i}": ("H1", 1) for i in range(9)},
    "UNANIMOUS": ("H1", 1), "AGREE2": ("H1", 1),
})
_PARENT = MappingProxyType({
    "CL-A": "H4", "CL-B": "H4", "CL-C": "H1", "JEA-B": "H4", "JEA-C": "H1",
})


def bar_deadline(policy: str, confirmation: Bar, *, parent_end_ms: int | None = None,
                 opening_ms: int | None = None, weekly_close_ms: int | None = None) -> int:
    """Exclusive scheduled end, independent of late publication and processing.

    For CL and JEA-B/C supply the original parent anchor's scheduled end.
    For JEA-D and TM-A supply the declared weekly cutoff or next regular open.
    The caller separately enforces earlier breaks and partition restrictions.
    """
    if (type(policy) is not str or type(confirmation) is not Bar
            or confirmation.symbol != "EURUSD"):
        raise InputError("invalid-confirmation")
    start, end = confirmation.start_ms, confirmation.end_ms
    if ((policy in _PARENT) != (parent_end_ms is not None)
            or (policy == "TM-A") != (opening_ms is not None)
            or (policy == "JEA-D") != (weekly_close_ms is not None)):
        raise InputError("invalid-schedule-fields")
    if policy == "TM-A":
        integer(opening_ms)
        first = local_at(start, NY)
        last = local_at(end, NY)
        reopen = local_at(opening_ms, NY)
        if (confirmation.frame != "TM_W1" or last.weekday() != 4
                or not first.time() == last.time() == reopen.time() == time(17)
                or (last.date() - first.date()).days != 5
                or (reopen.date() - last.date()).days != 2):
            raise InputError("invalid-weekly-open")
        result = opening_ms + WIDTHS["H1"]
        integer(result)
        return result

    if policy in ("ICT-C", "ICT-C+1h"):
        frame, count = "M5", 0
    elif policy in _FOLLOWING:
        frame, count = _FOLLOWING[policy]
    else:
        raise InputError("unsupported-bar-deadline")
    width = WIDTHS[frame]
    if confirmation.frame != frame or start % width or end - start != width:
        raise InputError("invalid-confirmation-grid")
    result = end + count * width
    if parent_end_ms is not None:
        integer(parent_end_ms)
        parent_width = WIDTHS[_PARENT[policy]]
        if parent_end_ms % parent_width or parent_end_ms > start:
            raise InputError("invalid-parent-anchor")
        result = min(result, parent_end_ms + 8 * parent_width)
    elif weekly_close_ms is not None:
        integer(weekly_close_ms)
        result = min(result, weekly_close_ms)
    elif policy in ("TM-E", "TM-E0"):
        result = min(result, london_windows(local_at(start, LONDON).date())["attempt"].end_ms)
    elif policy.startswith("ICT-"):
        windows = ict_windows(local_at(start, NY).date())
        if policy in ("ICT-C", "ICT-C+1h"):
            prefix = policy.removeprefix("ICT-") + "-"
            for key, span in windows.items():
                if key.startswith(prefix) and span.start_ms <= start < span.end_ms:
                    return span.end_ms
            raise InputError("outside-hour-window")
        cap = windows["judas" if policy == "ICT-D" else "morning"]
        result = min(result, cap.end_ms)
    integer(result)
    return result
