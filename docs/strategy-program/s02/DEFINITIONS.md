# P23-G0.1 · Common comparison definitions

[Sprint disposition](README.md) · [Account ledger](adaptations.csv) · [Order of events](PRIORITY.md) · [ICT/H08](H08.md) · [S01 inventory](../s01/README.md)

These are the definitions for the **offline build**. Each common account has the version key `P23-G0.1/<canonical ID>`. A cell also includes the trial, input revision, cost and partition. Native checks keep their original IDs and never supply a common result.

## Source authority

1. Preserve [lab restrictions](../../../AGENTS.md), [parked work](../PARKED.md) and [access limits](../s01/ACCESS.md). No test here opens a price file.
2. Bind [S01](https://github.com/lx-singw/forex-trading-lab/tree/a3c7b41c0f652fd8722a68990abaa19d7e0f5de2/docs/strategy-program/s01) and its [138 source fingerprints](../s01/sources.sha256) at revision `77e7d6a7fde1f77d762700aa872e0bbdb05fd335`. The [chapter register](../s01/participants.csv) and [control register](../s01/controls.csv) identify the actual sources. No instruction in this overlay changes an archived definition or result.
3. This overlay settles the differences listed below. Otherwise each original chapter governs its trigger, anchors, rounding and explicit exceptions. Inherit the collection's chart rules, clocks, execution and exact inequalities. A matched variant changes only its specified contrast and the downstream consequences. Worked illustrations and verification assertions test the rules. They cannot create a second attempt.
4. Preserve all 356 numbered source obligations and the original budgets as separate contracts. Reproduce native behavior before evaluating a common adaptation. Trace the first difference through quantity, capacity, cash and the next opportunity. A new conflict reopens G0 for affected decisions. Never resolve it using outcomes.

## S01-01 · Freeze the UTC reference before financing

**Decision.** Use the last supported pre-charge executable equity for every common account. This counts the financing debit toward the new UTC day's available loss room and is consistent with [ComLucro](../../comlucro/EXECUTION.md), [JeaFx](../../jeafx/EXECUTION.md), [Inter Equity](../../inter-equity/EXECUTION.md) and [Mayne](../../trader-mayne/EXECUTION.md). [ICT](../../ict/EXECUTION.md) defines a post-charge reference. Preserve that for native parity. The override covers ICT-A through H and their four matches. An ICT setup has no overnight permission under either convention.

| Boundary step | Required transition |
| --- | --- |
| First funded instant | Flat, USD 10,000, reference D = 10,000, no inherited risk, no back charge |
| Before a quote at 00:00 UTC | Apply due expirations. For each elapsed midnight in order use the last valid liquidation mark adjusted for all earlier booked flows. A scheduled closure carries this mark. A hole in required evidence blocks the account |
| Open the new risk day | Save that mark as D before the new financing and any reopening price. Clear the old pause once for the new date only on complete state. Preserve open exposure and protection |
| Settle the elapsed weekday | Charge the lots still open immediately before the boundary. Wednesday triples, Saturday and Sunday are zero. Book once per account, date and position. Reserve the updated day and financing cursor in the same recoverable transition |
| Revalue | Test the pause after the charge and at each later executable mark, fill or cost. Apply protection on the boundary quote before new risk. An exit on that quote cannot avoid carry. A new fill on it owes no charge for the elapsed day |
| Restart or redelivery | Reconcile the boundary, charge, reference, cursor and pause atomically. Apply an unprocessed boundary once. Replaying a completed one cannot reset a latched pause, lose protection or repeat a fee. Unknown state blocks new risk |

Executable equity W includes settled cash and open liquidation value using exit-side quotes, adverse exit slippage and unpaid exit fees. Do not book a hypothetical fee twice. At **W ≤ 0.99D** latch the daily pause, retire unfilled risk, keep active protection and prohibit fresh exposure until a valid next day. A recovery does not clear the latch. With an open position, mark the loss and keep managing the position. A pause alone never forces a position out.

### Numerical witnesses

| ID | Invented condition | Expected result |
| --- | --- | --- |
| R01 | Prior W = 10,000. Inject a USD 10 debit and then mark 9,895 | Common threshold 9,900 pauses. Native ICT comparator threshold 9,890.10 would not. The debit is a unit test input outside the per-lot assumptions |
| R02 | A base overnight comparator holds 0.21 lot long over Wednesday. Prior W = 10,000 | Charge 3 × 3 × 0.21 = 1.89 at Thursday 00:00. D remains 10,000, W becomes 9,998.11. A later mark of 9,899 pauses. Post-charge threshold 9,898.1289 would miss it |
| R03 | Base long with one ComLucro half of 0.11 lot left on Wednesday | Charge 0.99, or 1.98 adverse. An exit at the next opening cannot erase the charge. A redelivery cannot double it |
| R04 | Flat, D = 10,000 and W = 9,906, then 9,901, then 9,900. Ordinary loss USD 180 per lot | Allow 0.03, then skip below the minimum, then latch. Recovery to 10,010 that day allows zero new risk. A proven next day with D = 10,010 and no charge restores USD 25.025 planned room |
| R05 | Base short 0.10 lot, prior W 10,000 on Friday, no price change through the weekend | Saturday D = 10,000 and charge 0.15 for Friday. Sunday and Monday D = 9,999.85 with zero weekend charge. A reopening loss counts against the applicable new reference. Preserve each boundary through restart |
| R06 | A valid ICT day closes flat | No carry, same D for both conventions. An unresolved 16:00 close cannot become an overnight financing example |

### Two clocks for reporting

Risk-day dates run from UTC midnight inclusive to the next midnight exclusive. A fee booked at midnight belongs to the new date. Daily observations use the common scheduled UTC trading dates. Mark immediately before the following midnight, or at the declared final settlement for the last date. Difference from the previous scored mark, using starting capital for the first. A scheduled non-scored closure's flows enter the next supported change once, even if a risk-day reset occurred during the closure. No padding of unsupported days. The sum of all contributions must equal terminal settled return. A missing terminal mark blocks certification.

## Reading the adaptation ledger

Each of the 52 IDs has one [row](adaptations.csv). `source_day` describes the educator draft, or `native` where the older control needs its own reference trace. `common_day` is the program convention. `waiting_attempt` applies only after expiries, existing obligations, price vetoes and loss checks. See [S01-02 priority](PRIORITY.md). `parent` points from a matched control to the candidate it tests. A candidate can also be its own comparison opponent's parent, as with ICT-A and H.

| Rule | What survives | Program treatment |
| --- | --- | --- |
| common | Native setup, geometry, price basis, deadlines, target, management, competition and expiry | Independent flat-started accounts, one commitment, [003 economics](../ENGINEERING.md#4-execution-and-funding-contract), common information delay, support for both quote sides, pause, gap loss, in-partition settlement and executable equity |
| day | ICT daily direction, New York clock and mandatory flat close | Pre-charge reference above. Keep the post-charge trace as an audit comparison |
| H08 | Raw peer filter, no second daily origin, same EURUSD order on equal states | [Separate the capacity injection from the reachable two-day test](H08.md). No new strategy or trial slot |
| match | IE-S, TM-B50, TM-E0, ICT-A0, ICT-B50-ICT, ICT-C+1h and ICT-G-return | Apply exactly the [seven specified contrasts](../STRATEGIES.md#seven-additional-controls-to-deliver-with-their-parents), including G-return's permitted near-edge recovery. Never inherit the parent's funded veto |
| hour | H1 bid, 201 completed hours minimum, native indicator and abstention rules | Replace immediate opening with the first eligible fresh quote after publication and processing, in the next contiguous H1. Busy at opening consumes that attempt even if freed there. Preserve overnight exposure. Apply common sizing, leverage, costs, liquidation marks and pause |
| grid | Twice simple 14-bar true-range mean and twice-risk target | Convert the initial positive distance to integer points once as below. Record native and common values |
| amend | C07 follows C05 and C08 follows C06, one adjustment at executable net ≥ 0.5 original gross R | Apply the rounded protective level below only from the next sequence. Preserve entry R and target |
| votes | C00, C05 and C06 on identical completed history | UNANIMOUS requires three matching nonzero votes. AGREE2 requires at least two and no opposition. One budget at widest supporting distance. Replace the native 115 funding and timing conventions, including leverage and spread assumptions, with common terms |
| cash | Zero interest, zero turnover | Same dates and initial equity. Trade ratios undefined. No synthetic trades |
| defer | Ten conditional definitions, including five Tori rows | Withhold from this core release. S26 must establish separate parity and compatibility before any extension. No legacy edits, fallback rows or substitution |

### Price, risk and quantity

Freeze the [base](../../../config/tick-pilot-003.json) and [adverse](../../../config/tick-pilot-003-adverse.json) profiles as research assumptions. One EURUSD point equals 0.00001 and USD 1 per lot. Ten points make a pip. Admission spread ≤ 15 points. Market and stop slip u = 2 or 5 points. Commission c = USD 7 or 10 per round-turn lot, half per filled side. Ordinary weekday long/short charges per lot are 3/1.5 or 6/3 USD respectively. Spread enters through the two prices once. A stop can execute beyond its trigger and planned risk. Exit protection is never blocked by an entry spread test.

- **Distances** d and g are positive executable entry-to-stop and entry-to-objective distances in points after entry price conversion. `ge2` and `ge3` require g ≥ 2d and g ≥ 3d respectively. `gt2` requires g > 2d. Use the actual objective. `fixed2` sets g = 2d. A gross R in dollars is d × initial lots on this grid. Keep net P&L and planned loss separate.
- **Budget** for a flat unpaused account is `max(0, min(0.0025W, W − 0.99D))` USD. Ordinary loss per lot is `d + u + c` USD. Entry slip already enters d. Divide budget by loss per lot and cap at one lot and available USD divided by `100000 × entry / 10 + c/2`. Apply tighter verified constraints. Floor to 0.01 lots and reject below minimum. `split` requires even steps, half at 2R and half at T with the original stop. Do not re-size a committed fill away. No increasing risk to recover losses.
- **Execution** follows the [shared account contract](../ENGINEERING.md). Keep CL buy limits at chart price plus frozen spread. Other educator buy limits use the chart level. Preserve each short-side translation. Exact limit fills on a later executable quote, immediate protection and capped target proceeds. `full` exits in one quantity. `NY16` and `London16` add local liquidation from 16:00 inclusive until 16:15 exclusive. No valid closing quote leaves an unresolved liability.

### Hourly grid decisions

Keep the original fractional thresholds in the separate [native comparison](../../comlucro/BENCHMARKS.md). To represent executable prices on the common grid, round a positive stop distance **up** so protection is never closer than the requested distance. For true ranges in points including prior-close gaps, d = ceiling(sum of 14 ranges / 7). Compute the target from that d. A sum of 700 yields 100 and 200 points. A sum of 701 yields 101 and 202. A nonpositive distance is inadmissible. Apply the grid before sizing. Record changed targets, size, exposures and outcomes as adaptations.

For [C07 and C08](../../EXIT-EXPERIMENT-030-PROTOCOL.md), evaluate the threshold after prior fills on the still-open position. Include executable exit slip, all commission and signed accrued financing. The required offset toward profit in points is `ceil(u + c − signed financing USD / lots)`. Add it to entry for a buy, subtract it for a sale. A base short after a single normal night has an offset of ceil(2 + 7 + 1.5) = 11 points. Keep the tighter of the old and proposed protection. Require a valid positive level strictly behind the executable quote and before the target. An impossible amendment blocks parity. A later fee never moves it again. A later gap can still lose money.

## Hypothesis and unit freeze

The [57 original IDs](../s01/questions.csv) are final for this version. For each `X>Y` the alternative is a positive mean of **X minus Y** in validation, adverse costs only. Each daily contribution is `10,000 × daily change in executable USD equity / initial USD 10,000` basis points. One dollar equals one basis point here. Keep idle dates and compare on the same supported calendar. Daily returns are additive against fixed funding. Drawdown uses all events and the running positive equity peak, expressed as a fraction. One completed parent trade includes all its exits.

Use [the joint analysis design](../EVALUATION.md) unchanged. There are 46 comparisons against CASH and adapted C00 plus eleven incremental contrasts. One Holm family of 57 at 5%, including untestable slots at one for bookkeeping. Do not select among the descriptive 253 candidate pairs, 276 candidate-to-core comparisons, or conditional 230 comparisons for a confirmatory claim. Core budget is 42 × two costs × two partitions = 168 cells. The conditional ceiling of 208 confers no extra permission. No portfolio, performance estimate or historical authorization follows from the definition pass.
