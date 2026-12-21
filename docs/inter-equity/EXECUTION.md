# From the first crossing to settled cash

[Guide](README.md) · [Signal definitions](RULES.md) · [Worked prices](WALKTHROUGH.md) · [Proposed checks](VERIFICATION.md)

**Paper specification only.** The most consequential execution choice is what to do with a brief breach that disappears before a decision can reach the market. The model below counts a miss. It never awards the prior low to a buyer or high to a seller after the fact.

## 1. What is fixed and what the lessons leave open

Marco discusses entering as the high is taken, protecting the position beyond a larger extreme and using opposing objectives in the [first Chart Fanatics interview](https://www.youtube.com/watch?v=DAnXM7C16h0&t=2793s). Around [32:24](https://www.youtube.com/watch?v=DAnXM7C16h0&t=1944s) and [47:09](https://www.youtube.com/watch?v=DAnXM7C16h0&t=2829s) he discusses moving protection and taking part of a position off at an intermediate objective. The [team's NQ example](https://www.youtube.com/watch?v=aKoGbAe-xTE&t=398s) offers management alternatives. The public descriptions do not identify a unique sequence applicable to every market.

For S, A, B and C, propose **one market attempt, one fixed protective stop, one full exit at the original objective**. No automatic break-even, partial, adding, averaging, reversal, discretionary exit, time-of-day profit capture or new position to recover a loss. Entry deadlines govern unfilled plans only. Hold through scheduled closures with the same effective protection and financing model until an exit or final study settlement. Report the impact of weekends and days held. This tests a deliberately simplified management policy. A source-faithful discretionary account cannot be reconstructed.

## 2. Evidence needed for each quote

Record a nonpersonal source and version, event sequence, UTC source time and uncertainty, ordered availability time and uncertainty, bid, ask, update flags, venue eligibility and coverage state. Require strictly positive finite grid prices with ask at least bid. Handle zero spreads and updates to only one side according to independently documented feed conventions. For repeated timestamps preserve order. Ignore only exact redeliveries of an already processed identity. A conflicting duplicate, crossed quote, impossible clock sequence, unbounded gap or ambiguous order material to an outcome invalidates the affected comparison. Never repair a trade with another feed.

The [MQL5 tick record](https://www.mql5.com/en/docs/constants/structures/mqltick) describes sides and flags. An event time alone does not prove when a participant knew the price. [Strategy Tester documentation](https://www.mql5.com/en/docs/runtime/testing) describes checks and generation of ticks. A tester label alone cannot certify the original path. The [study protocol](STUDY.md) specifies what a future feed would have to establish.

### Process an event once

1. Apply scheduled cutoffs and expiry before accepting any new risk. At every elapsed UTC midnight snapshot the prior marked equity, reset the new day's reference and process financing owed for the elapsed day. Check the pause after each charge. Run a separate clock event even in a closure, carrying the last valid liquidation mark as stale until the next permitted quote.
2. Resolve existing protection and target obligations on the new executable sides. At a study liquidation event this happens before closing survivors by market. Mark remaining exposure at liquidation value. Recompute the daily latch, cash, peak and drawdown. Do not insert a fictitious target overshoot into equity before settling at the target.
3. Update waiting plans and in-process attempts using the bid and only chart information already available. Apply invalidations before triggers. S/A/B use U. C uses W. Once a branch reaches its trigger with a free slot, reserve that slot immediately through resolution. A concurrent trigger loses to the priority rule in [the common specification](RULES.md). No new reservation on an event that releases an earlier one. A busy or paused account consumes and records the missed opportunity.
4. Resolve outstanding decisions when due. A blocked order is terminal for that opportunity. Check the current spread, room, allowed price distances, volume, margin, risk budget and trading eligibility. Model a single complete fill if admitted. Book entry commission and attach protection immediately. Check protection again on that quote, mark equity and update the latch. Record limitations of the full-fill assumption. A real order could reject, fill partially or receive other prices.
5. Finalize bars whose availability is now established. Process larger then smaller publications. Save all new references, trigger eligibility and state transitions. No publication can change an obligation already resolved or qualify a sweep on that same event. Persist an atomic checkpoint or a recoverable journal.

### The decision window

Define readiness as the later of the trigger's supported availability and that of all required evidence, plus **two seconds**. The lag is a research assumption shared with the [JeaFx proposal](../jeafx/EXECUTION.md). Require a fresh tradable quote whose source and receipt times are both strictly later than readiness, even under the supported timing uncertainty. Take the first one only, before the earlier of trigger time plus one elapsed M15 interval (900 seconds) or the branch deadline. For these elapsed clocks use the source event time, with ambiguity unresolved if bounds overlap a decision. The quarter-hour allowance is a hard maximum. Apply any tighter feed-quality and quote-age limits declared in advance. No decision can bridge a session interruption.

During the wait monitor every observed bid. S/A/B longs must stay strictly below L, shorts strictly above L. C longs must stay at or below Z, shorts at or above Z. All must remain strictly inside the safe side of Y and short of T. A return beyond the permitted region, even if followed by another breach, cancels the attempt. Spread eligibility applies at the decision quote. Report trigger-time spread too. A wide decision quote cannot be skipped to get a tighter one. A missed or rejected A does not disable an otherwise valid C in its separate account.

## 3. Side, price and eligibility

Use the OTC sides described in [MetaTrader's order guide](https://www.metatrader5.com/en/terminal/help/trading/general_concept). Let q be one grid point, u the profile's adverse price slippage and s the observed ask minus bid at the decision. Freeze s for translating a short's chart levels. The converted exit prices remain fixed even as later spreads change.

| Term | Buy | Sell |
| --- | --- | --- |
| Enter at P | Ask + u | Bid − u |
| Protective price H | Y − q | Y + q + s |
| Final limit G | T | T + s |
| Initial price risk d | P − H | H − P |
| Available price reward g | G − P | P − G |
| Stop trigger and execution | Bid ≤ H, exit at observed bid − u | Ask ≥ H, exit at observed ask + u |
| Target trigger and execution | Bid ≥ G, exit at G | Ask ≤ G, exit at G |
| Other market liquidation | Bid − u | Ask + u |

Require d positive and **g ≥ 3d**. Evaluate after entry slippage but before commissions or carry. The [Chart Academy syllabus](https://www.chartacademy.com/masterclass/liquidity-trading-system) motivates the minimum room. Report the smaller net ratio separately. Reject off-grid, nonpositive, untradeable, inverted or contract-ineligible prices and unknown required distance constraints. The same stop buffer on both paths is a deliberate comparison choice. It does not claim a universal one-point FX buffer in Marco's lessons.

A protected trade is no longer subject to the flat-account Y rule. The first tradable quote after a closure or hole in liquidity may be far beyond the stop. Charge adverse execution there, never at a price that did not trade in the evidence. A favorable jump through the full objective receives G only. Widening ask alone can hit a short stop. A spread cap never suppresses a protective exit. If data are missing rather than the venue being closed, the result cannot be certified.

## 4. Costs, quantity and loss limits

Use the repository's [003 base](../../config/tick-pilot-003.json) and [003 adverse](../../config/tick-pilot-003-adverse.json) scenarios. They are assumptions for comparing policies. Do not import their SMA signal, ATR stop or 2R target into the Inter Equity accounts.

| Parameter | Base | Adverse |
| --- | ---: | ---: |
| Starting equity in each independent USD account | 10,000 | 10,000 |
| Maximum entry spread | 1.5 pips | 1.5 pips |
| Slippage per market or stop fill | 2 points | 5 points |
| Round-trip commission per lot | $7 | $10 |
| Long financing per charged day per lot | −$3 | −$6 |
| Short financing per charged day per lot | −$1.50 | −$3 |
| Leverage assumption | 10 to 1 | 10 to 1 |

One lot represents 100,000 EUR. At this precision, one point per lot is USD 1. Volume steps and minimum are 0.01 lot, maximum one lot. Use the actual observed spread once through executable sides. Debit half the round-trip commission on each filled side. Triple Wednesday's financing, take zero for Saturday and Sunday and one unit for other weekdays. Charge at the following UTC midnight to the quantity then held, before a coincident exit. Retain exact fractional cash through all calculations. Dated historical terms could differ. Also record any required margin and stop-out rules before admission. Unknown insolvency behavior cannot be substituted with an optimistic survival.

Mark open equity as cash plus signed price movement to immediate slipped liquidation on the executable side, less unpaid closing fees. Do not debit that estimate to cash until execution. At funding, day reference D is USD 10,000. At later UTC boundaries use the prior mark before financing and the first new gap. Equity at or below 0.99D latches a pause for the rest of that day. Include floating loss and carry. Cancel unused reservations, deny fresh risk, retain open protection and do not release the latch on recovery. Missing reference or corrupted state blocks new risk.

When flat with positive equity V, planned loss budget is the smaller of 0.0025V and the positive remaining room V − 0.99D. Let c be full commission per lot. In points the estimated per-lot stop cost is d + u + c. The entry slip is already in d. Divide the budget by that estimate. Take the largest legal step no larger than this quantity, the hard cap and the affordable size. Require provisional margin of 100,000 × P × lots / 10 using P in actual EURUSD units, plus the opening fee, within free cash and satisfying any stricter documented instrument limits. Reject below minimum. No rounding up. A financing debit, adverse gap or changed execution can breach the estimate. Report realized stop costs separately.

For example, with a USD 10,000 day reference and USD 9,906 current equity, room is USD 6. At USD 118 estimated per lot the largest quantity is 0.05, budgeting USD 5.90. At USD 9,901 only one dollar remains, insufficient for the minimum. An intraday drop to USD 9,900 latches the pause even if open equity later rises.

## 5. Pencil checks on the invented tape

Prices follow the [worked sequence](WALKTHROUGH.md). Every row assumes a separate initially flat account and enough margin. Each short has the same distances as its corresponding long in this fixed-spread example. A shared S/A/B row is one calculation, not pooled size.

| Path and cost | Buy P | Sell P | d | g | Stop cost per lot | Lots | Planned loss | Net at G before carry |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S/A/B base | 1108 | 1502 | 109 | 492 | $118 | 0.21 | $24.78 | $101.85 |
| S/A/B adverse | 1111 | 1499 | 112 | 489 | $127 | 0.19 | $24.13 | $91.01 |
| C base | 1048 | 1562 | 49 | 552 | $58 | 0.43 | $24.94 | $234.35 |
| C adverse | 1051 | 1559 | 52 | 549 | $67 | 0.37 | $24.79 | $199.43 |

Long H and G are 999 and 1600. Short H and G are 1611 and 1010. For the first long the actual P is 1.11108, modeled margin USD 2,333.268 and opening commission USD 0.735. Gross target dollars are 492 × 0.21. Subtract USD 1.47 for the round trip. A base Wednesday long held across rollover also pays USD 1.89. A normal stop after that charge loses USD 26.67 even without a price gap.

**A deeper fill can lose more on the same gap.** If both base purchases are open when the next available bid is 900, both stop at 898 in the model. A loses (1108 − 898 + 7) × 0.21 = USD 45.57. C loses (1048 − 898 + 7) × 0.43 = USD 67.51. C took more units because the planned distance was shorter. Comparing only chart reward ratios discards precisely this risk.

## 6. Integrity across restarts and endpoints

Persist the data version, clock segment, cursor and deduplication keys, unfinished bars, all confirmed references and visits, parent and child state, active deadlines, attempt identity, reservations, execution facts, effective prices, quantity, fees, last mark, peak, daily reference, pause, financing cursor and settlement state. Replaying a committed event must leave everything unchanged. Compare uninterrupted and restarted paths before and after each reservation, fill, charge, release and stop. An unknown fill, contradictory receipt or incompatible configuration requires reconciliation before the account can continue. Never start flat to solve a mismatch.

Freeze the last allowed entry time, start of liquidation and end of the final in-partition settlement window before any run. Cancel unfilled decisions at the entry cutoff. At liquidation apply protection first and close survivors at the first admissible executable market quote with slip. A missing quote leaves an unsettled liability and invalidates that result. Do not reach into the next partition.

No execution component is added. Any later order path must default to disabled, check the [actual account type](https://www.mql5.com/en/docs/constants/environment_state/accountinformation) on connection and again immediately before every submission, and reject real, contest or unresolved types. Demo use requires its own tests for rejection, partial fills and uncertain acknowledgements. Read-only capture has separate [project limits](../../AGENTS.md) and may never place orders, alter terminal settings or retain account identifiers.
