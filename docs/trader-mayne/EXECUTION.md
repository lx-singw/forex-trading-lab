# What price could actually have been traded?

[Guide](README.md) · [Signals](RULES.md) · [Invented examples](WALKTHROUGH.md) · [Acceptance cases](VERIFICATION.md)

These are proposals for historical simulation. No account or strategy has been activated. Treat spread and response time as part of the question. An entry shown on a chart may precede the information required to place it.

## 1. A distinct instruction for each decision

| Policy | Earliest instruction | Unfilled deadline | Protective reference Y | Objective |
| --- | --- | --- | --- | --- |
| A | Market after W1 close on following regular opening | First hour of the next week ends | Completed failed wick | Opposite frozen weekly pivot |
| B and B50 | Limit at M15 breaker K after a separate close through it | Fourth M15 bucket after confirming bar ends | Sweep extreme | Original H4 terminal swing |
| C | Limit at the reversed edge after first H4 failure closes | Sixth H4 bucket after failure ends | Other edge of original block | Previously chosen opposite swing T2 |
| D | Limit at midpoint after third M5 candle closes | Sixth M5 bucket after third candle ends | Extreme from first contact up to, excluding, break candle | Original H4 terminal swing |
| E | Market after separate M15 close confirming the reclaim | Earlier of next M15 end or 10:00 London | Failed morning extreme | Opposite edge of the morning range |
| E0 | Market after reclaim bar alone | Earlier of next M15 end or 10:00 London | Same as E | Same as E |

Use each side's [chapter](README.md) and [shared eligibility](RULES.md). The earlier study cutoff or a known session interruption overrides an outstanding order. A's specified opening is an exception to the general delay across closures. The proposal uses one complete exit at the chosen level, a stop, E/E0's afternoon close or study settlement. It standardizes several source alternatives. No automatic break-even, adding, partial profits, trailing, second attempt or position reversal. [Published examples](CASEBOOK.md) include different management. This comparison cannot recover their account returns.

## 2. Sequence and availability

Require revision-controlled quotes with source ID, contract, unique ordered event and receipt keys, source and availability timestamps, supported uncertainty intervals, bid, ask, side update flags, scheduled coverage and tradeability. Keep prices positive, finite and on the instrument grid, ask no lower than bid. Validate unchanged sides and zero spreads against the source convention. A repeated millisecond can contain many distinct quotes. Ignore exact duplicate deliveries only. A material unknown order, history rewrite, crossed market or unexplained coverage hole prevents a certified result.

