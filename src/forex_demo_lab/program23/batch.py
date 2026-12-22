"""S29. Close the two synthetic studies before releasing any result."""

from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations

from . import matrix, panel, rehearsal, reporting, shards, study
from .balances import Account, CAPITAL
from .evidence import digest
from .rehearsal import PARTITIONS, SCOPES, require


# Published S27/G3 receipts. Development must reproduce both without refitting.
G3 = ("55d61d312d3c9b6e6d9418e88fbf815f6dd8415ad457f8f15b13f4405c752d81",
      "eabae0f840646b5fc1c05c10d8b1bf36169150fbcf623be8cbd5fc8dfe1607e9")
JOBS = tuple((partition, layout) for layout in rehearsal.LAYOUTS for partition in PARTITIONS)


def _result(item):
    """Reconstruct the closed S27 account record and verify its exact typed digest."""
    state = dict(item["state"])
    for field in ("gross", "fees", "carry", "equity", "reference", "peak", "max_drawdown"):
        state[field] = F(state[field])
    state["incidents"] = tuple(state["incidents"])
    end = Account(**state)
    require(not end.incidents and not end.occupied and end.equity == end.cash
            and reporting._value(end) == item["state"], "bad-final-state")
    result = panel.Result(item["policy"], item["cost"], item["master"], item["source"],
                          item["offset"], item["deliveries"], tuple(item["entries"]),
                          tuple((day, F(equity)) for day, equity in item["marks"]), end,
                          item["trace"])
    require(digest(result) == item["result"], "changed-result")
    return result


def _postings(path, result, events):
    cash, held, order = CAPITAL, 0, 0
    gross = fees = carry = F(0)
    entries = []
    for row in events:
        require(order < row["order"] <= len(path.tape), "duplicate-audit-event")
        order = row["order"]
        e = path.tape[order - 1]
        require(e.receipt_ms == row["receipt_ms"] and e.receipt_ms >= path.clock.funded_ms,
                "wrong-audit-clock")
        if row["entered"]:
            require(not held and row["protected"] is not None, "missing-protection")
            entries.append(order)
        held += row["entered"] - sum(row["exited"])
        gross += F(row["gross"])
        fees += F(row["fees"])
        carry += F(row["carry"])
        cash = CAPITAL + gross - fees - carry
        require(sum(F(b["carry"]) for b in row["boundaries"]) == F(row["carry"])
                and row["held"] == held >= 0 and cash == F(row["cash"]), "bad-audit-posting")
    s = result.state
    require(not held and tuple(entries) == result.entries and (cash, gross, fees, carry)
            == (s.cash, s.gross, s.fees, s.carry), "wrong-closing-balance")


def _interval(scope, outcome, state):
    # S28's stand-alone ledgers describe whole UTC dates. These two short
    # exercises supply actual funded boundaries and a full S07 duration clock.
    start, end = scope.funded_ms, scope.end_ms
    require(all(start <= a <= b <= end for a, b, _ in outcome.holds), "unfunded-hold")
    require(outcome.max_drawdown == state.max_drawdown and outcome.pauses == state.pauses,
            "different-event-risk")

    def clip(interval):
        a, b = interval
        require(start <= a < end and b >= a, "unfunded-loss")
        return a, min(b, end)

    return replace(outcome, start_ms=start, end_ms=end,
                   underwater=tuple(map(clip, outcome.underwater)),
                   worst_interval=clip(outcome.worst_interval) if outcome.worst_interval else None,
                   longest_drawdown_ms=state.longest_drawdown_ms)


def _funded(scope, section, accounts):
    cells = tuple(replace(c, outcome=_interval(scope, c.outcome, accounts[c.policy]))
                  if c.valid else c for c in section.cells)
    require(tuple(c.policy for c in cells if c.valid) == panel.CORE, "core-incomplete")
    pairs = tuple(study._pair(a, b) for a, b in combinations(cells, 2))
    require(sum(p.status == "complete" for p in pairs) == 861
            and all(p.contrast.exposure.total_ms == scope.end_ms - scope.funded_ms
                    for p in pairs if p.contrast), "wrong-exposure-denominator")
    groups = tuple(study._groups(cells, pairs, ()))
    return study.Panel(section.profile, cells, pairs, groups)


def reconcile(scope, envelopes):
    require(type(scope) is rehearsal.Envelope and scope in SCOPES
            and digest(scope) == digest(rehearsal.permit(scope.partition, "serial").scope),
            "unregistered-envelope")
    items, ledgers = shards.merge(scope.partition, envelopes)
    path = rehearsal.source(rehearsal.permit(scope.partition, "serial"))
    results = tuple(map(_result, items))
    for item, result in zip(items, results, strict=True):
        _postings(path, result, item["events"])
    report = study.build(study.Calendar(scope.partition, scope.days), ledgers)
    profiles, receipts = [], []
    for cost, section in zip(panel.PROFILES, report.panels, strict=True):
        accounts = tuple(r for r in results if r.profile == cost)
        receipts.append(digest(accounts))
        profiles.append(_funded(scope, section, {r.policy: r.state for r in accounts}))
    if scope.partition == "development":
        require(tuple(receipts) == G3, "changed-G3-development")
    require(not report.runs if scope.partition == "development" else len(report.runs) == 3,
            "wrong-inference-partition")
    require(all(s.disposition == "inconclusive" for s in report.screens), "unqualified-evidence")
    return items, replace(report, panels=tuple(profiles)), tuple(receipts)


def close(streams):
    """No partial report, duplicate shard, surviving subset or transferred balance."""
    require(type(streams) is dict and streams.keys() == set(JOBS), "missing-workers")
    result = []
    for scope in SCOPES:
        name = scope.partition
        first = reconcile(scope, (streams[name, "serial"],))
        # Deliberately reduce the second lane before the first.
        second = reconcile(scope, (streams[name, "odd"], streams[name, "even"]))
        require(shards.canonical(first[0]) == shards.canonical(second[0])
                and first[2] == second[2], "worker-trace-disagreement")
        require(reporting.machine(first[1]) == reporting.machine(second[1])
                and reporting.html(first[1]) == reporting.html(second[1]), "report-disagreement")
        result.append(first)
    inventory = matrix.inventory(*(r[1] for r in result))
    require(len(inventory.combined.cells) == 208 and len(inventory.combined.pairs) == 3036
            and len(inventory.cl.core) == 15 and len(inventory.jea.core) == 16,
            "incomplete-inventory")
    return tuple(result), inventory
