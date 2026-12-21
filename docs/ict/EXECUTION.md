# What could fill, and what would it cost?

[Guide](README.md) · [Causal ordering](CLOCKS.md) · [Chart definitions](RULES.md) · [Worked tape](WALKTHROUGH.md) · [Verification](VERIFICATION.md)

**Pencil calculations only.** Each policy gets a separate hypothetical USD account trading EURUSD. The diagrams use bid points above 1.10000. Thus 1340 represents 1.11340. One point is 0.00001, ten points one pip. The numerical spread in the examples is ten points. Use the actual paired sides for any future comparison. A price observed on one side cannot certify the other.

## 1. Shared execution convention

A, B, C, F and H place a single passive limit when eligible. D, E and G attempt once at market. The [published platform conventions](https://www.metatrader5.com/en/terminal/help/trading/general_concept) motivate bid and ask use. The exact timing, idealized full passive fill, frozen translations and market costs below are lab choices. Real depth, rejections, queue position and partial fills remain unresolved.

Let X denote the chart limit, Y the adverse chart reference (U in B, the relevant far gap edge in G), T the plan target, u adverse market slippage in points, s the decision spread in points and P the modeled entry price. In this chapter P is a price, not the first candle of a gap. Freeze s at limit activation or the market decision. Use an actual price grid for all arithmetic.

| Element | Purchase | Sale |
| --- | --- | --- |
| Market P | Ask + u | Bid − u |
| Resting order P | X when ask ≤ X | X when bid ≥ X |
| Stop price S0 | Y − 1 | Y + 1 + s |
| Limit objective V | T | T + s |
| Distance d | P − S0 | S0 − P |
| Reward g | V − P | P − V |
| Trigger and settle stop | Bid ≤ S0, receive bid − u | Ask ≥ S0, pay ask + u |
| Settle objective | Bid ≥ V, receive V | Ask ≤ V, pay V |
| Time liquidation | Receive bid − u | Pay ask + u |

Reject nonpositive or invalid prices, d ≤ 0, g < 2d, an objective or stop on the wrong side, unacceptable size or margin, or violations of a qualified contract. C also needs the separate 150-point chart test. A 2R gate does not move an objective to twice risk. A changing spread moves neither fixed price. A sale may stop out with a stationary bid. A sale's pre-entry destination can be spent on bid even though an actual short exit would require an ask. Keep those decisions separate.

## 2. From evidence to fill

1. Identify the final receipt time of all required evidence, including the actual contact quote for G. Require a **new** observation whose source and receipt times are both strictly later than that time plus two seconds. The delay is hypothetical. Keep original deadlines and test every intervening update. Never try the second eligible quote after a spread, capacity or room rejection. An existing obligation settled on the first decision quote consumes that decision.
2. For a buy limit require bid > X and for a sell limit bid < X from the end of the signal bar through activation. B starts this check strictly after the first print of B's frozen impulse endpoint (V in that chapter) as explained in [its chapter](strategies/B.md). During this period a crossed level or an earlier target visit is a miss. A quote that would already execute a new order cannot be reused. Once active a buy with bid at X but ask above X stays pending. A committed fill on a later widened spread is still a fill.
3. At activation reserve quantity and risk, with one pending decision, order or position per account. A decision conflicting with occupied capacity is recorded as blocked. Rebuilding a chart cannot issue it again. Respect the [expiry rules](RULES.md). C and its delayed control have separate window lifetimes. Prior to fill cancel on reaching T, risk pause, expiry or data halt. Where a valid resting fill and an adverse price event coincide, process the fill and immediate protection. No historical cancellation once filled.
4. At a timestamp apply scheduled expirations **before** new quotes. At a UTC boundary settle due financing for prior days, update the day reference and reset the entry pause only if state is complete. Process earlier effective orders and protections before any new action. Immediately protect new fills, including a jump through both limit and stop. Cap a favorable jump at the target. Settle triggered quantities before valuation. A previously active exit takes priority over the timed close.
5. For A–H and their matched controls, cancel unfilled work by the earlier branch cutoff or 16:00 New York. If still holding, liquidate at the first valid quote from 16:00 inclusive to 16:15 exclusive. The predeclared close needs no new signal delay. If unavailable, preserve an unresolved obligation and block certification. Never mark an unobserved close at a convenient value. No overnight intention. Existing benchmark policies retain their own exit clocks and financing. An earlier partition settlement takes precedence over ordinary trading.
6. After prior obligations, mark equity, enforce capacity and the loss pause, then consider already eligible intents and finalize new evidence. A candle published in this event cannot supply an immediate order. Maintain quote ordering on equal timestamps. Unknown event priority that changes the answer is an evidence failure. There is no averaging down, re-entry on a spent key, extra exposure to recover a loss or automatic reversal after a stop.

A restart must restore the last contiguous sequence, clock history, all spent references, bar and quote identities, first breaches, still-pending decisions, deadlines, quantity, charges, protection, prior fills, cash, day reference, peak and latched pause. Derive an idempotent key from policy version, feed, symbol, date, window, direction and original reference IDs. Reconcile duplicate delivery and late exits before new risk. A missing checkpoint, unknown gap or unresolved protection prevents a clean continuation. Existing obligations cannot vanish on restart.

## 3. Capital and cost convention

Use the existing [003 base file](../../config/tick-pilot-003.json) and [003 adverse file](../../config/tick-pilot-003-adverse.json) for assumptions. Their moving averages and volatility rules belong to the controls. These settings do not describe a verified venue. No account connection is involved.

| Input | Base | Adverse |
| --- | ---: | ---: |
| Initial capital | USD 10,000 | USD 10,000 |
| Maximum decision spread | 1.5 pips | 1.5 pips |
| u per market or stop fill | 2 points | 5 points |
| Round trip commission c per lot | USD 7 | USD 10 |
| Overnight long per lot | −USD 3 | −USD 6 |
| Overnight short per lot | −USD 1.50 | −USD 3 |

One lot is 100,000 EUR. On this grid one point per lot is USD 1. Debit half commission per filled side. Use the bid and ask once, without deducting spread twice. For any funded comparison position still held across UTC midnight charge the prior weekday, Wednesday triple and weekend zero. Process every elapsed boundary once, including across a closure. Preserve exact fractional charges until reporting.

**Loss controls.** At each observation mark an open trade to executable liquidation including market slippage and unpaid exit commission. Add to settled cash. Day-start equity D0 is the last supported mark at the UTC boundary after due financing, before the next price gap. Set D0 to initial equity on the first funded day. If equity reaches or falls below 0.99D0, latch a pause, cancel unfilled exposure and preserve all active protection. Intraday recovery does not clear it. No unobserved midnight reset.

While flat with current equity W and a valid unpaused day, budget the smaller of 0.0025W and W − 0.99D0. Per-lot ordinary stop cost is d + u + c. Market entry slippage is already in P. Divide budget by that cost and round down to the largest legal 0.01-lot step, minimum 0.01 and maximum one lot. Reduce further if margin plus opening fee is unaffordable. For 10 to 1 leverage use 100,000 × actual EURUSD entry × lots / 10 for modeled USD margin. Apply any stricter known terms. Reject unaffordable minimums. Check at commitment, reserve through fill, and reconcile any changed obligation without deleting an adverse fill. A forced liquidation that cannot be modeled from supported terms blocks qualification.

## 4. Thirty-two independent arithmetic checks

Each illustration starts flat with USD 25 available. The [invented prices](WALKTHROUGH.md) are reused across accounts to make errors visible. Both dollar columns are positive magnitudes for mutually exclusive outcomes. At an ordinary stop with no gap the loss is lots × (d + u + c). At the limit target the gain is lots × (g − c). Neither column estimates a probability or an actual historical result.

### Base

| Model | Side | P | d | g | Lots | Normal stop loss | Target gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Buy | 1340 | 161 | 660 | 0.14 | 23.80 | 91.42 |
| A | Sell | 1660 | 171 | 650 | 0.13 | 23.40 | 83.59 |
| B | Buy | 1267 | 88 | 733 | 0.25 | 24.25 | 181.50 |
| B | Sell | 1733 | 98 | 723 | 0.23 | 24.61 | 164.68 |
| C | Buy | 1450 | 131 | 550 | 0.17 | 23.80 | 92.31 |
| C | Sell | 1550 | 141 | 540 | 0.16 | 24.00 | 85.28 |
| D | Buy | 1402 | 143 | 598 | 0.16 | 24.32 | 94.56 |
| D | Sell | 1608 | 143 | 598 | 0.16 | 24.32 | 94.56 |
| E | Buy | 1412 | 263 | 588 | 0.09 | 24.48 | 52.29 |
| E | Sell | 1598 | 263 | 588 | 0.09 | 24.48 | 52.29 |
| F | Buy | 1320 | 141 | 680 | 0.16 | 24.00 | 107.68 |
| F | Sell | 1680 | 151 | 670 | 0.15 | 24.00 | 99.45 |
| G | Buy | 1202 | 53 | 798 | 0.40 | 24.80 | 316.40 |
| G | Sell | 1808 | 53 | 798 | 0.40 | 24.80 | 316.40 |
| H | Buy | 1340 | 161 | 660 | 0.14 | 23.80 | 91.42 |
| H | Sell | 1660 | 171 | 650 | 0.13 | 23.40 | 83.59 |

### Adverse

| Model | Side | P | d | g | Lots | Normal stop loss | Target gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Buy | 1340 | 161 | 660 | 0.14 | 24.64 | 91.00 |
| A | Sell | 1660 | 171 | 650 | 0.13 | 24.18 | 83.20 |
| B | Buy | 1267 | 88 | 733 | 0.24 | 24.72 | 173.52 |
| B | Sell | 1733 | 98 | 723 | 0.22 | 24.86 | 156.86 |
| C | Buy | 1450 | 131 | 550 | 0.17 | 24.82 | 91.80 |
| C | Sell | 1550 | 141 | 540 | 0.16 | 24.96 | 84.80 |
| D | Buy | 1405 | 146 | 595 | 0.15 | 24.15 | 87.75 |
| D | Sell | 1605 | 146 | 595 | 0.15 | 24.15 | 87.75 |
| E | Buy | 1415 | 266 | 585 | 0.08 | 22.48 | 46.00 |
| E | Sell | 1595 | 266 | 585 | 0.08 | 22.48 | 46.00 |
| F | Buy | 1320 | 141 | 680 | 0.16 | 24.96 | 107.20 |
| F | Sell | 1680 | 151 | 670 | 0.15 | 24.90 | 99.00 |
| G | Buy | 1205 | 56 | 795 | 0.35 | 24.85 | 274.75 |
| G | Sell | 1805 | 56 | 795 | 0.35 | 24.85 | 274.75 |
| H | Buy | 1340 | 161 | 660 | 0.14 | 24.64 | 91.00 |
| H | Sell | 1660 | 171 | 650 | 0.13 | 24.18 | 83.20 |

### Audit the attractive-looking numbers

- **A purchase.** Base per-lot loss is 161 + 2 + 7 = USD 170. USD 25 buys 0.14 lots after flooring. Normal loss is USD 23.80. A gap to bid 1100 instead of 1179 exits at 1098 and costs (1340 − 1098 + 7) × 0.14 = **USD 34.86**.
- **G purchase.** Base per-lot loss is 53 + 2 + 7 = USD 62. At 0.40 lots the same gap exits at 1098 and costs (1202 − 1098 + 7) × 0.40 = **USD 44.40**. Tighter initial distance allowed more units. A stop is not a maximum loss.
- **A sale.** The bid remains 1815. Ask increasing from 1825 to 1835 crosses the 1831 stop and settles at 1837. The loss is (1837 − 1660 + 7) × 0.13 = **USD 23.92**. Reading bid alone misses the exit.
- **Time exit.** A base buy from 1340 still open at a 16:00 bid of 1350 receives 1348. Eight favorable points less seven commission dollars per lot leave **USD 0.14** on 0.14 lots. A tiny price gain can be near zero in account terms.
- **Available room.** With D0 = USD 10,000 and W = USD 9,901, remaining daily room is USD 1. Even 0.01 lots of A's ordinary USD 170 per lot costs USD 1.70. Reject, although the latch itself has not yet fired. At USD 9,900 no new exposure can start.

Test the [stated obligations](VERIFICATION.md) under both cost profiles before any historical assessment. Market orders, live routing and automated trading remain outside this work.
