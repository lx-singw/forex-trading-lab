"""Analyze retained read-only NTP exchange receipts without setting a clock."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
from math import ceil, floor
import struct

from forex_demo_lab.trendline import data

SECOND_NS = 1_000_000_000
NTP_EPOCH_SECONDS = 2_208_988_800
FRACTION_SCALE = 1 << 32
ROOT_SCALE = 1 << 16
BRACKET_TOLERANCE_NS = 1_000_000
MAX_BRACKET_NS = 3 * SECOND_NS
PACKET = struct.Struct("!BBbbiI4sQQQQ")


@dataclass(frozen=True)
class ClockSample:
    wall_ns: int
    monotonic_before_ns: int
    monotonic_after_ns: int

    def __post_init__(self):
        for value in (self.wall_ns, self.monotonic_before_ns, self.monotonic_after_ns):
            data.integer(value)
        if self.monotonic_before_ns > self.monotonic_after_ns:
            raise ValueError("reversed monotonic sample")


def client_stamp(wall_ns):
    seconds, fraction_ns = divmod(wall_ns, SECOND_NS)
    seconds += NTP_EPOCH_SECONDS
    if not 0 <= seconds < FRACTION_SCALE:
        raise ValueError("NTP era zero required")
    return (seconds << 32) | (fraction_ns * FRACTION_SCALE // SECOND_NS)


def _utc_ns(stamp):
    return Fraction(stamp * SECOND_NS, FRACTION_SCALE) - NTP_EPOCH_SECONDS * SECOND_NS


def analyze_reply(reply, before, after, *, expected_version=4):
    """Bound the offset during one exchange under declared clock assumptions."""
    mono_min = after.monotonic_before_ns - before.monotonic_after_ns
    mono_max = after.monotonic_after_ns - before.monotonic_before_ns
    wall_elapsed = after.wall_ns - before.wall_ns
    if not 0 <= mono_min <= mono_max <= MAX_BRACKET_NS:
        raise ValueError("invalid local exchange duration")
    if not mono_min - BRACKET_TOLERANCE_NS <= wall_elapsed <= mono_max + BRACKET_TOLERANCE_NS:
        raise ValueError("wall and monotonic clocks disagree")
    if len(reply) != PACKET.size:
        raise ValueError("plain NTP response must be 48 bytes")
    flags, stratum, _, precision, root_delay, root_dispersion, _, _, origin, received, sent = PACKET.unpack(reply)
    version = (flags >> 3) & 7
    if expected_version not in (3, 4) or version != expected_version:
        raise ValueError(f"expected NTP version {expected_version}, received {version}")
    if flags & 0xC7 != 0x04 or not 1 <= stratum <= 15:
        raise ValueError("expected synchronized server without leap flags")
    if version == 3 and root_dispersion >= 1 << 31:
        raise ValueError("negative NTPv3 root dispersion")
    if origin != client_stamp(before.wall_ns):
        raise ValueError("origin stamp does not match this request")
    if not 0 < received <= sent or not -63 <= precision <= 0:
        raise ValueError("invalid server timestamps or precision")

    server_receive, server_send = _utc_ns(received), _utc_ns(sent)
    path_delay = wall_elapsed - (server_send - server_receive)
    if path_delay < -BRACKET_TOLERANCE_NS:
        raise ValueError("server processing exceeds local exchange duration")
    server_radius = ceil((
        Fraction(max(0, root_delay), 2 * ROOT_SCALE)
        + Fraction(root_dispersion, ROOT_SCALE)
        + Fraction(2) ** precision
    ) * SECOND_NS)
    radius = server_radius + BRACKET_TOLERANCE_NS
    offset_min = floor(server_send - after.wall_ns - radius)
    offset_max = ceil(server_receive - before.wall_ns + radius)
    return {
        "version": version,
        "stratum": stratum,
        "local_bracket_ns": [mono_min, mono_max],
        "path_delay_ns": ceil(path_delay),
        "server_reported_uncertainty_ns": server_radius,
        "utc_minus_local_ns": [offset_min, offset_max],
    }


def assess_attempt(attempt, *, version=4):
    outcome = attempt["outcome"]
    if outcome != "response":
        return {"outcome": outcome}
    try:
        measurement = analyze_reply(bytes.fromhex(attempt["reply"]), ClockSample(**attempt["before"]),
                                    ClockSample(**attempt["after"]), expected_version=version)
    except ValueError as exc:
        return {"outcome": "rejected", "reason": str(exc)}
    return {"outcome": "usable_sample", **measurement}


def report(receipt):
    attempts = receipt["ntp"]
    results = {host: assess_attempt(attempt) for host, attempt in attempts.items()}
    nist = attempts.get("time.nist.gov", {})
    v3 = None
    if nist.get("outcome") == "response" and nist["reply"].lower().startswith("1c01"):
        packet = bytes.fromhex(nist["reply"])
        if packet[12:16] == b"NIST":
            # Separately review this retained stratum-one UTC(NIST) response.
            v3 = assess_attempt(nist, version=3)
    return {
        "kind": "collector_utc_reference",
        "ntp": results,
        "nist_v3_followup": v3,
        "https": receipt["https"],
        "usable_ntp_samples": sum(row["outcome"] == "usable_sample" for row in results.values()),
        "clock_calibrated": False,
        "market_data_read": False,
        "actual_counts": None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", help="retained time-reference acquisition receipt")
    parser.add_argument("output", help="new JSON diagnostic report path")
    args = parser.parse_args()
    receipt, digest = data.read_json(args.receipt)
    data.write_new(args.output, {**report(receipt), "receipt_sha256": digest})


if __name__ == "__main__":
    main()
