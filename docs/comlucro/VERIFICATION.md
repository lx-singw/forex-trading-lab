# Review and acceptance cases

[Research guide](README.md) · [Definitions](RULES.md) · [Execution](EXECUTION.md) · [Study](STUDY.md)

This is a **future test catalogue**. The numerical examples are invented for manual checking. There is no software pass, live account check or empirical result here. A future report should identify the fixture, expected event, observed event and first divergence for each case. If the expectation itself changes, preserve the old one and the reason.

## A parent chart to work through by hand

This excerpt comes after the common warm-up on an invented uninterrupted trading week. Each entry is a bid in 0.00001 increments above 1.10000. H4 bar 14 ends at 08:00 UTC on the example day. The next several bars are unknown at that point.

| H4 index | Open | High | Low | Close | Event to check |
| --- | ---: | ---: | ---: | ---: | --- |
| 0 | 950 | 990 | 890 | 920 | Left history |
| 1 | 920 | 965 | 820 | 845 | Left history |
| 2 | 845 | 905 | 790 | 870 | Low 1, still provisional |
| 3 | 870 | 1030 | 840 | 990 | One later bar |
| 4 | 990 | 1130 | 945 | 1090 | Low 1 confirmed |
| 5 | 1090 | 1190 | 1020 | 1140 | High 1 forming |
| 6 | 1140 | 1160 | 1010 | 1040 | Pullback |
| 7 | 1040 | 1080 | 910 | 950 | High 1 confirmed |
| 8 | 950 | 1010 | 850 | 905 | Low 2 forming |
| 9 | 905 | 970 | 890 | 960 | First candle of candidate gap |
| 10 | 960 | 1270 | 950 | 1240 | Low 2 confirmed and close above 1190 |
| 11 | 1240 | 1330 | 1050 | 1300 | Gap [970, 1050] becomes observable |
| 12 | 1300 | 1450 | 1240 | 1380 | High 2 forming. Its low overlaps bar 10. |
| 13 | 1380 | 1410 | 1160 | 1175 | No parent confirmation yet |
| 14 | 1175 | 1200 | 1060 | 1080 | Confirm high 2 at publication, assuming finality |

Walk forward. Pivots 790, 1190, 850, 1450 alternate correctly. The close at 1240 supplies the BOS. The two bars after 1450 prove the local high only when bar 14 publishes. No bid after bar 11 has returned to the gap. A/B can now watch for the first eligible visit. The M15 examples supply their own previously confirmed child pivots. Never infer them from this H4 table.

Change bar 14's low to **1050**. That touches the gap before a trade could be armed. Change its high instead to **1450**. The tie removes the strict pivot. Change only later bars. Neither the original receipt nor any earlier decision may change. For an independent bearish check, mirror the bids with `2400 − level` and exchange high with low. The results must reverse direction with the same availability times. Bid/ask fill sides still need their own tests.

## Signal and chronology checks

| ID | Perturbation or case | Required observation |
| --- | --- | --- |
| S01 | Reveal a pivot one bar at a time, then change the second right neighbor | No signal at the center. Confirmation only after both neighbors become final. |
| S02 | Equal high, equal low, dual-extreme outside candle, unordered last four pivots | Reject the affected pivot or trend. Preserve the diagnostic reason. |
| S03 | Rising pivots but no close above high 1, or close exactly on it | No upward BOS. A wick is insufficient. Mirror for sells. |
| S04 | Newer gap spent, older gap fresh, wick exactly on edge, one-tick separation, doji middle | Never fall back to the older gap. Test every equality boundary. |
| S05 | Empty hour inside the decision window versus scheduled weekend | Unexplained gap fails admission. Closure cancels unfilled work. No cross-break candle patterns. |
| S06 | Child starts before parent publication, or quote at parent end both finalizes it and touches the area | Disallow retroactive contact. Record a spent opportunity where applicable. |
| S07 | K or J only confirmed by t or by a delayed preceding publication after t starts | The late pivot cannot define the test. Check prior integrity through the start of t. |
| S08 | CHoCH wick, equal close, same-bar close, later close on bars 1, 8 or 9 | Wick and equality do not confirm. Same-bar break retires. Bars 1 and 8 qualify if still valid. Bar 9 is late. |
| S09 | New parent close invalidates P while a child confirms | Existing obligations are settled in receipt order. At tied publications, parent invalidation blocks the new attempt. |
| S10 | Replace or remove every observation after a decision | The earlier states, keys, reasons, levels, orders and marks remain byte-identical under the same format. |
| S11 | Quote just before, at and after a bar boundary, including same milliseconds with distinct sequence | Assign each event exactly once, aggregate independently and reconcile all four timeframes. |
| S12 | Insufficient warm-up in only one timeframe or comparator | Common scoring cannot silently start at different times. No warm-up trade can reach funding. |

## Strategy-specific checks

In this table A01 through C04 are case numbers for ComLucro. The C cases below exercise the sweep model. The [hourly benchmarks](BENCHMARKS.md) have separate identifiers.

