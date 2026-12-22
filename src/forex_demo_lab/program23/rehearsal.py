"""S29. Two closed artificial panels. No input paths or external observations."""

from dataclasses import dataclass, replace
from datetime import date, time

from . import panel
from .balances import DAY_MS
from .civil import sessions
from .cutoffs import Partition
from .events import InputError, Quote, Watermark
from .evidence import digest
from .hourly import HOUR
from .jea_a import Panel
from .raid_peer import Peer


PARTITIONS = ("development", "validation")
LEVEL, FIRST = 111000, 111068


def require(condition, reason="rehearsal-mismatch"):
    if not condition:
        raise InputError(reason)


def artificial(partition):
    require(type(partition) is str and partition in PARTITIONS, "unregistered-partition")
    development = partition == PARTITIONS[0]
    monday = date(2000, 1, 3) if development else date(2000, 2, 7)
    # A scheduled synthetic early close leaves 209 full pre-funding H1
    # bars in the 10-session window while preserving S05's delivery cap.
    early = () if development else ((date(2000, 2, 28), time(9)),)
    schedule = sessions(monday, weeks=5, early_closes=early)[-23:]
    end = schedule[-1].end_ms
    start = end - (2 if development else 23) * HOUR
    plan = Panel(schedule, schedule[0].start_ms - 1, start, Partition(end - 1000, end - 1000, end))
    events = []

    def tick(t, price):
        n = len(events) + 1
        events.append(Quote(seq=n, order=n, source_ms=t, receipt_ms=t, bid=price, ask=price + 10))

    def proof(t, lag=100):
        n = len(events) + 1
        events.append(Watermark(seq=n, order=n, receipt_ms=t + lag, until_ms=t))

    # Last 21 hourly closes of the S25 'all' drawing, with explicit extrema.
    dense = schedule[-9 if development else -10].day
    for day in schedule:
        step = HOUR // (12 if day.day >= dense else 4)
        for t in range(day.start_ms, day.end_ms, step):
            if t == start - HOUR:
                proof(t, 0)
            if t < start:
                left = (start - t + HOUR - 1) // HOUR
                if left <= 21 and t % HOUR == 0:
                    low = -1 if left > 14 else (-5 if left == 1 else -25)
                    tick(t, LEVEL + low)
                    tick(t + 1, LEVEL + low + (50 if left <= 14 else 0))
                else:
                    tick(t, LEVEL + (0 if left > 21 else 40 if left == 1 else -1))
            elif t == start:
                tick(t, FIRST)
                proof(t)
                tick(t + 2100, FIRST)
                tick(t + 2101, FIRST)
                tick(t + 3000, FIRST + 400 if development else FIRST)
            else:
                tick(t, FIRST + 400 if development else FIRST - 30 * int(t >= start + HOUR))
                if t % HOUR == 0:
                    proof(t)
    tick(end - 1000, FIRST + 400 if development else FIRST - 30)
    proof(end, 0)
    pound = tuple(replace(e, seq=i, order=i, symbol="GBPUSD")
                  for i, e in enumerate((q for q in events if q.receipt_ms >= schedule[-2].start_ms), 1))
    return panel.Path(plan, tuple(events), Peer(pound))


def lane(path, policy):
    local = panel.view(path, policy)
    if len(local.clock.sessions) != 9 or path.clock.funded_ms // DAY_MS == (
            path.clock.partition.end_ms - 1) // DAY_MS:
        return local
    # The second path has 23 funded hours. Nine sessions leave 193 warmup hours.
    # Extend this shared prefix for CL-C, JEA-C and the hourly references.
    schedule = path.clock.sessions[-10:]
    offset = next(i for i, q in enumerate(path.tape) if q.receipt_ms >= schedule[0].start_ms)
    tape = tuple(replace(e, seq=i, order=i) for i, e in enumerate(path.tape[offset:], 1))
    return panel.View(policy, replace(local.clock, sessions=schedule), tape, offset, local.peer)

VERSION = "P23-S29/invented/v1"
PRIOR = "4ec7fbfefdb64b660bd6056d1c2edf5ef4ee31caeef4993669ee9fd1a8633efc"
KEYS = tuple((policy, cost) for cost in panel.PROFILES for policy in panel.CORE)
LAYOUTS = ("serial", "even", "odd")


@dataclass(frozen=True, slots=True)
class Envelope:
    partition: str
    first_ms: int
    funded_ms: int
    end_ms: int
    master: str
    deliveries: int
    peer: int

    @property
    def days(self):
        return tuple(range(self.funded_ms // DAY_MS, (self.end_ms - 1) // DAY_MS + 1))


SCOPES = (
    Envelope("development", 947023200000, 949694400000, 949701600000,
             "c2ce995ef181e6f9c80c7dd922c73dd3e050b629ed386d756fb3abc4672de494", 3965, 605),
    Envelope("validation", 950047200000, 952642800000, 952725600000,
             "79fbb08829b4e5145621cf044795a7f3c39288d9e7f7dfd0ae318e67d0d0ecdb", 4082, 626),
)


@dataclass(frozen=True, slots=True)
class Mandate:
    version: str
    prior: str
    mode: str
    purpose: str
    scope: Envelope
    layout: str
    keys: tuple[tuple[str, str], ...]
    output: str


def permit(partition, layout):
    require(type(partition) is str and partition in PARTITIONS
            and type(layout) is str and layout in LAYOUTS, "unregistered-request")
    selected = KEYS
    if layout != "serial":
        # Reverse the order of the account slices and the two profiles. No
        # observation stream is split and no worker sees the other partition.
        selected = tuple(reversed(KEYS[int(layout == "odd")::2]))
    return Mandate(VERSION, PRIOR, "invented", "synthetic-rehearsal",
                   SCOPES[PARTITIONS.index(partition)], layout, selected, "account-receipts")


def admit(mandate):
    require(type(mandate) is Mandate and type(mandate.scope) is Envelope, "invalid-mandate")
    expected = permit(mandate.scope.partition, mandate.layout)
    # Tagged encoding distinguishes bool, integer and tuple despite Python equality.
    require(mandate == expected and digest(mandate) == digest(expected), "altered-mandate")
    return expected


def source(mandate):
    """Admit exact scopes before any observation is constructed."""
    scope = admit(mandate).scope
    path = artificial(scope.partition)
    c = path.clock
    require((c.sessions[0].start_ms, c.funded_ms, c.partition.end_ms, len(path.tape),
             len(path.peer.tape), digest(path)) == (scope.first_ms, scope.funded_ms, scope.end_ms,
             scope.deliveries, scope.peer, scope.master), "changed-synthetic-path")
    require(SCOPES[0].end_ms <= SCOPES[1].first_ms, "overlapping-schedules")
    for events in (path.tape, path.peer.tape):
        for e in events:
            require(scope.first_ms <= e.receipt_bounds[0] <= e.receipt_bounds[1] <= scope.end_ms
                    and (type(e) is not Quote or scope.first_ms <= e.source_bounds[0]
                         <= e.source_bounds[1] < scope.end_ms and e.receipt_bounds[1] < scope.end_ms),
                    "cross-boundary-event")
    return path