[MetaQuotes' tick fields](https://www.mql5.com/en/docs/constants/structures/mqltick) describe price and flags. The tick timestamp cannot, on its own, establish when a decision maker received it. The [tester documentation](https://www.mql5.com/en/docs/runtime/testing) also discusses generated ticks and history checks. A feed of candle highs, lows and one spread cannot settle the timing of a sweep, fill and stop.

### Proposed event precedence

1. Apply due schedule boundaries. Expiry at the instant of a quote comes first. At UTC midnight refresh the risk-day reference using the last executable mark before any new gap, then settle elapsed-day financing and recheck the pause. Apply every due day once even across a closure.
2. Resolve previous exposure on the executable side. Apply effective stops and targets before scheduled market liquidation. A valid resting order is a commitment. A qualifying fill receives its protective prices immediately, including a stop on the same quote if needed. No retrospective cancellation because a later candle reveals adverse information.
3. Settle cash, quantity, liquidation value, daily pause, peak and drawdown. Never mark closed quantity at a price above the capped favorable fill. A quote freeing the account cannot also begin another commitment.
4. Process new touches, spent objectives and invalidations against existing information. Resolve any already eligible market decision or limit activation. Account and spread rejection consume the attempt. Recheck protection, costs and risk at entry. Keep [policy-specific order](RULES.md) where several origins compete.
5. Finalize bars that now have complete evidence. Only now can a new intent be recorded. One pending decision, resting limit or open trade occupies the single slot. Busy or paused signals are permanently logged as missed on that key. Record raw chart events independently of the account.
6. Checkpoint everything required for an identical restart. Time cutoffs and missing-data detection also need processing where no quote arrives.

For market attempts and limit activation, require the first admissible new quote with **both** source and receipt times strictly later than the last required evidence publication plus two seconds. A is already eligible after a normal weekend if the required information was published early enough. Keep timing uncertainty, feed age and the first unambiguous decision. Unsupported ordering that matters to the result is a qualification failure. The two seconds are a comparison assumption. There is no measurement of actual order transit here.

Check every update during the lag. For a prospective buy limit a bid at or below X since the confirming interval ended means the chart opportunity was missed. For a sale a bid at or above X does the same. A pre-activation visit to the objective, branch invalidation, newly forbidden session or elapsed deadline kills the intent. Do not apply a limit to the closing candle that established it. The activation quote itself may already be too late. No order becomes effective until after that event. Once effective, a bid-only touch at a buy level does **not** consume it. Leave it working until an actual fill, pre-fill objective contact, cancellation, expiry or the common halt. No fictional fill from the old bid.

## 3. Prices, jumps and order sides

Use the [OTC order conventions](https://www.metatrader5.com/en/terminal/help/trading/general_concept) and a static translation for the short's exit prices. Let s be ask minus bid at the market decision or limit activation, q one grid point and u the adverse market slippage. X is a price on the bid drawing. T below means the branch's chart objective.

| Term | Buy | Sell |
| --- | --- | --- |
| Market fill P | Ask + u | Bid − u |
| Passive fill P | X when ask ≤ X | X when bid ≥ X |
| Stop H | Y − q | Y + q + s |
| Target G | T | T + s |
| Planned price risk d | P − H | H − P |
| Available price reward g | G − P | P − G |
| Stop | Bid ≤ H, sell at observed bid − u | Ask ≥ H, buy at observed ask + u |
| Target | Bid ≥ G, fill at G | Ask ≤ G, fill at G |
| Market liquidation | Bid − u | Ask + u |

Require positive, grid-aligned prices, d > 0 and **g ≥ 2d** at the committed price. Use the chapter's rounding only for the gap midpoint. A 2R minimum does not set a 2R exit. Compare net room as well. Reject a crossed or already marketable limit at activation, invalid stop distances, unavailable margin and violations of verified contract specifications. Freeze s just once. A wider spread can trip a short stop without a higher bid. Symmetric drawings therefore do not imply symmetric cash flows.

For pending orders, retire at a bid visit to the original chart objective before fill. On a qualifying committed limit crossing assume full quantity at X, no price improvement and no adverse execution beyond X on the limit itself. Record partial fills, depth, queue position and rejection as unresolved real-market limitations. Do not reapply the entry spread filter to erase an adverse committed fill. When protection triggers, use the actual executable quote even after a closure. A stop is never a maximum loss guarantee. A gap through a favorable limit exit receives the target only.

## 4. Capital, costs and loss limits

Use the existing [003 base](../../config/tick-pilot-003.json) and [003 adverse](../../config/tick-pilot-003-adverse.json) assumptions. Leave the original strategies' moving averages and volatility settings out of the Mayne signals. No historical broker terms are certified by those files.

| Input | Base | Adverse |
| --- | ---: | ---: |
| Simulated starting equity | USD 10,000 | USD 10,000 |
| Maximum spread at decision or activation | 1.5 pips | 1.5 pips |
| Slippage on market and stop fills | 2 points | 5 points |
| Commission per full lot round trip | USD 7 | USD 10 |
| Daily long financing per lot | −USD 3 | −USD 6 |
| Daily short financing per lot | −USD 1.50 | −USD 3 |

One lot is 100,000 EUR. One five-decimal point per lot is USD 1. One pip is ten points. Use observed paired sides exactly once. Record spread and slippage attribution without deducting them a second time. Charge half commission on each filled side. Apply carry at the following UTC midnight on held quantity, Wednesday triple, Saturday and Sunday zero. Apply prior-day charges before a boundary exit. Maintain exact fractional amounts until reporting.

On every event mark open exposure as signed price movement to immediate adverse market liquidation on the opposite side, less unpaid exit fees. Add to cash for executable equity. Do not book forecast costs twice. Begin a risk day with reference D0. If equity is at or below 0.99 × D0, latch the daily entry pause through the next boundary, cancel remaining unfilled orders and keep active protection. Include floating loss, charges and gaps. An intraday recovery cannot clear the pause. Missing state disables further entries.

While flat with equity V and a valid unpaused day, budget the smaller of 0.0025V and the remaining positive room V − 0.99D0. Estimate cost to a normal stop per lot as d in points plus one exit slippage u in points plus the full commission. Entry slippage is already in a market order's P. Divide budget by that estimate and floor to the largest legal affordable 0.01 step, minimum 0.01, maximum one lot. At 10 to 1 leverage provisional margin is 100,000 × P × lots / 10 in actual EURUSD price units. Require free cash covering margin plus opening fees and any stricter dated instrument rules. Reject unaffordable minimums. Never increase size to recover a loss.

Size and reserve at activation for limits. When held overnight as a pending instruction, recheck day eligibility before new quotes. No new account exposure can be opened beside it. A later unexpected execution or stop-out requires its own evidence. Never assume a position survived a margin event without a supported rule.

## 5. Independent pencil calculations

Each example starts flat at USD 10,000 with USD 25 of budget. Point labels use the [fabricated tape](WALKTHROUGH.md). d and g are points. Amounts include both commissions, slipped market entries and stop slippage for planned losses. They exclude carry and price gaps. Negative P&L is displayed as a positive magnitude in the loss column. B50 shares B's arithmetic if both qualify.

### Base assumptions

| Path | Side | Entry P | Risk d | Room g | Lots | Planned loss USD | Net at target USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Buy | 1152 | 103 | 748 | 0.22 | 24.64 | 163.02 |
| A | Sell | 1858 | 103 | 748 | 0.22 | 24.64 | 163.02 |
| B | Buy | 1460 | 171 | 540 | 0.13 | 23.40 | 69.29 |
| B | Sell | 1540 | 181 | 530 | 0.13 | 24.70 | 67.99 |
| C | Buy | 1850 | 231 | 650 | 0.10 | 24.00 | 64.30 |
| C | Sell | 1150 | 241 | 640 | 0.10 | 25.00 | 63.30 |
| D | Buy | 1420 | 131 | 580 | 0.17 | 23.80 | 97.41 |
| D | Sell | 1580 | 141 | 570 | 0.16 | 24.00 | 90.08 |
| E | Buy | 1252 | 73 | 348 | 0.30 | 24.60 | 102.30 |
| E | Sell | 1758 | 73 | 348 | 0.30 | 24.60 | 102.30 |

### Adverse assumptions

| Path | Side | Entry P | Risk d | Room g | Lots | Planned loss USD | Net at target USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Buy | 1155 | 106 | 745 | 0.20 | 24.20 | 147.00 |
| A | Sell | 1855 | 106 | 745 | 0.20 | 24.20 | 147.00 |
| B | Buy | 1460 | 171 | 540 | 0.13 | 24.18 | 68.90 |
| B | Sell | 1540 | 181 | 530 | 0.12 | 23.52 | 62.40 |
| C | Buy | 1850 | 231 | 650 | 0.10 | 24.60 | 64.00 |
| C | Sell | 1150 | 241 | 640 | 0.09 | 23.04 | 56.70 |
| D | Buy | 1420 | 131 | 580 | 0.17 | 24.82 | 96.90 |
| D | Sell | 1580 | 141 | 570 | 0.16 | 24.96 | 89.60 |
| E | Buy | 1255 | 76 | 345 | 0.27 | 24.57 | 90.45 |
| E | Sell | 1755 | 76 | 345 | 0.27 | 24.57 | 90.45 |

- **B buy.** One lot risks 171 + 2 + 7 = USD 180 at a normal stop under base assumptions. USD 25 permits 0.13 lots. The order at 1.11460 requires USD 1,448.98 provisional margin and USD 0.455 opening commission. A regular stop loses USD 23.40. A Wednesday triple charge adds USD 1.17.
- **C sale.** With the wider map and base costs, 241 + 2 + 7 = USD 250 per lot. Exactly 0.10 lots fits. The adverse scenario permits 0.09. The narrower map fails before any size calculation.
- **Gap through B and D.** Two separately funded buy limits are active at 1460 and 1420 with stop 1289. A first eligible quote of 1200/1210 fills and stops both in this model. At 1198 the losses including fees are USD 34.97 and USD 38.93. The deeper entry allowed a larger position.
- **Loss room.** With day reference USD 10,000 and current equity USD 9,906, USD 6 remain. A USD 180 per-lot estimate permits 0.03 lots. At USD 9,901 the minimum no longer fits. At USD 9,900 the pause latches.

## 6. Recovery and settlement

Persist the immutable specification and feed versions, clocks and sequence cursors, partially formed bars, pivots, references and first visits, competing parent IDs, intents, effective orders, fills and quantities, protective levels, cash, booked fees, financing cursor, day reference, latch and peak. Replayed events must have no effect twice. Interrupt around every reservation, activation, fill, charge, cancellation and final settlement. An unresolved fill, corrupt cursor or changed configuration requires reconciliation. Never invent an empty account to recover.

Freeze entry cutoff, liquidation start and settlement end inside each partition. Cancel unfilled orders at cutoff. At liquidation close surviving exposure after effective protection at the first usable market quote with adverse slip. Missing or ambiguous closing evidence leaves an unsettled obligation and invalidates that result. No next-partition quotes.

Any later demo component must default to disabled and check the [actual account type](https://www.mql5.com/en/docs/constants/environment_state/accountinformation) at connection and again immediately before every submission. Reject real, contest and unknown types. Read-only capture has separate [project rules](../../AGENTS.md) and must never call order functions, change terminal settings or keep account identifiers. This research adds no runtime component.
