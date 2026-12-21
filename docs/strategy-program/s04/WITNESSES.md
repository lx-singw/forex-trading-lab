# Reading the invented scenarios

[Sprint 04](README.md) · [Timing inputs](../../../tests/program23/timing.py) · [Money inputs](../../../tests/program23/ledgers.py) · [Comparison harness](../../../tests/program23/harness.py) · [Common rules](../s02/DEFINITIONS.md)

## What is being tested

Each fixture supplies an initial state, a short ordered tape and the expected actions at each delivery. The authors wrote the expected values directly from the [source rules](../STRATEGIES.md), [priority decisions](../s02/PRIORITY.md) and hand calculations before any simulator existed. A later engine must receive **only the declared inputs**. Match its independent output to the expected rows with `compare`. Only send it one known prefix at a time when testing causality.

The [timing suite](../../../tests/program23/timing.py) uses local identities, integer milliseconds, explicit source and receipt times and an origin stated for each trace. Delivery offset counts duplicates. The [accounting suite](../../../tests/program23/ledgers.py) injects the first admissible decision with sufficient prior evidence, a single account funded at USD 10,000 and no existing exposure. The displayed execution slices omit irrelevant intervening events. Their inputs already contain the translated stop and targets. They cannot prove trigger reachability, session coverage or calendar reconstruction.

All accounting quotes are EURUSD integer points above 1.10000, so 1095 means 1.11095. A volume step is 0.01 lot. Quote time is both source and receipt in these zero-uncertainty examples. Wednesday slices use 23:59:50 UTC as time zero to exercise midnight. ICT-A starts at 08:50:04 New York. Tapes are independent. Even the two examples of the same Mayne gap start from separate funding.

## How to read a posting

- `actions` is the event order, including consumed rival origins and immediate protection. `Fill(kind, price, steps)` records one entry or exit. Multiple fills can share one input. In a jump through a limit and stop the order is entry, protection, exit. A row is the account state after the whole delivery.
- `reserved` counts pending steps and `held` counts remaining open steps. `gross` is signed realized USD on this event. `fees` and `carry` are positive debits for this event. Cash changes by gross less both debits. Use full precision. A later cash exit replaces the open mark.
- `equity` includes the remaining position valued for immediate liquidation, with slipped bid for a long or slipped ask for a short, and the unpaid exit fee. `reference` is the last supported value before the UTC debit. `paused` persists through recovery until a valid reset. A missing required close leaves an outstanding quantity and unknown equity. The last available cash balance cannot settle that liability.
- `audit` recalculates the supplied postings using executable sides, order terms, separate fees, position size and charges. It enumerates legal quantities from largest to smallest to check the risk and deposit ceilings. It does not infer unrelated action labels or invent a signal. `compare` checks the full ordered trace including labels, counts, exact types and values. The [tests](../../../tests/program23/test_witnesses.py) inject incorrect inputs and postings without modifying the frozen fixtures.

## Worked ledger · split-carry

The [ComLucro example](../../comlucro/EXECUTION.md) has chart entry 1085, frozen spread 10 and executable limit 1095. Its stop is 999, hence 96 points of gross distance. Base ordinary loss per lot is 96 + 2 + 7 = 105 USD. A USD 25 allowance fits 23 whole steps before the split restriction, which permits 22. The deposit is 2,444.09 plus 0.77 opening fee. The remaining allowance cannot fund a second commitment.

| Event | Actions in order | Pending / open steps | Gross | Fee | Carry | Cash | Equity | Daily reference |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1140 / 1150 | Reserve | 22 / 0 | 0 | 0 | 0 | 10000 | 10000 | 10000 |
| 1085 / 1095 | Buy 22 at 1095, protect at 999 | 0 / 22 | 0 | 0.770 | 0 | 9999.230 | 9995.82 | 10000 |
| 1287 / 1297 | Sell 11 at first target | 0 / 11 | 21.12 | 0.385 | 0 | 10019.965 | 10040.48 | 10000 |
| Thursday 00:00 UTC | Freeze reference, debit Wednesday | 0 / 11 | 0 | 0 | 0.99 | 10018.975 | 10039.49 | 10040.48 |
| Restore | Retain remainder, protection and debit | 0 / 11 | 0 | 0 | 0 | 10018.975 | 10039.49 | 10040.48 |
| 999 / 1009 | Stop remaining 11 at 997 | 0 / 0 | −10.78 | 0.385 | 0 | 10007.81 | 10007.81 | 10040.48 |

