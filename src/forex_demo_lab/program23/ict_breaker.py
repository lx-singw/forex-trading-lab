"""S21. ICT-F takes the actual intervening pivot edge at the first shift."""

from dataclasses import dataclass, fields, replace

from .bars import Bar, Publication
from .cutoffs import bar_deadline
from .intents import Signal
from .raid_shift import Path as Raid, Register as Raids


@dataclass(frozen=True, slots=True)
class Path(Raid):
    """Share the S20 chart origin. F has no gap or N requirement."""

    @property
    def block(self) -> Bar | None:
        if self.morning and self.morning.cross:
            return self.morning.cross.center
        return None

    @property
    def level(self):
        return self.morning.k if self.block else None

    def proposal(self) -> Signal | None:
        if self.stage != "signal":
            return None
        return Signal(self.number, self.plan.side, self.y, self.plan.target, self.deadline_ms,
                      limit=self.level, parent_ms=self.plan.published_ms,
                      watch_ms=self.m.end_ms, frame="M5")


def _block_reason(raid):
    # The shared morning map has already proved the strict J then K pivot
    # order, pre-open integrity and K's position strictly between J and T.
    bar = raid.morning.cross.center
    if bar.high == bar.low:
        return "flat-block"
    if bar.close == bar.open:
        return "doji-block"
    if (bar.close - bar.open) * raid.sign < 0:
        return "wrong-body"
    far = bar.low if raid.sign == 1 else bar.high
    if (far - raid.morning.j) * raid.sign <= 0:
        return "overlap-j"
    return ""


class Register(Raids):
    """Stop at M even when the same proof also releases its successor."""

    __slots__ = ()

    def _bar(self, b, events):
        first = len(events)
        super()._bar(b, events)
        # Specialize only the map and the first closing break. The shared
        # path checks S, Y, T, M's open and the four-bar window. Its strength
        # measurement remains descriptive for F, regardless of its result.
        for i in range(first, len(events)):
            item = events[i]
            if item.terminal:
                continue
            if item.stage == "map":
                reason = _block_reason(item)
                if not reason:
                    continue
                events[i] = item.retire(reason)
            elif item.stage == "shift":
                deadline = min(item.deadline_ms, bar_deadline("ICT-F", item.m))
                decision = replace(item, stage="signal", deadline_ms=deadline)
                if not item.m.known_before(deadline):
                    decision = decision.retire("late-publication")
                events[i] = decision
            else:
                continue
            del self.active[item.plan.day]

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        return tuple(Path(**{f.name: getattr(item, f.name) for f in fields(Raid)})
                     for item in super().observe(pub))
