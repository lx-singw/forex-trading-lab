"""S29 strict transfer of complete account receipts between trusted lab processes."""

from dataclasses import fields
from fractions import Fraction
from hashlib import sha256
from json import dumps, loads

from . import outcomes, panel, rehearsal, reporting, settled
from .evidence import digest, encode
from .fingerprints import input_digest
from .rehearsal import KEYS, admit, require


def canonical(value):
    return dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False,
                 separators=(",", ":")).encode("ascii")


def stamp(value):
    return sha256(canonical(value)).hexdigest()


def _ledger_value(value):
    # Only these frozen receipt types can cross the worker boundary. No object
    # lookup by module path, generic deserializer, executable payload or file.
    if type(value) in (bool, int, str) or value is None:
        return value
    require(type(value) is list and 2 <= len(value) <= 3, "invalid-transfer")
    if value[0] == "ratio":
        require(len(value) == 3 and type(value[1]) is int and type(value[2]) is int
                and value[2] > 0, "invalid-transfer")
        return Fraction(value[1], value[2])
    require(len(value) == 2, "invalid-transfer")
    tag, data = value
    if tag == "tuple":
        require(type(data) is list, "invalid-transfer")
        return tuple(map(_ledger_value, data))
    for cls in (outcomes.Ledger, outcomes.Mark, outcomes.Parent, outcomes.Opportunity,
                outcomes.Exit, outcomes.Valuation):
        if tag == cls.__module__ + "." + cls.__name__:
            require(type(data) is dict and data.keys() == {f.name for f in fields(cls)},
                    "invalid-transfer")
            return cls(**{k: _ledger_value(v) for k, v in data.items()})
    require(False, "invalid-transfer")


def _events(rows, offset):
    """Index any change in exposure, posted money, decision or daily boundary."""
    for i, row in enumerate(rows, offset + 1):
        if not row.funded:
            continue
        u, x = row.update, row.execution
        decisions = getattr(row, "decisions", ())
        if not (u.entered or u.exited or u.rejection or u.boundaries or decisions
                or x and (x.signals or x.actions or x.vetoes)):
            continue
        yield dict(order=i, receipt_ms=u.step.event.receipt_ms, cash=str(u.state.cash),
                   equity=str(u.state.equity), held=u.state.held, protected=u.protected,
                   gross=str(u.gross), fees=str(u.fees), carry=str(u.carry),
                   entered=u.entered, exited=list(u.exited), rejection=u.rejection,
                   decisions=[d.reason for d in decisions if hasattr(d, "reason")],
                   actions=list(x.actions) if x else [], vetoes=list(x.vetoes) if x else [],
                   boundaries=reporting._value(u.boundaries))


def execute(scope, view, cost):
    result, rows = panel._run(view, cost, scope.master)
    ledger = settled.convert(scope.partition, result, rows)
    item = dict(partition=scope.partition, policy=view.policy, cost=cost, master=result.master,
                source=result.source, offset=result.offset, deliveries=result.deliveries,
                peer=scope.peer if view.policy == "ICT-H" else 0,
                entries=list(result.entries), state=reporting._value(result.state),
                trace=result.trace, marks=reporting._value(result.days), result=digest(result),
                ledger=loads(encode(ledger)), ledger_digest=digest(ledger),
                events=list(_events(rows, result.offset)))
    return item, rows


def pack(mandate, cells):
    mandate = admit(mandate)
    records = list(cells)
    require(tuple((r["policy"], r["cost"]) for r in records) == mandate.keys, "shard-order")
    return dict(mandate=digest(mandate), count=len(records), cells=records, digest=stamp(records))


def merge(partition, envelopes):
    """Validate a whole serial stream or a complete unordered set of worker streams."""
    require(type(envelopes) is tuple and len(envelopes) in (1, 2), "incomplete-shards")
    layouts = ("serial",) if len(envelopes) == 1 else ("even", "odd")
    permitted = [rehearsal.permit(partition, k) for k in layouts]
    pending = {digest(m): m for m in permitted}
    path = rehearsal.source(permitted[0])
    scope = permitted[0].scope
    seen, inputs = {}, {}
    for e in envelopes:
        require(type(e) is dict and set(e) == {"mandate", "count", "cells", "digest"}
                and type(e["mandate"]) is str and e["mandate"] in pending, "foreign-shard")
        request = pending.pop(e["mandate"])
        require(type(e["cells"]) is list and len(e["cells"]) == len(request.keys)
                and type(e["count"]) is int and e["count"] == len(request.keys)
                and stamp(e["cells"]) == e["digest"], "changed-shard")
        for key, item in zip(request.keys, e["cells"], strict=True):
            p, cost = key
            require(key not in seen and type(item) is dict and item.get("policy") == p
                    and item.get("cost") == cost and item.get("partition") == partition
                    and item.get("master") == scope.master, "wrong-lane")
            if p not in inputs:
                v = rehearsal.lane(path, p)
                inputs[p] = (v.offset, len(v.tape), input_digest(v.tape), len(v.peer.tape))
            require((item.get("offset"), item.get("deliveries"), item.get("source"),
                     item.get("peer")) == inputs[p], "different-tape")
            ledger = _ledger_value(item.get("ledger"))
            require(type(ledger) is outcomes.Ledger and ledger.policy == p and ledger.profile == cost
                    and ledger.partition == partition and digest(ledger) == item.get("ledger_digest")
                    and encode(ledger) == canonical(item["ledger"]), "different-account")
            o = outcomes.summarize(ledger, scope.days)
            require(o.valid and o.trades == len(item["entries"])
                    and item["marks"] == [[m.day, str(m.equity)] for m in ledger.marks]
                    and item["state"]["equity"] == str(o.net + 10000)
                    and (item["state"]["gross"], item["state"]["fees"], item["state"]["carry"])
                    == (str(o.gross), str(o.fees), str(o.carry)), "different-money")
            seen[key] = item, ledger
    require(not pending and len(seen) == 84 and len({i["trace"] for i, _ in seen.values()}) == 84,
            "missing-or-duplicate-cell")
    return tuple(seen[k][0] for k in KEYS), tuple(seen[k][1] for k in KEYS)
