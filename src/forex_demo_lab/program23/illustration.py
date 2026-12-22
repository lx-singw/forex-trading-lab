"""Built-in invented reporting example. No reader, strategy invocation or fitted inputs."""

from dataclasses import replace
from fractions import Fraction as F

from .outcomes import Opportunity, example
from .panel import CORE, PROFILES
from .study import Calendar, build


DAYS = (10959, 10960, 10961, 10962, 10963, 10966, 10967, 10968, 10969, 10970)


def witnesses():
    """Ten artificial UTC dates. Two absent adapters, one failed ledger and exact ties."""
    waves = (
        (2, 0, -1, 1, 0, 3, -2, 1, 0, 2),
        (1, 1, 0, 2, -2, 0, 1, -2, 3, -1),
        (0, -1, 1, -1, 0, 2, 0, 1, -1, -1),
        (0, 0, 0, 0, 0, 0, 0, 0, 0, 4),
    )
    calendar = Calendar("validation", DAYS)
    peer_negative = (3, 7)  # one-based observation numbers, fixed before both cost panels
    records = []
    for i, p in enumerate(CORE):
        for cost in PROFILES:
            if cost == "adverse" and p in ("TM-B50", "ICT-C+1h"):
                continue
            changes = waves[i % 3]
            cohort = None
            if p in ("CASH", "TM-A"):
                changes = (0,) * len(DAYS)
            elif p == "CL-A":
                changes = (1,) * len(DAYS)
            elif p == "CL-C":
                changes = waves[3]
            elif p in ("JEA-A", "JEA-B"):
                changes, cohort = waves[0], "shared-jea"
            elif p == "ICT-A":
                changes, cohort = waves[0], "shared-ict"
            elif p == "ICT-H":
                changes, cohort = (2, 0, 0, 1, 0, 3, 0, 1, 0, 2), "shared-ict"
            # Independently supplied accounting examples, never a conversion
            # from one profile's realized balance to another's.
            if cost == "base":
                changes = tuple(F(x * 6, 5) if x > 0 else x for x in changes)
            ledger = example(p, calendar.partition, cost, DAYS, changes, cohort=cohort)
            if p == "ICT-H":
                skips = tuple(Opportunity(f"shared-ict-o{i}", f"shared-ict-c{i}", DAYS[i - 1],
                                          False, False, False, False, "peer-negative", F(0), side="buy")
                              for i in peer_negative)
                ledger = replace(ledger, skips=skips)
            if p == "IE-S" and cost == "adverse":
                ledger = replace(ledger, outage_days=(DAYS[3],))
            records.append(ledger)
    return calendar, tuple(records)


def demonstration():
    return build(*witnesses())
