"""Q review of the two specific artificial drawings. No imports from the lab."""

from fractions import Fraction as F


DAY = 86_400_000
HOUR = 3_600_000
BUYS = {"C00", "C01", "C02", "C04", "C05", "C06", "C07", "C08", "AGREE2", "UNANIMOUS"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def ratio(item):
    tag, a, b = item
    require(tag == "ratio" and type(a) is type(b) is int and b > 0, "bad-ratio")
    return F(a, b)


def schedule(name, policy, cost, start, tape):
    """The known H1 signals are inputs. Rebuild the first legal fills from quotes."""
    side = 1 if policy in BUYS else -1 if policy == "C03" and name == "validation" else 0
    if not side:
        return None
    signal = start + (2 * HOUR if side < 0 else 0) + 100
    quotes = (q for q in tape if "bid" in q and q["receipt_ms"] > signal + 2000)
    quote = next(quotes)
    slip, fee = (2, 35) if cost == "base" else (5, 50)
    entry = quote["ask"] + slip if side > 0 else quote["bid"] - slip
    distance = 100 if side > 0 else 94
    stop = entry - side * distance
    # One point per 0.01 lot is ten mills. Risk budget 25 USD, fees per side in mills.
    unit = (distance + slip) * 10 + fee * 2
    steps = 25000 // unit
    target = entry + side * 2 * distance
    if name == "development":
        last = next(q for q in quotes if q["bid"] >= target)
        price = target
        reason = "target"
    else:
        last = tape[-2]
        price = last["bid"] - slip if side > 0 else last["ask"] + slip
        reason = "clock"
    return dict(steps=steps, fee=fee, sign=side, entry=entry, stop=stop, signal=signal,
                first=quote["order"], last=last["order"], price=price, reason=reason,
                risk=F(unit * steps, 1000), nominal=F(distance * steps, 100),
                slip=F(slip * steps * (1 if reason == "target" else 2), 100))


def parent_check(tape, parent, plan, values):
    n, price, direction = plan["steps"], plan["price"], plan["sign"]
    entry = plan["entry"]
    t = tape[plan["first"] - 1]["receipt_ms"]
    require((parent["steps"], parent["entry"], parent["side"], parent["signal_ms"],
             parent["activate_ms"], parent["entry_ms"], parent["label"])
            == (n, entry, "buy" if direction == 1 else "sell", plan["signal"], t, t, "closed"),
            "wrong-execution")
    expected = (plan["risk"], plan["nominal"], F(entry * n, 1000), F(n, 10), plan["slip"])
    keys = "planned_risk", "gross_r", "margin", "spread", "slip"
    require(tuple(ratio(parent[k]) for k in keys) == expected, "wrong-terms")
    (_, leg), = parent["exits"][1]
    require((leg["quote_id"], leg["steps"], leg["price"], leg["kind"], leg["at_ms"],
             ratio(leg["gross"])) == (plan["last"], n, price, plan["reason"],
                                      tape[plan["last"] - 1]["receipt_ms"],
                                      F(direction * (price - entry) * n, 100)), "wrong-exit")
    actual = [(v["at_ms"], ratio(v["floating"])) for _, v in parent["valuations"][1]]
    require(actual == values, "different-floating-path")


def verify(record, scope, tape):
    """Dollar results are derived in integer mills before exact fraction comparison."""
    name, policy, cost = (record[k] for k in ("partition", "policy", "cost"))
    start = scope["funded_ms"]
    plan = schedule(name, policy, cost, start, tape)
    rows = {r["order"]: r for r in record["events"]}
    require(list(rows) == sorted(rows) and len(rows) == len(record["events"]), "event-order")
    ledger = record["ledger"][1]
    require((ledger["partition"], ledger["policy"], ledger["profile"], ledger["liabilities"])
            == (name, policy, cost, 0), "ledger-owner")
    require(record["entries"] == ([plan["first"]] if plan else []), "wrong-openings")
    held = gross = fees = carry = floating = 0
    cash = equity = peak = 10_000_000
    depth = F(0)
    day = start // DAY
    marks, values = [], []
    for q in tape:
        number, stamp = q["order"], q["receipt_ms"]
        if stamp < start:
            continue
        row = rows.pop(number, None)
        earned = commission = financing = entered = 0
        protected, exits = None, []
        rollover = stamp // DAY != day
        if rollover:
            require(day == 11025 and stamp == 11026 * DAY, "unexpected-midnight")
            marks.append((day, F(equity, 1000)))
            day += 1
            # Only Thursday longs cross the date in this drawing.
            financing = held * (30 if cost == "base" else 60)
            depth = max(depth, F(peak - equity + financing, peak))
            require(row and len(row["boundaries"]) == 1, "missing-midnight")
            b = row["boundaries"][0]
            require((b["day"], b["held"], F(b["carry"]), F(b["reference"]), F(b["equity"]))
                    == (day, held, F(financing, 1000), F(equity, 1000),
                        F(equity - financing, 1000)), "rollover")
        elif row:
            require(not row["boundaries"], "duplicate-midnight")
        if plan and number == plan["first"]:
            entered = held = plan["steps"]
            protected = plan["stop"]
            commission = held * plan["fee"]
            require(row and row["actions"] == ["entry", "protect"], "unprotected")
        if held and "bid" in q:
            direction = plan["sign"]
            side = q["bid"] if direction > 0 else q["ask"]
            require((side - plan["stop"]) * direction > 0, "stop-before-exit")
            if number == plan["last"]:
                earned = (plan["price"] - plan["entry"]) * direction * held * 10
                exits = [held]
                commission = held * plan["fee"]
                require(row and row["actions"] == [plan["reason"]], "missing-exit")
                held = floating = 0
            else:
                move = (side - plan["entry"]) * direction - (2 if cost == "base" else 5)
                floating = held * (move * 10 - plan["fee"])
                values.append((stamp, F(floating, 1000)))
        gross += earned
        fees += commission
        carry += financing
        cash += earned - commission - financing
        equity = cash + floating
        peak = max(peak, equity)
        depth = max(depth, F(peak - equity, peak))
        if row:
            require((row["receipt_ms"], row["held"], row["entered"], row["protected"],
                     row["exited"]) == (stamp, held, entered, protected, exits), "inventory")
            actual = tuple(F(row[k]) for k in ("gross", "fees", "carry", "cash", "equity"))
            require(actual == tuple(F(z, 1000) for z in
                                    (earned, commission, financing, cash, equity)), "posting")
    require(not rows and held == 0 and cash == equity, "unfinished-trace")
    marks.append((day, F(cash, 1000)))
    require([(d, F(q)) for d, q in record["marks"]] == marks
            == [(q["day"], ratio(q["equity"])) for _, q in ledger["marks"][1]], "wrong-marks")
    state = record["state"]
    require(F(state["max_drawdown"]) == depth and F(state["peak"]) == F(peak, 1000)
            and not state["paused"] and state["pauses"] == 0, "wrong-risk")
    require(not state["incidents"] and state["waiting"] is state["commitment"] is None
            and tuple(F(state[k]) for k in ("gross", "fees", "carry", "equity"))
            == tuple(F(q, 1000) for q in (gross, fees, carry, cash)), "final-cash")
    parents = ledger["parents"][1]
    require(len(parents) == int(plan is not None), "parent-count")
    if plan:
        parent_check(tape, parents[0][1], plan, values)
    return len(values), len(parents), int(carry > 0)
