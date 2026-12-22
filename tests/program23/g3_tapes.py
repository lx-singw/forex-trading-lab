"""S27 invented trade witnesses. Each call constructs an independent chart and book."""

from functools import partial

from forex_demo_lab.program23 import (
    breaker, comlucro, expansion, failure, five_minute, fourth, inter_equity,
    jea_a, jea_b, jea_d, judas, raid, silver, turn, turtle,
)

from . import (
    box_tapes, breaker_tapes, cameron_tapes, cl_tapes, confirm_tapes, failure_tapes,
    ict_tapes, ie_tapes, judas_tapes, london_tapes, ote_tapes, peer_tapes, raid_tapes,
    slow_tapes, turtle_tapes, week_tapes, weekly_tapes,
)


# Reuse each matched pair's raw input, including the unshifted Silver Bullet day.
_WITNESSES = {
    "CL-A": (cl_tapes.fixture, comlucro.Candidate),
    "CL-B": (partial(cl_tapes.fixture, "CL-B", short=True), comlucro.Candidate),
    "CL-C": (cameron_tapes.fixture, turn.Candidate),
    "JEA-A": (confirm_tapes.fixture, jea_a.Direct),
    "JEA-B": (confirm_tapes.fixture, jea_b.Confirmed),
    "JEA-C": (slow_tapes.fixture, expansion.Candidate),
    "JEA-D": (weekly_tapes.fixture, jea_d.Swing),
    "IE-A": (ie_tapes.fixture, inter_equity.Candidate),
    "IE-B": (ie_tapes.fixture, inter_equity.Candidate),
    "IE-C": (ie_tapes.fixture, inter_equity.Candidate),
    "TM-A": (week_tapes.fixture, fourth.Candidate),
    "TM-B": (breaker_tapes.fixture, breaker.Candidate),
    "TM-C": (failure_tapes.fixture, failure.Candidate),
    "TM-D": (breaker_tapes.fixture, five_minute.Candidate),
    "TM-E": (london_tapes.fixture, fourth.Candidate),
    "ICT-A": (raid_tapes.fixture, raid.Candidate),
    "ICT-B": (ote_tapes.fixture, five_minute.Candidate),
    "ICT-C": (ict_tapes.paired, silver.Silver),
    "ICT-D": (judas_tapes.fixture, judas.Candidate),
    "ICT-E": (box_tapes.fixture, expansion.Candidate),
    "ICT-F": (partial(raid_tapes.fixture, overrides=((raid_tapes.FILL, 1310, 10),)),
              turn.Candidate),
    "ICT-G": (turtle_tapes.fixture, turtle.Candidate),
    "ICT-H": (raid_tapes.fixture, raid.Candidate),
}
for _match, _source in (
        ("IE-S", "IE-A"), ("TM-B50", "TM-B"), ("TM-E0", "TM-E"),
        ("ICT-A0", "ICT-A"), ("ICT-B50-ICT", "ICT-B"), ("ICT-C+1h", "ICT-C"),
        ("ICT-G-return", "ICT-G")):
    _WITNESSES[_match] = _WITNESSES[_source]

POLICIES = tuple(_WITNESSES)


def fixture(policy):
    """Return the policy's original Panel or Study and its raw EURUSD tape."""
    source, _ = _WITNESSES[policy]
    return source()


def candidate(policy, study, profile):
    """Bind only the declared policy, cost and clock. H also gets timely GBPUSD evidence."""
    _, account = _WITNESSES[policy]
    if policy in ("JEA-A", "JEA-B", "JEA-D", "TM-C", "ICT-D"):
        return account(study, profile)
    if policy == "ICT-H":
        return account(study, policy, profile, peer=peer_tapes.fixture(study))
    return account(study, policy, profile)
