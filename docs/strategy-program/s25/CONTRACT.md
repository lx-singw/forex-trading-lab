# Hourly controls and the two frozen votes

[Sprint 25](README.md) · [Incumbent register](../COMPARATORS.md#twelve-incumbent-accounts) · [S02 adaptations](../s02/adaptations.csv) · [Worked reconciliation](RECONCILIATION.md)

## Evidence boundary

The [runtime](../../../src/forex_demo_lab/program23/challenger.py) takes a single synthetic plan and a bounded, ordered S05 tape. Every observation is invented. Each comparison starts with two independent USD 10,000 books. Neither supplies the other's signals, prices, account state or permissions. Each policy and cost starts over. The runtime has no file reader for prices, legacy import, terminal, order interface or strategy selector.

The [reference harness](../../../tests/program23/challenger_reference.py) extends the [S10 bindings](../../../tests/program23/native_reference.py) to 25 files from Git object `343f1a0ba6d7b2fafca901af1c6067751e9ae99a`. It checks the exact bytes before compiling selected definitions in test-only namespaces. The frozen simulator builds its own bars. No study runner, earlier result, local legacy checkout, broker feed or historical fixture provides an input. The harness tests the original decision, pricing, financing and checkpoint code on normalized events. S05 identities, independent watermarks and the synthetic partition replace the old file envelopes. No legacy development or validation split is imported.

## Decision table

[Pure readings](../../../src/forex_demo_lab/program23/challengers.py) precede admission. They retain the H1 origin, close time, contributing features, raw side, reason and 14 true ranges when available. One point is 0.00001 EURUSD. All decisions use complete bid candles. An hour with no observations during an open interval is missing evidence. A predeclared closure contributes no bar.

| Rule and reference | Exact decision | Abstention or boundary |
| --- | --- | --- |
| C01 · 008 | Previous SMA50 − SMA200 ≤ 0 then current difference > 0 buys. Reverse for a sale | A strict new direction requires 201 closes. Current equality abstains |
| C02 · 008 | Close above the highest high of the 20 preceding bars buys. Close below the lowest low sells | Exclude the signal bar. Test the previous close against its own prior 20. Repeated breaks on that side are suppressed. Minimum 22 |
| C03 · 008 | Buy on a return from below −2 to ≥ −2. Sell on a return from above +2 to ≤ +2 | Compare two overlapping 20-close population z-scores, minimum 21. Either zero deviation abstains |
| C04 · 008 | Divide absolute 20-step change by the sum of 20 absolute steps. At ≥ 7/20 select C02. At ≤ 1/5 select C03 | Minimum 22. Zero path or the open interval between thresholds abstains. Keep both branch and result |
| C05 · 028 | Take C04's trend branch only | Retain its reason on abstention. Never take reversion |
| C06 · 028 | Require a C02 break and a matching sign of SMA50 − SMA200 | Include the completed signal close in both averages. A tie or disagreement vetoes |
| C07 and C08 · 030 | Inherit the complete C05 and C06 signal streams respectively | Only the post-fill protective action changes. Compare subsequent capacity separately |
| UNANIMOUS · 115 | All three members take the same nonzero side | Two plus one abstention fails |
| AGREE2 · 115 | At least two on one side with zero opposition | An opposing third member vetoes the majority |

Each z comparison uses `D = 20 × last − sum` and `V = 20 × sum of squares − sum²` over its window. For positive V the signed square `D × abs(D) / V` is monotone in z and the boundaries are exactly −4 and +4. No square root or tolerance controls admission. C05–C08 and both votes use 201 bars even as pure decisions. Every funded account additionally requires 201 observed hours, including the shorter rules. Pre-funding bars cannot queue an order.

Both votes inspect C00, C05 and C06 in that order on the same prefix. C00 is [S10's 20/50 crossover](../s10/CONTRACT.md). The vote stores every member's evidence and supporters. Conflict takes priority over insufficient agreement. A passing vote receives one allocation and the widest distance among supporting members. An abstaining vote carries zero distance and no supporters. The [tests](../../../tests/program23/test_s25_signals.py) separate the 27 possible sign triples per rule from reachable chart examples. They include unequal distances and a wider abstaining member.

## Timing and funding

| Property | Native C01–C08 | Native votes | Common account |
| --- | --- | --- | --- |
| Clock and bars | Source milliseconds, 008/028/030 over 019B | 113 receipt milliseconds through 114 and 115 | Source H1, S06 publication proof on receipt |
| First attempt | First executable quote of next contiguous hour | Same on receipt clock | First tradeable observation strictly beyond publication + 2,000 ms on both clocks |
| Base and adverse spread | Observed once | Observed in base, at least 12 points in adverse | Observed once |
| Leverage | 10 to 1 | 30 to 1 | 10 to 1 |
| Base debit per lot, buy / sale | 3 / 1.5 | 3 / 1.5 | 3 / 1.5 |
| Adverse debit per lot, buy / sale | 6 / 3 | 4.5 / 2.25 | 6 / 3 |
| Distance | Sum of 14 true ranges divided by seven | Widest supporting native distance | Ceiling of the selected distance before sizing |
| Open equity | Executable side, opening fee paid, prospective exit costs excluded | Same | Executable liquidation after exit slip and closing fee |
| Terminal close | Final observed tick | Final observed tick | First eligible liquidation quote after stop and target tests. Missing settlement retains a liability |

The voting clock requires exact timestamps, age 0 through 2,000 ms, the archived time range and unchanged prices on repeated source time. The original quote remains available separately from the effective native quote. An unsupported receipt bucket blocks the comparison. [Reconciliation](../../../src/forex_demo_lab/program23/challenger_review.py) aggregates the native hours again from original observations, including those preceding a closure. Each reading must agree with its own clock. A late close can legitimately produce different members and different opportunities across clocks.

True range is the larger of high and previous close minus the smaller of low and previous close. It includes a gap. One hour permits one attempt. The next H1 boundary, partition cutoff or closure expires the claim. A busy opening stays blocked even if that quote closes the previous trade. There is no retry after rejection, no weekend catch-up and no educator session mask. A later raw decision cannot replace a held trade.

Ask plus slip buys, bid less slip sells. Reject spread above 15 points, distance ≤ spread plus slip, or entry ≤ twice distance. Base slip is two points per market fill and commission USD 7 per lot round trip. Adverse uses five and USD 10. Costs are charged in halves. A target fills at exactly twice initial distance from entry. A stop or liquidation uses executable bid on a buy and ask on a sale, then adverse slip. A gap can exceed planned loss. Day references precede debits. Wednesday accrues three units at the following UTC midnight. Saturday and Sunday accrue zero.

Each flat account risks at most 0.25% of equity on its planned calculation, capped at 100 steps of 0.01 lot subject to deposit plus opening fee. Common sizing also caps the budget at the remaining distance to 99% of the daily reference. The 1% pause latches through the risk day. The native comparison retains the archived explicit USD 0.000000001 pause allowance. [S07](../s07/CONTRACT.md) governs common funding and [S08](../s08/CONTRACT.md) governs executable ordering.

## One amendment per position

For C07 and C08, settle the original stop, target or forced exit first. Only a surviving trade on an executable quote may change protection. Let `s` be +1 for a buy or −1 for a sale, `p` the liquidation side, `e` the actual entry, `L` lots, `u` exit slip, `c` round-trip commission per lot and `A` cumulative positive carry debits since that entry.

1. Preserve gross `R = abs(e − original stop) × L` and the original target.
2. Evaluate `net = (s × (p − e) − u − c) × L − A`. Wait while twice net is less than R.
3. At the first qualifying quote use offset `u + c + A / L`. The common account rounds this up to a whole point. Native keeps the fraction. Use the tighter of current protection and `e + s × offset`.
4. Require a positive stop strictly behind the executable price and before the target. Replace the residual book and active ticket together. Retain original size, margin, target and cash flows. Recheck the S09 transition.
5. The change takes effect on a later sequence. Common execution also requires a source lower bound at or after activation receipt. Further financing never causes a second amendment.

The [independent audit](../../../src/forex_demo_lab/program23/challenger_review.py) enumerates legal lot steps, reconstructs first contact, derives carry from UTC dates and rebuilds the first eligible adjustment from the trade's cash flows. Missing, duplicated, premature or repriced changes fail reconciliation. It checks first executable attempts, full exits and both ending books. Reports separate raw, eligible, veto, attempt, expiry, entry and exit counts by side. A scheduled hour without sufficient evidence cannot become a flat result.

## Recovery

[Replay](../../../src/forex_demo_lab/program23/challenger_replay.py) binds the revision, exact plan, complete input digest and ordered delivery evidence to the S09/S10 journal. Future data is a storage identity only. The strategy sees the accepted prefix. Fingerprints include raw and received histories, opening occupancy, native protection state and entry carry baselines. Reopening recomputes the prefix before accepting a suffix. The [restart tests](../../../tests/program23/test_s25_replay.py) cover a pending two-vote sale, a revised stop, duplicate delivery, incompatible evidence and a missing settlement. A rejected or unsettled run cannot produce a completed comparison.
