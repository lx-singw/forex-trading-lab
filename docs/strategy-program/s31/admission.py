"""Audit a single negative decision against the reviewed P23 metadata.

There is deliberately no 'approve', market data or validation input mode.
"""

from collections import Counter
import csv
from hashlib import sha256
import io
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = "89fcfac01adf6a566570d4b462eeebe1c165e2da"
REGISTERS = {
    "sources": ("s03/sources.csv", "d2013f17407dcdd68dcd329cb838a2d1784454f6fa01079ea423fbfc5bc987c5"),
    "questions": ("s01/questions.csv", "9c284927154311ba741ceb6cf1c315bd33c5d255651d7211af2ae7317268b350"),
    "routes": ("s31/routes.csv", None),
    "proofs": ("s31/proofs.csv", None),
}
SYMBOLS = ("EURUSD", "GBPUSD")
PARKED = {1, 2, 3, 4, 5, 10, 11, 38}
INSUFFICIENT = {7, 8, 9, 12, 15, 16, 17, 19, 25, 29, 34, 37, 39}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(key):
    name, version = REGISTERS[key]
    path = HERE.parent / name
    require(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1,
            "unsafe-register")
    data = path.read_bytes()
    require(version is None or sha256(data).hexdigest() == version, "register-revision")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""), strict=True))


def sources(original, decisions):
    require(len(original) == 84 and len(decisions) == 42, "route-count")
    totals = {symbol: Counter() for symbol in SYMBOLS}
    for n, row in enumerate(decisions, 1):
        key = f"S{n:02}"
        require(tuple(row) == ("route", "eurusd", "gbpusd", "decisive_limit")
                and row["route"] == key and row["decisive_limit"], "route-schema")
        eur, gbp = original[2*n-2:2*n]
        require(eur["route"] == gbp["route"] and eur["route"], "route-join")
        for record, symbol in zip((eur, gbp), SYMBOLS):
            identity = key + "-" + symbol[:3]
            expected = "BLOCKED"
            if n in PARKED:
                expected = "PARKED"
            elif symbol == "EURUSD" and n in INSUFFICIENT:
                expected = "INSUFFICIENT"
            require(record["id"] == identity and record["instrument"] == symbol
                    and record["owner"] == "D" and record["reviewer"] == "Q"
                    and record["use"] == "desk_review" and record["interval"] == "UNASSIGNED"
                    and record["revision"] == ("1.0.1" if identity == "S15-EUR" else "UNVERIFIED")
                    and (record["kind"] == "unassigned") == (n > 40), "source-scope")
            require(record["disposition"] == row[symbol.lower()] == expected
                    and all(record[k] for k in ("rights", "clock_and_coverage",
                                                 "next_proof", "evidence")), "source-decision")
            totals[symbol][expected] += 1
    return {"routes": len(decisions), "records": len(original), "by_symbol": totals,
            "named_revisions": sum(r["revision"] != "UNVERIFIED" for r in original),
            "admitted": sum(t["ADMITTED"] for t in totals.values())}


def evidence(proofs):
    """Keep unanswered metadata distinct from tests that require observations."""
    require(len(proofs) == 19, "proof-count")
    result = {}
    for n, row in enumerate(proofs, 1):
        if n <= 12:
            key = f"A{n:02}"
            dev = val = "ABSENT" if n in (1, 4, 5, 6) else "UNVERIFIED"
        else:
            key, dev, val = f"Q{n-12:02}", "NOT_RUN", "DEFERRED_S35"
        require(tuple(row) == ("id", "requirement", "development", "validation",
                               "evidence_to_resolve") and row["id"] == key
                and row["requirement"] and row["evidence_to_resolve"], "proof-schema")
        require((row["development"], row["validation"]) == (dev, val), "proof-scope")
        result[key] = [dev, val]
    return result


def decision(exposure, accounts):
    routes = sources(rows("sources"), rows("routes"))
    proofs = evidence(rows("proofs"))
    questions = rows("questions")
    require(len(questions) == len({q["id"] for q in questions}) == 57, "question-count")
    require(routes["admitted"] == 0 and exposure["assigned"] == 0
            and exposure["closed_uses"] == 136 and accounts["blocked"] == 168
            and accounts["withheld"] == 40 and accounts["direct_peer_cells"] == 4
            and accounts["admitted"] == accounts["reduced_approvals"] == 0,
            "new-review-required")
    return {
        "decision": "P23-S31/GD/v1", "date": "2026-12-22", "baseline": BASE,
        "gate": "BLOCKED", "development": "BLOCKED", "restricted": "NO_REGISTRATION",
        "validation": "METADATA_ONLY_BLOCKED", "first_failure": "A01_BEFORE_REQUEST",
        "first_missing_market_instant": None, "market_quality": "UNTESTED",
        "counts_authorized": False, "historical_trials_spent_this_review": 0,
        "retained_questions": len(questions), "sources": routes, "proofs_dev_val": proofs,
        "exposure": exposure, "accounts": accounts,
    }