| ID | Input | Expected result |
| --- | --- | --- |
| A01 | [A long and mirrored short](strategies/A.md) | Long limit, stop, first and final exits 1095, 999, 1287, 1450. Short 1315, 1411, 1123, 960. |
| A02 | Directional gap but no opposing candle, block displaced into the gap, stale block or stale gap | No fill. Record the correct failed check. B remains ineligible. |
| A03 | Multiple opposing candles including a doji, or a touch on the third candle | Latest opposite candle before the middle bar wins. A touch from the third candle invalidates it. |
| A04 | First visit without sweep but otherwise valid, second visit after failed first one | First can qualify, second cannot create a fresh intent. |
| B01 | [B long and mirrored short](strategies/B.md) | Raw levels 1059.6 and 1340.4. Executable limits 1069 and 1341. Stops 999 and 1411. First exits 1209 and 1201. |
| B02 | Third low 1085, then 1086 in separate versions of the worked example | First has no gap, second has one. The latter cannot route to B. |
| B03 | Increase V after c, complete a new gap after c, reach V only before U, or hit the rounded entry within c after V | Later data cannot redraw the decision. Reject unusable extreme order and spent levels. |
| B04 | One- or two-bar reversal leg, zero distance, rounded price outside band | Short leg is flagged. Invalid distance or band rejects. Never round into a favorable fill. |
| C01 | [C long and mirrored short](strategies/C.md) | Limits 1100 and 1310. Stops 999 and 1411. First exits 1302 and 1108. Final exits 1450 and 960. |
| C02 | Touch J exactly, excursion closes on J, intact reclaim, both sides swept | No sweep on touch. Closing on J consumes the level. Reclaim can qualify. Double sweep retires. |
| C03 | Sweep before confirmation of J, after CHoCH, or while price also crosses K on the closing bid | No valid ordered sequence. A later pivot cannot license an earlier trade. |
| C04 | Close back beyond J before c, wick only, gap missing, later gap after c | Close invalidates, wick may extend U, missing gap retires. Never use B on M5. |

## Prices, accounting and restart checks

| ID | Stress | What must reconcile |
| --- | --- | --- |
| E01 | First attempt at 1.5 versus 1.6 pips, later spread recovery | Accept the cap exactly if all else passes. Reject the excess once. No retry. |
| E02 | Buy limit touched on bid alone, sell touched on ask alone, exact touches and one-tick crossings | Only the executable side can fill. Keep activation and fill on distinct events. |
| E03 | Quote arrives during two-second delay, exactly at readiness, after expiry, or at the exact fourth close | No stale fill. Both source and receipt must clear readiness. The deadline wins equality. |
| E04 | Jump through limit and stop on the same quote or widen the spread after activation | Never filter out a committed loser. Fill then stop on the observed exit side with slip. |
| E05 | Gap over both targets, target overshoot, two identical OHLC paths in opposite orders | Book distinct exit legs at their limits. No invented equity peak. Different ordered paths may differ. |
| E06 | Position below 0.02, raw 0.239, volume limit, insufficient margin or dwindling daily room | Correct skip or floor. A split of 0.22 is 0.11 plus 0.11. No increase to meet a minimum. |
| E07 | [A cash examples](EXECUTION.md#cash-check-using-as-example), repeated with adverse costs and shorts | Reconcile gross P&L, opening fee, remaining fees, financing, cash and equity separately. |
| E08 | $10,000 daily reference, mark 9900 then recover to 9960, restart, next UTC midnight | Equality latches immediately. Recovery and restart do not clear it. Existing protection continues. |
| E09 | Partial before or after Wednesday rollover, weekend reopen with a gap | Charge only remaining lots for each due day once. Preserve pre-gap reference and any excess loss. |
| E10 | Two simultaneous signals, duplicate receipt, competing parent, half-exit while another signal arrives | One slot including pending and partial exposure. No new order on the release event. |
| E11 | Crash before and after activation, fill, first partial, expiry, financing, pause and final exit | Restored replay equals uninterrupted replay at every subsequent event. No repeated effects. |
| E12 | Corrupt state, incompatible rule or source version, duplicate key with conflicting payload, clock reversal | Fail closed, retain the fault, never silently start a flat replacement account. |
| E13 | Session closure, inability to liquidate inside partition, unresolved margin or missing closing side | Keep liabilities visible. No synthetic flat ending, omitted loser or use of the next partition. |

## Comparing and auditing the study

| ID | Required evidence |
| --- | --- |
| V01 | Reproduce each existing control's direction, abstentions and exits on compatible invented cases. Document every expected difference for timing, daily risk room, cost version or mark. |
| V02 | Independent accounting reconstructs every ledger event and the complete equity curve from raw quote identities, fills, fees and financing, without relying on the engine's own summary. |
| V03 | One row per planned cell, with the same funded dates and input fingerprints. Failed, skipped, flat and losing cells cannot disappear. The primary matrix reconciles to 60. |
| V04 | Count all parent keys before risk filtering. Reconcile H4 keys to A, B or neither. C's excursion count includes failed reclaims. Validate the identity from activation to fill, cancellation or expiry. |
| V05 | Attempt overlapping warm-up, excluded periods, hidden future feature, altered validation hash or late change of a parameter. Refuse before performance and preserve the trial record. |
| V06 | For a known constant cash path, return and drawdown are zero, trade measures undefined. Supply identical aligned paths, a single outlier winner, missing days and permuted account order to test the paired analysis and its limitations. |
| V07 | Repeat with the same approved inputs and pinned environment. Hash normalized ledgers and compare with an independent event-by-event trace. A matching terminal balance alone is insufficient. |

## Separate safety boundary

No EA or broker route is needed for any of the above. Future execution work also needs independent tests with actual account-type responses, account changes between decision and submission, disconnection, rejection, partial and ambiguous acknowledgements, restart reconciliation, duplicate prevention, broker stop constraints and failure to install protection. Real, contest and unknown modes must reject, even with a demo-looking server name. Automation starts disabled. Market-data readers must record no identifiers, call no order functions and change no terminal settings. Software acceptance never authorizes orders.
