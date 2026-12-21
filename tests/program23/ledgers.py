"""Hand-posted examples for P23-G0.1. No simulator, floating point or generated answers.

Tapes start at the first admissible decision after a fully known setup. Each
quote has source = receipt, in milliseconds relative to 23:59:50 UTC Wednesday
(ICT-A instead starts at 08:50:04 New York on a regular session).
These are injected execution states, not assertions of chart reachability.
Price levels count points above 1.10000. Volume counts 0.01-lot steps.
"""

from dataclasses import dataclass
from decimal import Decimal
from types import MappingProxyType
from typing import NamedTuple


class Event(NamedTuple):
    ms: int
    bid: int | None = None
    ask: int | None = None
    kind: str = "quote"
    rival: str = ""  # a fresh, otherwise eligible origin on the same account


class Order(NamedTuple):
    policy: str
    side: str
    limit: int | None
    stop: int
    target: int
    first: int | None = None


class Fill(NamedTuple):
    kind: str
    price: int
    steps: int


class Posting(NamedTuple):
    actions: tuple[str | Fill, ...]
    reserved: int
    held: int
    gross: Decimal
    fees: Decimal
    carry: Decimal
    cash: Decimal
    equity: Decimal | None
    reference: Decimal
    paused: bool


def row(*actions, reserved=0, held=0, gross="0", fees="0", carry="0",
        cash="10000", equity="10000", reference="10000", paused=False):
    """Transcribe USD strings exactly. No derived balances, prices or quantities."""
    return Posting(actions, reserved, held, Decimal(gross), Decimal(fees), Decimal(carry),
                   Decimal(cash), None if equity is None else Decimal(equity),
                   Decimal(reference), paused)


@dataclass(frozen=True)
class Path:
    cases: tuple[str, ...]
    order: Order
    cost: str
    tape: tuple[Event, ...]
    expected: tuple[Posting, ...]


CL = Order("CL-A", "buy", 1095, 999, 1450, 1287)
CL_SHORT = Order("CL-A", "sell", 1315, 1411, 960, 1123)
JEA = Order("JEA-A", "buy", 1080, 979, 1600)
IE = Order("IE-A", "buy", None, 999, 1600)
IE_SHORT = Order("IE-A", "sell", None, 1611, 1010)
TM_B = Order("TM-B", "buy", 1460, 1289, 2000)
TM_D = Order("TM-D", "buy", 1420, 1289, 2000)
ICT = Order("ICT-A", "buy", 1340, 1179, 2000)

# Only immutable prefixes are reused. All changes to cash are literal postings.
CL_RESERVE = row("reserve", reserved=22)
CL_OPEN = row(Fill("entry", 1095, 22), "protect", held=22, fees="0.77",
              cash="9999.23", equity="9995.82")
CL_HALF = row(Fill("first", 1287, 11), held=11, gross="21.12", fees="0.385",
              cash="10019.965", equity="10040.48")
CL_FULL_STOP = row(Fill("stop", 997, 22), gross="-21.56", fees="0.77",
                   cash="9976.90", equity="9976.90")
IE_OPEN = row(Fill("entry", 1108, 21), "protect", held=21, fees="0.735",
              cash="9999.265", equity="9995.59")
JEA_RESERVE = row("reserve", reserved=22)
JEA_OPEN = row(Fill("entry", 1080, 22), "protect", held=22, fees="0.77",
               cash="9999.23", equity="9995.82")

# High 1287 never reaches the final target at 1450. Same OHLC, different ordering.
HIGH_FIRST = (
    Event(0, 1140, 1150), Event(1000, 1287, 1297), Event(2000, 1085, 1095),
    Event(3000, 999, 1009), Event(4000, 1050, 1060),
)
FILL_FIRST = (
    Event(0, 1140, 1150), Event(1000, 1085, 1095), Event(2000, 1287, 1297),
    Event(3000, 999, 1009), Event(4000, 1050, 1060),
)
WEDNESDAY = FILL_FIRST[:3] + (
    Event(10000, kind="roll"), Event(10001, kind="restart"),
    Event(10002, 999, 1009),
)
SHORT_WIDEN = (Event(0, 1260, 1270), Event(1000, 1315, 1325), Event(2000, 1315, 1411))
JEA_GAP = (Event(0, 1280, 1290), Event(1000, 900, 915))
IE_SALE = (Event(0, 1504, 1514), Event(1000, 990, 1000))
TM_GAP = (Event(0, 1500, 1508), Event(1000, 1200, 1210))
ICT_MORNING = (Event(0, 1400, 1410), Event(116000, 1330, 1340))
ICT_BOOK = (row("reserve", reserved=14),
            row(Fill("entry", 1340, 14), "protect", held=14, fees="0.49",
                cash="9999.51", equity="9997.34"))

