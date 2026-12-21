# CASH and C00 reference contract

[Sprint receipt](README.md) · [Native and adapted evidence](RECONCILIATION.md) · [Comparator rules](../COMPARATORS.md#proof-required-before-comparing-money) · [S02 definitions](../s02/DEFINITIONS.md) · [S09 recovery](../s09/CONTRACT.md)

## Scope and lineage

This release has two policy IDs, `CASH` and `C00`. Each pair of native and common accounts processes a single ordered invented EURUSD tape with one cost profile. Every account starts flat with USD 10,000. Neither account may provide signals, fills, votes or capital to the other. There is no reader for historical prices, terminal connection, demo action or order interface. The [S05 command](../s05/CONTRACT.md) remains unchanged.

The [test-only reference](../../../tests/program23/native_reference.py) binds 15 files to committed snapshot `343f1a0ba6d7b2fafca901af1c6067751e9ae99a`. It retrieves local Git blobs with replacements and lazy fetch disabled, verifies their SHA-256 digests and extracts only the listed definitions into a private test namespace. No import resolves to a working-tree version of a parked module. The comparison runtime has no Git dependency and cannot invoke a legacy study.

| Reference | Authority and role |
| --- | --- |
| CASH | The frozen 115 cash rule always abstains, including when all members agree. The common account uses the S06 chart and S07 book without any order path. No interest, turnover, exposure or transaction costs. Trade ratios have no denominator. |
| C00 signal | The [original baseline](../../BASELINE.md), 008 declaration and committed `strategies.decide` and `model.signal` specify the 20/50 crossover. The [pure rule](../../../src/forex_demo_lab/program23/hourly.py) exposes exact old and new differences, 14 true ranges, signed side, distance and disposition. |
| Native account | `ExecutableEquityResearchTickSimulator` combines the 201-hour research decision clock, tick execution and 019B fill-equity correction. The [exact native model](../../../src/forex_demo_lab/program23/native_hour.py) reproduces the rules in point and USD fractions. Archived binary arithmetic is measured separately. |
| Common account | The [paired controller](../../../src/forex_demo_lab/program23/controls.py) derives signals from S06 H1 publications and applies the existing S08 C00 market path with S07 funding and S02 priority. All inputs are observations. Callers cannot inject a side, price target, position size or order. |
| Terms | The two [003 profiles](../ENGINEERING.md#4-execution-and-funding-contract) already apply to the native tick reference. The 001 OHLC proxy and the 113/117 voting economics do not define C00. The 115 cash row has neither borrowed funds nor spread-sensitive execution. |

## From bids to a decision

1. Supply a `ControlPlan` with cost profile, sessions, calendar knowledge time, optional gap limit, explicit H1-aligned funded start and S08 partition. Supply only frozen S05 quotes, clocks and watermarks. The ordered tape must fit the 4,096-delivery envelope. On duplicates retain one inert receipt. Refuse a conflicting identity, skipped event or unsupported time mapping.
2. Build UTC H1 bid candles in half-open buckets. The source-clock reference observes each hour when the first tradeable quote in a later hour arrives. The common chart requires positive watermark evidence. Compare the two bid OHLC records and member counts at publication. An unknown interval cannot be replaced by a flat bar. A scheduled break prevents catch-up while previous observed bars can remain in history.
3. For each completed hour calculate the prior and current SMA20 minus SMA50 using each window's own last close. A previous nonpositive difference followed by a strictly positive one buys. A previous nonnegative difference followed by a strictly negative one sells. Current equality abstains. Preserve exact differences even when a holding prevents entry. Distinguish the 51 closes needed for this calculation from the required **201 completed observed hours** for an account decision.
4. For each of the latest 14 hours include the prior close in the high-to-low range. If the sum of those ranges in points is `S`, native distance is `S/7`. The common distance is `ceil(S/7)`. Set the target at twice the respective distance from the actual slipped fill. A zero or invalid distance cannot open exposure.
5. Context before the funded boundary may populate histories only. It generates no funded opportunities, carried intents or transfers. The common book follows the same event cursor while flat during context. Exclude context days from reported equity. The first eligible origin is the opening at the funded boundary, based on the immediately preceding completed hour. Insufficient prehistory blocks a C00 completion. A partial H1 cannot start a common attempt. An interior partial that changes reference history blocks parity.

## One opening, two clocks

The original tick path considers the first tradeable quote of the next contiguous hour, once. It uses that quote's source time. A trade already held on the opening blocks the new attempt even when that quote exits it. The position keeps its levels across later signals, nights and scheduled closures.

The common path waits for the original hour's proof. It claims the free slot at publication. Both source and receipt must be **strictly later** than the latest supported publication time plus 2,000 ms. Expiry is the earlier of the next contiguous full hour's end and the partition entry cutoff. Equality expires. Check a delayed batch one origin at a time. Never move an older decision to another hour.

The controller remembers pre-quote occupancy at each source opening. If a stop closes a holding there before the prior bar publishes, the crossover remains blocked. When proof arrives first, the current holding blocks it directly. An attempt cannot retry after a wide spread, adverse geometry or insufficient funding. The original symmetric price check requires entry above twice the stop distance and distance above spread plus slippage. Apply it to the corresponding fractional or rounded distance. Protection and targets are fixed for the whole trade.

The source-clock comparison needs a unique source timestamp. A quote with nonzero source uncertainty cannot provide that native witness. The common chart still enforces receipt ordering, interval bounds, explicit coverage and actual finality. A missed terminal liquidation produces the S08 unresolved clock with its quantity and unknown equity. Neither account can consume a later price to certify that pair.

## Reconciliation and recovery

The [comparison](../../../src/forex_demo_lab/program23/reconciliation.py) returns full observations, decisions paired by the originating H1, attempts, fills, floors, marks, exit identities, gross, fees, financing, net changes, daily common equity and directional counts. The native lane has no influence on the common signal. A frozen [comparison test](../../../tests/program23/test_s10_comparison.py) independently replays source quotes against 019B and checks native results before accepting the four example cells.

- `scheduled` and `observed` refer to complete funded opening hours. A paired record describes the previous full bar's decision up to the exclusive partition end. An hour across a break can have a raw cross without a contiguous opportunity.
- `counts(lane, side)` counts nonzero signals in either direction or one side. Eligible excludes warmup, unavailable next hours and already expired publications. Account vetoes include opening occupancy, pause and capacity failures. An attempt is a terminal price consideration. Native code can consider one while paused. The common book may block it before any price attempt. Expiry consumes an unfilled opportunity. Counts at different stages can overlap.
- Independent checks enumerate all 100 possible lot steps, verify the largest affordable legal size, recompute opening marks and elapsed-day debits, and identify the first executable exit. They reconcile totals to cash and flat equity. The prior pre-debit mark closes each UTC day, including idle dates. A failed, unproven or unresolved path cannot produce a completed comparison.
- The [durable wrapper](../../../src/forex_demo_lab/program23/control_replay.py) reuses the S09 private Linux journal and atomic commit discipline. The header binds the plan, revision, source count and complete tape digest. It persists each context observation and binds both complete histories, opening occupancy and accounts at funded transitions. A fresh writer verifies every regenerated prefix byte. A valid older journal requires a separately retained current tip for rollback detection.
- A successful durable seal certifies completion of that invented replay. Comparison additionally requires financial reconciliation. A durable failure preserves accepted observations, the failure reason and any outstanding exposure. Keep storage private and disposable. [S09 capacity and power-loss limitations](../s09/CONTRACT.md#storage-and-failure-limits) still apply.

## Reproduce a paired trade

Run in the reviewed WSL environment from the repository root.

```bash
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from forex_demo_lab.program23.reconciliation import compare
from program23.control_tapes import fixture

for profile in ("base", "adverse"):
    result = compare(*fixture(profile=profile))
    first = result.pairs[0]
    print(profile, first.differences, first.native.mark, first.common.mark)
    print(result.daily_equity, result.counts("common"))
PY
```

The full [release checker](verify.py) verifies the committed reference first and then the four-cell ledger. No future reader or automatic trading mode is enabled.