The first target leaves 0.11 lot. Its mark adds (1287 − 2 − 1095) × 0.11 less 0.385 to cash. The triple charge is 3 × 3 × 0.11 = 0.99. Net change reconciles independently as 21.12 − 10.78 − 1.54 − 0.99 = **7.81**. The adverse path uses five points of slip, USD 10 commission and 1.98 financing on the remainder. It ends at 10005.83.

## Expected outcomes for the 22 accounting paths

Balances are invented USD checks. The files give every intermediate booking.

| Scenario names in ledger order | Expected outcome | Failure exposed |
| --- | --- | --- |
| `high-before-fill`, `fill-before-high` | 9976.90 and 10008.80 | Identical bid and ask OHLC. Only the second order of events realizes a partial profit before the stop |
| `both-capped` | 10058.63 | A jump to bid 1500 pays 11 steps at 1287 and 11 at 1450. Reject a reported 10058.64 at step 3 even when the other fields agree |
| `split-carry`, `split-carry-adverse` | 10007.81 and 10005.83 | The residual pays carry once and retains its original stop |
| `busy` | 10008.80 | Rival b finds a reservation, c meets a partial exit and d arrives at release. All three are blocked |
| `short-widen`, `short-widen-adverse` | 9976.90 and 9975.58 | Unchanged bid, ask widens to 1411. Cover at 1413 or 1416 |
| `bid-only`, `visit-to-target` | 10000 and 10112.86 | [JeaFx](../../jeafx/EXECUTION.md) first visit leaves without filling or stays until ask qualifies. A later visit cannot repair a miss |
| `through-stop`, `through-stop-adverse` | 9958.42 and 9959.05 | The 900 / 915 quote buys at 1080 then stops at 898 or 895. Adverse size is smaller. Actual loss exceeds ordinary planned risk |
| `market-wednesday` | 9973.33 | [Inter Equity](../../inter-equity/EXECUTION.md) buy at 1108, 21 steps, 1.89 carry then 997 stop. No carry duplication on restore |
| `market-sale`, `market-sale-adverse` | 10101.85 and 10091.01 | Entry prices 1502 and 1499 yield 21 and 19 steps. Cap both covers at 1010 |
| `gap-pause` | 9891.43, paused | A large gap stops at 598. Preserve the pause on restart and reject another origin |
| `missing-settlement` | 22 steps outstanding | No closing quote, cash 9999.23, final equity unknown |
| `breaker-gap`, `midpoint-gap` | 9965.03 and 9961.07 | [Mayne B and D](../../trader-mayne/EXECUTION.md) have different active limits and sizes. The same widened quote leads to the same 1198 stop price |
| `stop-before-clock`, `clock-exit`, `no-clock-exit` | 9976.20, 10007.14 or 14 steps outstanding | [ICT](../../ict/EXECUTION.md) protection takes priority at 16:00. Otherwise settle at the slipped bid. At 16:15 an unresolved position stays visible |

## Timing and mutation checks

| Witness group | What the expected traces distinguish |
| --- | --- |
| Identity and ordering | Exact replay is inert. Two different updates in the same millisecond survive. Changed payload, missing sequence or receipt inversion halts the path |
| Readiness and expiry | Both clocks must clear two seconds. A strict cutoff blocks an equal-time fill. Spread 15 passes and 16 consumes the attempt. No runner-up promotion |
| Finality | The CL parent publishes before a waiting attempt. IE can act on a previously established trigger before publication. The crossing quote cannot supply its own missing prerequisite |
| Pivot | Two tapes agree through the boundary and diverge only when the last right neighbor becomes final. A tie prevents the strict pivot |
| Paired evidence | Timely divergence retains the original ICT-A order. A peer tie declines H, late finality misses it and missing, stale, shifted or unordered evidence leaves it unknown. A future peer change cannot alter an earlier decision |

The S04 tests inspect these expected traces, accounting identities and failure detection. Future S05–09 runs must supply **independent observed output** for comparison. A restore marker expresses an expectation. It does not exercise a disk checkpoint or a process crash. S09 must interrupt the actual implementation before and after each critical transition, including intermediate actions on a single quote.