LEDGERS = MappingProxyType({
    "high-before-fill": Path(
        ("CL/E02", "CL/E05", "CL/E07"), CL, "base", HIGH_FIRST, (
            CL_RESERVE, row("wait", reserved=22), CL_OPEN, CL_FULL_STOP,
            row("flat", cash="9976.90", equity="9976.90"),
        )),
    "fill-before-high": Path(
        ("CL/E02", "CL/E05", "CL/E07"), CL, "base", FILL_FIRST, (
            CL_RESERVE, CL_OPEN, CL_HALF,
            row(Fill("stop", 997, 11), gross="-10.78", fees="0.385",
                cash="10008.80", equity="10008.80"),
            row("flat", cash="10008.80", equity="10008.80"),
        )),
    "both-capped": Path(
        ("CL/E05", "CL/E07"), CL, "base", FILL_FIRST[:2] + (Event(2000, 1500, 1510),), (
            CL_RESERVE, CL_OPEN,
            row(Fill("first", 1287, 11), Fill("target", 1450, 11),
                gross="60.17", fees="0.77", cash="10058.63", equity="10058.63"),
        )),
    "split-carry": Path(
        ("CL/E07", "CL/E09", "CL/E11"), CL, "base", WEDNESDAY, (
            CL_RESERVE, CL_OPEN, CL_HALF,
            row("roll", held=11, carry="0.99", cash="10018.975", equity="10039.49",
                reference="10040.48"),
            row("restore", held=11, cash="10018.975", equity="10039.49", reference="10040.48"),
            row(Fill("stop", 997, 11), gross="-10.78", fees="0.385",
                cash="10007.81", equity="10007.81", reference="10040.48"),
        )),
    "split-carry-adverse": Path(
        ("CL/E07", "CL/E09", "CL/E11"), CL, "adverse", WEDNESDAY, (
            CL_RESERVE,
            row(Fill("entry", 1095, 22), "protect", held=22, fees="1.10",
                cash="9998.90", equity="9994.50"),
            row(Fill("first", 1287, 11), held=11, gross="21.12", fees="0.55",
                cash="10019.47", equity="10039.49"),
            row("roll", held=11, carry="1.98", cash="10017.49", equity="10037.51",
                reference="10039.49"),
            row("restore", held=11, cash="10017.49", equity="10037.51", reference="10039.49"),
            row(Fill("stop", 994, 11), gross="-11.11", fees="0.55",
                cash="10005.83", equity="10005.83", reference="10039.49"),
        )),
    "busy": Path(
        ("CL/E10", "CL/E11"), CL, "base", (
            Event(0, 1140, 1150), Event(500, 1130, 1140, rival="b"),
            Event(1000, 1085, 1095), Event(2000, 1287, 1297, rival="c"),
            Event(2100, kind="restart"), Event(3000, 999, 1009, rival="d"),
        ), (
            CL_RESERVE, row("wait", "block:b", reserved=22), CL_OPEN,
            row(Fill("first", 1287, 11), "block:c", held=11, gross="21.12",
                fees="0.385", cash="10019.965", equity="10040.48"),
            row("restore", held=11, cash="10019.965", equity="10040.48"),
            row(Fill("stop", 997, 11), "block:d", gross="-10.78", fees="0.385",
                cash="10008.80", equity="10008.80"),
        )),
    "short-widen": Path(
        ("CL/E02", "CL/E04", "CL/E07"), CL_SHORT, "base", SHORT_WIDEN, (
            CL_RESERVE,
            row(Fill("entry", 1315, 22), "protect", held=22, fees="0.77",
                cash="9999.23", equity="9995.82"),
            row(Fill("stop", 1413, 22), gross="-21.56", fees="0.77",
                cash="9976.90", equity="9976.90"),
        )),
    "short-widen-adverse": Path(
        ("CL/E04", "CL/E07"), CL_SHORT, "adverse", SHORT_WIDEN, (
            CL_RESERVE,
            row(Fill("entry", 1315, 22), "protect", held=22, fees="1.10",
                cash="9998.90", equity="9994.50"),
            row(Fill("stop", 1416, 22), gross="-22.22", fees="1.10",
                cash="9975.58", equity="9975.58"),
        )),
    "bid-only": Path(
        ("JEA/A04", "JEA/X10"), JEA, "base", (
            Event(0, 1280, 1290), Event(1000, 1080, 1090),
            Event(2000, 1081, 1091), Event(3000, 1050, 1060),
        ), (JEA_RESERVE, row("visit", reserved=22), row("retire"), row("spent"))),
    "visit-to-target": Path(
        ("JEA/A01", "JEA/A03", "JEA/X06", "JEA/X10"), JEA, "base", (
            Event(0, 1280, 1290), Event(1000, 1080, 1090), Event(2000, 1072, 1082),
            Event(3000, 1070, 1080), Event(4000, 1650, 1660),
        ), (
            JEA_RESERVE, row("visit", reserved=22), row("wait", reserved=22), JEA_OPEN,
            row(Fill("target", 1600, 22), gross="114.40", fees="0.77",
                cash="10112.86", equity="10112.86"),
        )),
    "through-stop": Path(
        ("JEA/A05", "JEA/X05", "JEA/X10"), JEA, "base", JEA_GAP, (
            JEA_RESERVE,
            row(Fill("entry", 1080, 22), "protect", Fill("stop", 898, 22),
                gross="-40.04", fees="1.54", cash="9958.42", equity="9958.42"),
        )),
    "through-stop-adverse": Path(
        ("JEA/A05", "JEA/X05", "JEA/X10"), JEA, "adverse", JEA_GAP, (
            row("reserve", reserved=21),
            row(Fill("entry", 1080, 21), "protect", Fill("stop", 895, 21),
                gross="-38.85", fees="2.10", cash="9959.05", equity="9959.05"),
        )),
    "market-wednesday": Path(
        ("IE/X05", "IE/X10", "IE/X16"), IE, "base", (
            Event(0, 1096, 1106), Event(10000, kind="roll"),
            Event(10001, kind="restart"), Event(11000, 999, 1009),
        ), (
            IE_OPEN,
            row("roll", held=21, carry="1.89", cash="9997.375", equity="9993.70",
                reference="9995.59"),
            row("restore", held=21, cash="9997.375", equity="9993.70", reference="9995.59"),
            row(Fill("stop", 997, 21), gross="-23.31", fees="0.735",
                cash="9973.33", equity="9973.33", reference="9995.59"),
        )),
    "market-sale": Path(
        ("IE/X05", "IE/X06"), IE_SHORT, "base", IE_SALE, (
            row(Fill("entry", 1502, 21), "protect", held=21, fees="0.735",
                cash="9999.265", equity="9995.59"),
            row(Fill("target", 1010, 21), gross="103.32", fees="0.735",
                cash="10101.85", equity="10101.85"),
        )),
    "market-sale-adverse": Path(
        ("IE/X05", "IE/X06"), IE_SHORT, "adverse", IE_SALE, (
            row(Fill("entry", 1499, 19), "protect", held=19, fees="0.95",
                cash="9999.05", equity="9994.30"),
            row(Fill("target", 1010, 19), gross="92.91", fees="0.95",
                cash="10091.01", equity="10091.01"),
        )),
    "gap-pause": Path(
        ("IE/X07", "IE/X13", "IE/X16"), IE, "base", (
            Event(0, 1096, 1106), Event(1000, 600, 610), Event(2000, kind="restart"),
            Event(3000, 1200, 1210, rival="e"),
        ), (
            IE_OPEN,
            row(Fill("stop", 598, 21), "pause", gross="-107.10", fees="0.735",
                cash="9891.43", equity="9891.43", paused=True),
            row("restore", cash="9891.43", equity="9891.43", paused=True),
            row("block:e", cash="9891.43", equity="9891.43", paused=True),
        )),
    "missing-settlement": Path(
        ("JEA/X16",), JEA, "base", (
            Event(0, 1280, 1290), Event(1000, 1070, 1080), Event(3000, kind="end"),
        ), (
            JEA_RESERVE, JEA_OPEN,
            row("unresolved", held=22, cash="9999.23", equity=None),
        )),
    "breaker-gap": Path(
        ("TM/X07", "TM/X11"), TM_B, "base", TM_GAP, (
            row("reserve", reserved=13),
            row(Fill("entry", 1460, 13), "protect", Fill("stop", 1198, 13),
                gross="-34.06", fees="0.91", cash="9965.03", equity="9965.03"),
        )),
    "midpoint-gap": Path(
        ("TM/X07", "TM/X11"), TM_D, "base", TM_GAP, (
            row("reserve", reserved=17),
            row(Fill("entry", 1420, 17), "protect", Fill("stop", 1198, 17),
                gross="-37.74", fees="1.19", cash="9961.07", equity="9961.07"),
        )),
    "stop-before-clock": Path(
        ("ICT/X14",), ICT, "base", ICT_MORNING + (Event(25796000, 1179, 1189, "close"),),
        ICT_BOOK + (row(Fill("stop", 1177, 14), gross="-22.82", fees="0.49",
                        cash="9976.20", equity="9976.20"),)),
    "clock-exit": Path(
        ("ICT/X14",), ICT, "base", ICT_MORNING + (Event(25796000, 1400, 1410, "close"),),
        ICT_BOOK + (row(Fill("clock", 1398, 14), gross="8.12", fees="0.49",
                        cash="10007.14", equity="10007.14"),)),
    "no-clock-exit": Path(
        ("ICT/X15",), ICT, "base", ICT_MORNING + (Event(26696000, kind="end"),),
        ICT_BOOK + (row("unresolved", held=14, cash="9999.51", equity=None),)),
})
