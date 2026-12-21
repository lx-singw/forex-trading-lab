# What would happen between a chart signal and the account balance?

[Research guide](README.md) · [Chart rules](RULES.md) · [Worked cases](CASEBOOK.md) · [Benchmark adaptations](BENCHMARKS.md) · [Acceptance tests](VERIFICATION.md)

This is a proposed **historical simulation** specification. It describes the first testable interpretation of four JeaFx ideas. No order function, executable setting, broker connection or approval to trade is part of this work.

## One trade per idea

A *zone* is chart information. An *intent* is a decision to reserve or use risk. A *fill* changes exposure. A *position* can produce multiple accounting events. Count one completed parent trade after the last unit closes. Reconcile local events to all those levels. The [casebook](CASEBOOK.md) shows how different counting conventions change the headline percentage.

For the four primary JeaFx accounts choose a fixed stop and full exit at the preselected opposing zone. This removes variation from scaling, discretionary exits, trailing and partial decisions. It changes what can be claimed. These experiments test the entire written interpretation, including this management rule. They cannot establish how James would manage an individual position.

| Model | Earliest decision | Order and expiry | Stop reference Y | Reward floor |
| --- | --- | --- | --- | --- |
| [A](strategies/A.md) | H4 separation published, D1 target frozen | Passive limit before the first H4 return. Ends at parent expiry or on leaving the first visit unfilled. | Far boundary of H4 base | 2R |
| [B](strategies/B.md) | After the new M15 base, break and separation | Passive limit at that base. First visit only and at most four more M15 bars. | Far boundary of M15 base | 2R |
| [C](strategies/C.md) | M10 reversal closes beyond the shelf after its sweep | One market attempt inside the next contiguous M10 bucket | More adverse of M10 zone edge and sweep | 2R |
| [D](strategies/D.md) | H1 confirms a retest after a separate H4 turn | One market attempt inside the next contiguous H1 bucket and before weekly expiry | Far boundary of the D1 area | 3R |

