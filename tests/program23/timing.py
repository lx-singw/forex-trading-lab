"""Hand-authored timing witnesses for P23-G0.1. No engine or financial logic.

Each fixture starts independently. All times are integer milliseconds relative
to the origin in initial. Sequence is local to one tape and orders equal times
except where a single event explicitly contains unordered facts. A redelivery
retains the original identity, payload and timestamps. The tuple offset counts
deliveries, including duplicates. Prices are invented integer points above a
fixed reference per instrument. Only differences within one grid matter.

Each expected row lists actions in order for the input at the same offset.
Report the first differing offset, sequence and action. A halt or unknown
is a required outcome, never a skip. Inputs supply previously established
facts where a unit test starts mid-path. These fragments stop at the asserted
transition, without artificial liquidation, and cover parts of the cited
source cases. priority refers to S02/PRIORITY.md.
"""

from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True, slots=True)
class Event:
    seq: int
    source_ms: int
    receipt_ms: int
    kind: str
    bid: int | None = None
    ask: int | None = None
    facts: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Trace:
    initial: str
    cases: tuple[str, ...]
    priority: tuple[str, ...]
    tape: tuple[Event, ...]
    expected: tuple[tuple[str, ...], ...]


# These are inputs to the cursor, independent of a trading rule.
CURSOR = "t=0 UTC bucket boundary. Empty cursor, next sequence 1."
FIRST = Event(1, 0, 0, "quote", 1400, 1410)
SECOND = Event(2, 0, 0, "quote", 1401, 1411)

# t=0 is the *availability*, one second after N ended. No intervening
# touch. All clock uncertainty is zero except an explicitly bounded quote.
A = ("t=0 at 08:50:01 New York. ICT-A buy N becomes final. Free slot, "
     "X=1340, stop=1179, T=2000. Valid room and funding. Expiry 09:10.")
SIGNAL = Event(1, -1000, 0, "final", facts=("EURUSD-N",))
ARM = ("publish-N", "reserve-slot", "ready-after-2000")
C = ("t=0 at 11:00 New York. ICT-C buy limit 1340 already active at 10:59, "
     "exclusive deadline t=0, stop=1179, T=2000. No earlier execution.")
EXPIRE = ("expire", "release-slot", "no-fill")

# Five sequential M15 bars. The lower side never produces a second pivot.
# At t=0 the last bar ends. Its high is still unknown until publication.
PIVOT = "t=0 at 12:00 UTC. CL M15. Strict pivot test with two neighbors each side."
BARS = (
    Event(1, -3600000, -3599990, "bar", facts=("high=1010", "low=900")),
    Event(2, -2700000, -2699990, "bar", facts=("high=1020", "low=910")),
    Event(3, -1800000, -1799990, "bar", facts=("high=1030", "low=920")),
    Event(4, -900000, -899990, "bar", facts=("high=1025", "low=930")),
    Event(5, 0, 0, "boundary"),
)
PREFIX = (("no-pivot",), ("no-pivot",), ("provisional-3",),
          ("await-second-neighbor",), ("await-finality",))
PIVOT_CASES = ("CL/S01", "CL/S02", "JEA/G01", "JEA/G12")

# Bid extremes for identical M5 buckets S, M, N (08:35, 08:40, 08:45).
# No intervening buckets. GBPUSD M is already final. EURUSD publishes A
# exactly at t=0. The separate GBPUSD N message fixes its own last extreme.
BUY = ("t=0 at 08:50:01 New York. ICT-A/H buy. EUR lows 1180,1210,1340. "
       "GBP lows 5300,5305,unknown. A otherwise valid at X=1340 until 09:10. "
       "Both accounts free with equal state. S and M complete.")
SELL = ("t=0 at 08:50:01 New York. ICT-A/H sale. EUR highs 1820,1790,1660. "
        "GBP highs 5700,5695,unknown. A otherwise valid at X=1660 until 09:10. "
        "Both accounts free with equal state. S and M complete.")
GB_OUT = Event(1, -1000, 0, "final", facts=("GBPUSD-N", "low=5290"))
GB_TIE = Event(1, -1000, 0, "final", facts=("GBPUSD-N", "low=5300"))
EU = Event(2, -1000, 0, "final", facts=("EURUSD-N",))
PEER_TIE = (("peer-tie",), ("A-buy-1340", "H-decline"))
UNKNOWN = ("A-buy-1340", "H-unknown", "block-paired-result")

