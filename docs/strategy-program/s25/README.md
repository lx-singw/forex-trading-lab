# Phase 4, Sprint 25 · Hourly challengers and voting rules

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-4--controls-comparison-and-independent-acceptance) · [Contract](CONTRACT.md) · [Reconciliation](RECONCILIATION.md) · [Coverage](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Sprint 25 complete · 25 of 36 sprints**

C01–C08, UNANIMOUS and AGREE2 now run in the isolated synthetic simulator. Together with [CASH and C00](../s10/README.md), this supplies all **12 incumbent accounts** for subsequent integration. The two voting rules each manage one account. Their three members do not contribute additional capital.

## What passed

| Check | Evidence |
| --- | --- |
| 14 signal tests | [Exact boundaries and vote arbitration](../../../tests/program23/test_s25_signals.py), including 27 sign combinations for each rule |
| 7 native tests | [Frozen indicators, abstentions, funding and restarts](../../../tests/program23/test_s25_native.py) checked against [25 pinned files](../../../tests/program23/challenger_reference.py) |
| 11 account tests | [Independent clocks, spread, volume, margin, rollover, gaps and pauses](../../../tests/program23/test_s25_accounts.py) |
| 6 protection tests | [C07 and C08](../../../tests/program23/test_s25_protection.py) at half-risk, after financing and on later competing opportunities |
| 4 durable replay tests | [Pending votes, amended stop, duplicate, tampering and missed settlement](../../../tests/program23/test_s25_replay.py) |
| 40 paired traces | [Ten policies × two costs × two directions](coverage.csv). Each listed native path matched the committed calculation and each common account reconciled independently |

The [five boundary examples](RECONCILIATION.md#discrete-boundary-differences) show where archived floating-point arithmetic changes an outcome at equality. Those examples have separate assertions. They are excluded from the matched traces. S02 exact comparisons govern the program.

The [capacity example](RECONCILIATION.md#protection-and-capacity) shows why whole accounts matter. On identical quotes C05 and C07 identified the same two buys. C05 was still holding the first at the second opening. C07 had already exited at zero net and could take the second. A different gap through the revised stop lost more than the initial gross risk.

## Reproduce

Run from the repository root in the reviewed Linux environment with CPython 3.12.3, SQLite 3.45.1 and the frozen Git objects available locally.

```sh
sha256sum --strict --check docs/strategy-program/s25/S25.sha256
python3 -I -B docs/strategy-program/s25/verify.py
```

The [manifest](S25.sha256) digest is `28cfe0eddd8915ec1614b28a318cefd0498326e0418793e9ea91b854794b45cd`. The verifier walks the S24 release chain, checks allowed runtime imports and recomputes all evidence. A skipped check, changed binding, missing row or unexplained difference fails verification. The S04, S06–S11 and S24 regressions also passed separately. No S04 educator case was assigned to S25.

For one worked example the following command shows raw decisions, the two original stops, the amended levels and final cash flows. All prices and times come from the [invented fixtures](../../../tests/program23/challenger_tapes.py).

```sh
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from forex_demo_lab.program23.challenger_review import compare
from program23.challenger_tapes import amendment

result = compare(*amendment("C08", side=-1, outcome="rollover"))
pair = result.pairs[0]
for lane in ("native", "common"):
    trade = getattr(pair, lane)
    move = getattr(pair, lane + "_move")
    print(lane, result.counts(lane), trade.stop, move.new_stop, trade.net)
PY
```

## Handoff

The core inventory remains 23 candidates, seven matched variants and 12 incumbents. **S26** reviews ten conditional references and records the archive inventory using metadata and invented paths only. G3 remains pending for S27. The [historical blocks](../s03/coverage.csv) are unchanged. No historical comparison, performance claim, demo execution or market access follows from these results. [All previous work remains parked](../PARKED.md).