Targets are D1 for A/B/D and H4 for C. The reward floors reflect a lab interpretation of the [systems examples](https://jeafx.com/lesson/building-trading-systems-2/) and [swing guide](https://jeafx.com/wp-content/uploads/2025/02/jeafx-swing-trading-strategy.pdf). The first three do not take profit automatically at 2R. D does not move to break-even automatically. The older [ComLucro proposals](../comlucro/EXECUTION.md) retain their half exit and even volume-step requirement. The hourly controls keep their particular ATR targets and documented exit changes.

## 1. Price evidence and timing

For each observation record immutable input identity, pair, source sequence and time, local receipt sequence and time, clock segment, bid, ask, tradeability and coverage state. A source may repeat its millisecond timestamp. Preserve different ordered updates. An exact redelivery of a known event is idempotent. A contradictory duplicate, unknown order relevant to an outcome, crossed or nonpositive quote, unexplained missing range or clock reversal is an integrity failure. Validate zero spreads and unchanged quote sides according to predeclared feed evidence. Never invent an ask by applying yesterday's spread.

[MetaQuotes' tick structure](https://www.mql5.com/en/docs/constants/structures/mqltick) includes both sides and update flags. Its [bar structure](https://www.mql5.com/en/docs/constants/structures/mqlrates) has only a single spread field. A bar cannot tell whether an order was already active when the low occurred. The [testing documentation](https://www.mql5.com/en/docs/runtime/testing) describes checks and possible replacement of historical ticks. A tester label alone cannot certify event order.

### Proposed event sequence

1. Apply time-based cutoffs due at or before the event. Expiry wins a tie with a new quote. At a UTC date change take the prior reference mark before financing and any new gap. Apply all due financing and the loss checks.
2. Settle obligations already effective at the incoming quote, including protective stops, targets and resting limits, on the correct side. A newly filled limit receives immediate protection on that same quote. An order cannot be cancelled retroactively because that quote also completes evidence for a chart decision.
3. Update cash, realized and unrealized results, executable equity, peak, drawdown and the daily pause. Record every change in reservation and open quantity. No new exposure on an event that released a slot.
4. Finalize bars whose coverage is established and whose interval has ended. The publication time must be at least the later of scheduled end and receipt of all evidence proving finality. Process tied publications from larger to smaller. Record contacts, parent updates, invalidations and confirmations. Replay cannot silently rewrite a published candle after a late update.
5. Use a common **two-second processing allowance** after the last required publication. It is a hypothetical delay, not measured performance. For activation or market entry, both source and receipt of a new quote must be strictly later than the resulting readiness time on the supported clock. If clock uncertainty leaves the order ambiguous, withhold the claim. Freeze clock tolerances, maximum age and coverage limits from feed evidence before replay.
6. Take the first eligible new quote only. A crossed setup, spread rejection, blocked account, insufficient reward or invalid sizing consumes that attempt. A resting limit starts after the activation event and can fill on the next qualifying update. A market attempt uses the current eligible quote with adverse slippage. If evidence only becomes available after the deadline, record the miss.

All quotes during the processing delay remain observable for invalidation, first contacts, existing protection and missed-price checks. Do not use one to fill a new order. If a chart's first touch occurred during the delay, A has missed its chance. B may still use a valid first visit occurring in a full child bucket after parent publication because B has no pre-contact order. A contact before chart availability cannot be recovered by either branch.

## 2. Translate bid levels into executable prices

Let q be the symbol's price increment, s the ask minus bid on the single activation or decision quote, u the profile's adverse market slippage in price units, X the chosen chart entry edge for limits, Y the adverse chart reference, T the frozen target edge, and L the modeled entry.

| Quantity | Buy | Sell |
| --- | --- | --- |
| Limit entry L | X, waiting for ask ≤ X | X, waiting for bid ≥ X |
| Market entry L | Ask + u | Bid − u |
| Stop S | Y − q | Y + q + s |
| Final target G | T | T + s |
| Gross risk distance d | L − S | S − L |
| Gross available reward g | G − L | L − G |
| Stop trigger and fill | Bid ≤ S, sell at observed bid − u | Ask ≥ S, buy at observed ask + u |
| Target trigger and fill | Bid ≥ G, fill at G | Ask ≤ G, fill at G |

These sides follow [MT5's OTC order guidance](https://www.metatrader5.com/en/terminal/help/trading/general_concept). Translating a short exit level once with s is a **modeling convention**. Later spreads can move the ask across a short stop even with a stationary bid. They do not alter its price. Unlike the ComLucro buy-limit convention, JeaFx A/B use the same numeric bid-chart boundary for the limit. A buy often needs the bid to travel a spread farther. Report this asymmetry.

Require finite positive, tick-aligned prices and d > 0. Reject g below the stated floor times d. Equality qualifies. Reject a limit that is already marketable, already visited or above the permissible spread at activation. For markets check objective and invalidation through the attempted quote. Enforce dated instrument and minimum-distance restrictions where available. A price-grid mismatch cannot be repaired by favorable rounding.

### Specific order-path disputes

- **A bid-only tap.** At a buy boundary of 1080, 1080/1090 starts the one visit. A bounce to 1081/1091 ends it without a fill. A move to 1070/1080 first would fill. A second visit cannot redeem the first. Retire an unfilled limit on exit from the closed bid interval, including a jump across its far edge.
- **A trigger during a spread shock.** The entry spread cap applies when taking risk or activating the order. An active limit is a commitment. Do not discard its losing fill because the trigger spread is wider. Record the wider spread and apply protection immediately.
- **A gap through two prices.** If a committed long at 1080 with stop 979 first receives 900/915, model the fill at 1080 then the stop at 898 under base slippage. Before activation the same move consumes the idea without an invented fill. A held long already beyond the stop also exits on the observed side.
- **Touch and through.** For the main model assume full quantity at a touched limit, no price improvement, no favorable gap on a target and no adverse execution beyond the limit. Actual queues, rejection, depth and partial fills are unknown. Log exact touches separately from strict crossings. A crossing-only replay would be a new sensitivity study.
- **Bar ambiguity.** A bid candle opens at 1100, reaches 1600 and 900, and closes at 1090. With A already resting, a ten-tick spread and no intermediate gap, moving first to the objective can cancel the order. Moving first down through the buy price and stop produces a loss. OHLC cannot adjudicate these paths. No performance from a favorable candle-order guess.

## 3. Common costs and capital

Use [003 base](../../config/tick-pilot-003.json) and [003 adverse](../../config/tick-pilot-003-adverse.json) as provisional EURUSD stress assumptions. Both use actual paired spread, 100,000 units per lot, a 0.01 lot minimum and step, maximum one lot, 10:1 assumed leverage, USD 10,000 per fresh account and 1.5 pips maximum spread at entry decision. One pip is 0.0001 and one tick in these examples is 0.00001. Validate precision and sizes from [instrument properties](https://www.mql5.com/en/docs/constants/environment_state/marketinfoconstants). No cost profile certifies historical brokerage terms.

| Per standard lot unless stated | Base | Adverse |
| --- | ---: | ---: |
| Round-trip commission | $7 | $10 |
| Adverse slippage per market or stop fill | 0.2 pip | 0.5 pip |
| Long financing each charged day | −$3 | −$6 |
| Short financing each charged day | −$1.50 | −$3 |

Book half the commission by filled quantity at entry and half at close. Use side prices directly so spread is charged only once. Debit financing at the next UTC midnight for the elapsed weekday on the quantity still open, Wednesday triple, Saturday and Sunday zero. Distinguish this hypothetical cash clock from D's New York chart close. Process every due date across outages or closures. Retain exact fractions until reporting. Separate price result, fees, financing and slippage attribution so actual fill costs do not enter P&L twice.

### Sizing and account limits

Each independent account permits one reservation or one held trade, never both as separate risks. No scaling, averaging down, hedging, recovery sizing, delegated orders or pyramiding. A rejected opportunity stays rejected. Compute once at activation for a limit and at the simulated slipped fill for a market entry.

1. Let E be current executable USD equity and R0 the day's reference. The planned budget is the greater of zero and the smaller of `0.0025 × E` and `E − 0.99 × R0`. A latched account cannot enter even if the expression becomes positive later.
2. Estimated USD stop loss per lot equals `100000 × (d + u) + round-trip commission`. Market entry slippage is already included in L. Do not add it again. No credit for an expected favorable fill. Overnight financing, wider spreads, missed prices and gaps can create a larger realized loss.
3. Divide budget by estimated loss per lot. Limit volume by `available USD / (100000 × L / 10 + opening commission per lot)` and the absolute cap. Round down to 0.01 lots. Below minimum, skip. An already committed limit keeps its reserved size through a worse crossing. A margin failure after commitment must remain visible as a breach or an unresolved liability.
4. Mark open holdings at executable liquidation bid or ask after prospective market slippage and unpaid exit fees. Keep estimated charges distinct from booked cash. At a triggered exit mark the actual modeled fill and closing fee as in the [019B correction](../EXECUTION-019-RESULTS.md). A favorable overshoot cannot set an equity peak beyond the realized target.
5. Anchor the initial UTC day to starting capital and each later date to the last pre-rollover executable mark. Across closed days carry the latest mark adjusted for booked financing. Latch at equity **at or below 99% of reference**, including open losses, rollover, entry costs, exits and reopenings. Cancel pending exposure and block new entries until the next date, even if equity recovers. The latch leaves protection active. It cannot cap losses. Record distress and cease new risk if equity or margin fails.

## 4. Independent pencil calculations

For the long A, long B, short C and long D in the strategy cards, assume full room, no existing slot, one dollar per tick per standard lot and no overnight costs yet. Reprice C and D under adverse market slippage before calculating d. Keep their original stop and target levels because the example spread remains ten ticks. Recheck reward eligibility on each profile.

| Example | Base distance in ticks | Base loss per lot | Base lots | Planned loss | Adverse distance | Adverse loss per lot | Adverse lots | Adverse planned loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 101 | $110 | 0.22 | $24.20 | 101 | $116 | 0.21 | $24.36 |
| B | 71 | $80 | 0.31 | $24.80 | 71 | $86 | 0.29 | $24.94 |
| C | 143 | $152 | 0.16 | $24.32 | 146 | $161 | 0.15 | $24.15 |
| D | 233 | $242 | 0.10 | $24.20 | 236 | $251 | 0.09 | $22.59 |

**A.** A buy at 1.11080 with 0.22 lots needs $2,443.76 provisional margin and $0.77 opening fee. A target at chart level 1600 earns `520 × 0.22 − 1.54 = $112.86` before financing. An exact stop trigger at 979 slips to 977, losing $24.20 net. The gap to 900 instead produces `(898 − 1080) × 0.22 − 1.54 = −$41.58`.

**D.** On 0.10 lot a Wednesday triple debit costs $0.90 base. With no other financing, the target earns `818 × 0.10 − 0.70 − 0.90 = $80.20`. A normal stop instead costs $25.10 after that debit. These are hand calculations on fabricated inputs, not observed gains.

## 5. Recovery and final settlement

Persist source, configuration and clock versions, sequence cursor, unfinished candle state, confirmed and provisional levels, visited zone IDs, child timing, uncommitted and consumed parent IDs, reservation, price plan, latch, last mark, financing cursor, open quantity, booked cash and peak. Identical event replay must be a no-op. Compare restart after every transition against uninterrupted replay, including rollback after writing the intent but before the fill record. Reject conflicting versions and ambiguous recovery. Never recreate a flat account to bypass an existing position or pause.

Before performance freeze three in-partition times for stopping new risk, beginning liquidation and the end of the valid close window. At the first cancel pending entries and block all new attempts. At the second protect existing positions first, then close survivors at the first usable market side with adverse slip. Missing evidence before the end leaves an open liability and invalidates that result. No borrowing the next partition's first quote.

A later execution component would require separate demo safeguards and broker reconciliation for partial, rejected and uncertain submissions. It must be disabled by default, check the [actual account type](https://www.mql5.com/en/docs/constants/environment_state/accountinformation), reject real, contest and unknown types, and recheck immediately before every submission. A read-only collector may observe any account type under [lab rules](../../AGENTS.md). It must never invoke order functions, record identifiers or change terminal settings. The present work adds neither component.