SCENARIOS = MappingProxyType({
    "ordered-redelivery": Trace(
        CURSOR, ("ICT/X16", "JEA/X03"), (),
        (FIRST, FIRST, SECOND),
        (("admit-1",), ("ignore-redelivery",), ("admit-2",)),
    ),
    "conflicting-identity": Trace(
        CURSOR, ("CL/E12", "JEA/X03", "IE/X17"), (),
        (FIRST, Event(1, 0, 0, "quote", 1401, 1411)),
        (("admit-1",), ("halt-conflicting-identity",)),
    ),
    "missing-sequence": Trace(
        CURSOR, ("JEA/G11",), (),
        (FIRST, Event(3, 1, 1, "quote", 1401, 1411)),
        (("admit-1",), ("halt-missing-2",)),
    ),
    "receipt-inversion": Trace(
        CURSOR, ("JEA/X03", "CL/E12"), (),
        (Event(1, 0, 3, "quote", 1400, 1410), Event(2, 1, 2, "quote", 1401, 1411)),
        (("admit-1",), ("halt-receipt-inversion",)),
    ),
    "strict-readiness": Trace(
        A, ("ICT/A08", "ICT/X01", "ICT/X02", "ICT/X03"), ("P05", "P08"),
        (SIGNAL, Event(2, 1999, 1999, "quote", 1400, 1410),
         Event(3, 2000, 2000, "quote", 1400, 1410),
         Event(4, 2000, 2001, "quote", 1400, 1410),
         Event(5, 2001, 2002, "quote", 1400, 1410),
         Event(6, 2002, 2003, "quote", 1340, 1350),
         Event(7, 2003, 2004, "quote", 1330, 1340)),
        (ARM, ("wait",), ("wait-equality",), ("wait-source",),
         ("activate-1340",), ("rest-bid-only",), ("fill-1340", "protect-1179")),
    ),
    "ambiguous-clock": Trace(
        A, ("ICT/X20", "JEA/X01"), ("P08",),
        (SIGNAL, Event(2, 2001, 2004, "quote", 1400, 1410, ("source-bounds=1999..2003",))),
        (ARM, ("halt-ambiguous-readiness",)),
    ),
    "spread-at-cap": Trace(
        A, ("ICT/X04",), ("P08",),
        (SIGNAL, Event(2, 2001, 2001, "quote", 1400, 1415)),
        (ARM, ("activate-1340",)),
    ),
    "spread-over-cap": Trace(
        A, ("ICT/X04",), ("P08",),
        (SIGNAL, Event(2, 2001, 2001, "quote", 1400, 1416),
         Event(3, 2002, 2002, "quote", 1400, 1410)),
        (ARM, ("reject-spread", "consume", "release-slot"), ("no-retry",)),
    ),
    "price-veto-in-delay": Trace(
        A, ("ICT/A07",), ("P06",),
        (SIGNAL, Event(2, 1500, 1500, "quote", 2000, 2010),
         Event(3, 2001, 2001, "quote", 1400, 1410)),
        (ARM, ("target-spent", "release-slot"), ("no-retry",)),
    ),
    "last-in-window": Trace(
        C, ("ICT/C06",), ("P01",),
        (Event(1, -1, -1, "quote", 1330, 1340),),
        (("fill-1340", "protect-1179"),),
    ),
    "on-cutoff": Trace(
        C, ("ICT/C06",), ("P01",),
        (Event(1, 0, 0, "quote", 1330, 1340),), (EXPIRE,),
    ),
    "after-cutoff": Trace(
        C, ("ICT/C06",), ("P01",),
        (Event(1, 1, 1, "quote", 1330, 1340),), (EXPIRE,),
    ),
    "late-receipt": Trace(
        C, ("ICT/C06",), ("P01",),
        (Event(1, -1, 0, "quote", 1330, 1340),), (EXPIRE,),
    ),
    "publish-first": Trace(
        "t=0 at 08:00 UTC. CL-A buy c ended 07:45, proven final at 07:59:57. "
        "Waiting for first eligible quote. X=1300. No price veto. New H4 "
        "moves oldest required pivot outside the 120-bar window.",
        ("CL/S09",), ("P03",),
        (Event(1, 0, 0, "quote", 1400, 1410, ("final-H4", "final-M15")),),
        (("publish-H4", "retire-trend", "publish-M15", "no-activation"),),
    ),
    "attempt-first": Trace(
        "t=0 at 09:15 UTC. IE-A base buy O ended 04:00, L=1100, Y=1000, "
        "T=1600, prior I known. U at t=-3000. Waiting slot held, valid budget.",
        ("IE/A01", "IE/X01"), ("P04",),
        (Event(1, 0, 0, "quote", 1099, 1109, ("final-M15",)),),
        (("buy-1111", "protect-999", "publish-M15"),),
    ),
    "no-retroactive-cross": Trace(
        "t=0 at 09:15 UTC. IE-A O ended 04:00. L=1100, no I yet. "
        "The first strict breach of L also publishes I.",
        ("IE/A06",), ("P04",),
        (Event(1, 0, 0, "quote", 1099, 1109, ("final-M15-I",)),),
        (("spend-cross-no-prior-I", "publish-M15-I", "no-attempt"),),
    ),
    "no-promotion": Trace(
        "t=0 at 09:14 UTC. Two simultaneous IE-A U origins, earlier parent p, "
        "later q. Free slot. L=1100 for both, all other checks pass. "
        "This is an injected arbitration test.",
        ("IE/X03", "IE/X15"), ("P12",),
        (Event(1, 0, 0, "quote", 1099, 1109, ("U-q", "U-p")),
         Event(2, 2001, 2001, "quote", 1098, 1114),
         Event(3, 2002, 2002, "quote", 1098, 1108)),
        (("record-p-and-q", "reserve-p", "block-q"),
         ("reject-p-spread", "release-slot", "no-promotion"), ("no-retry",)),
    ),
    "pivot-confirm": Trace(
        PIVOT, PIVOT_CASES, (),
        BARS + (Event(6, 0, 5, "bar", facts=("high=1029", "low=940")),),
        PREFIX + (("confirm-3-at-5ms",),),
    ),
    "pivot-tie": Trace(
        PIVOT, PIVOT_CASES, (),
        BARS + (Event(6, 0, 5, "bar", facts=("high=1030", "low=940")),),
        PREFIX + (("reject-3-tie",),),
    ),
    "peer-ordered-equality": Trace(
        BUY, ("ICT/H01",), (),
        (GB_OUT, EU), (("peer-low-extended-in-N",), ("A-buy-1340", "H-copy-A")),
    ),
    "peer-sale": Trace(
        SELL, ("ICT/H02",), (),
        (Event(1, -1000, 0, "final", facts=("GBPUSD-N", "high=5710")), EU),
        (("peer-high-extended-in-N",), ("A-sell-1660", "H-copy-A")),
    ),
    "peer-tie-then-extend": Trace(
        BUY, ("ICT/H03", "ICT/H05"), (),
        (GB_TIE, EU, Event(3, 1, 1, "GBPUSD-quote", 5289, 5299)),
        PEER_TIE + (("outside-window", "unchanged"),),
    ),
    "peer-tie-then-hold": Trace(
        BUY, ("ICT/H03", "ICT/H05"), (),
        (GB_TIE, EU, Event(3, 1, 1, "GBPUSD-quote", 5301, 5311)),
        PEER_TIE + (("outside-window", "unchanged"),),
    ),
    "peer-late": Trace(
        BUY, ("ICT/H06",), (),
        (SIGNAL, Event(2, -1000, 100, "final", facts=("GBPUSD-N", "low=5290"))),
        (("A-buy-1340", "H-no-timely-evidence"), ("classify-late-miss", "no-retry")),
    ),
    "peer-unordered-tie": Trace(
        BUY, ("ICT/H07",), (),
        (Event(1, -1000, 0, "final", facts=("EURUSD-N", "GBPUSD-N-low=5290", "unordered")),),
        (UNKNOWN,),
    ),
    "peer-missing": Trace(
        BUY, ("ICT/H07",), (),
        (Event(1, -1000, 0, "final", facts=("EURUSD-N", "GBPUSD-N-missing")),),
        (UNKNOWN,),
    ),
    "peer-stale": Trace(
        BUY, ("ICT/H07",), (),
        (Event(1, -1000, 0, "final", facts=("EURUSD-N", "GBPUSD-N-stale")),),
        (UNKNOWN,),
    ),
    "peer-wrong-start": Trace(
        BUY, ("ICT/H07",), (),
        (Event(1, -1000, 0, "final", facts=("EURUSD-N", "only-GBPUSD-N-start-08:44:59")),),
        (UNKNOWN,),
    ),
})
