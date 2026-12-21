# From signal to realized dollars

[Research guide](README.md) · [Signal rules](RULES.md) · [Benchmark differences](BENCHMARKS.md) · [Acceptance cases](VERIFICATION.md)

These are proposed **offline simulation** conventions. They make the three strategies comparable and state exactly what is being assumed about a fill. They are neither a claim about a particular broker's historical terms nor a request to trade.

## Why the quote path matters

Two bid paths can open at 110, reach 120 and 90, and close at 105. Suppose a buy limit is active at ask 101, spread is one unit, the stop is at bid 95, half exits at bid 113 and the final objective is 125. Ignore fees and slippage for this illustration. On 110 → 120 → 100 → 95 → 90 → 105 the high occurs before the fill and both halves lose six units each. On 110 → 100 → 120 → 95 → 90 → 105 half gains twelve and half loses six. Identical candles and spreads give opposite outcomes. A stop-first convention on a candle cannot recover entry order, trigger-side spread or partial exits. All numbers here are invented.

Use synchronized quote pairs, ordering and an instrument's actual price grid. [MqlRates](https://www.mql5.com/en/docs/constants/structures/mqlrates) carries one spread field for a bar. [MqlTick](https://www.mql5.com/en/docs/constants/structures/mqltick) carries both sides and time fields. An unchanged field may be carried within a tick. A millisecond label alone cannot prove receipt order, provider coverage or price availability.

## Event clock

1. Keep source timestamp, reliable source sequence, receipt timestamp and local processing sequence separately. Verify monotonically ordered, finite, positive prices with ask at least bid, tick grid, quote status, eligibility and calendar. Preserve equal timestamps with distinct events. Drop only an identical replay of the **same identity**. Reject conflicting repeats, unexplained clock reversals or missing order evidence. Handle any source-specific zero spread according to a policy frozen from feed evidence before replay.
2. Publish a completed bar only when its end has passed and completeness is established by the admitted feed or its declared watermark. Record effective publication as the later of calendar end and the evidence making the last required observation final. A late observation cannot rewrite past trades. A violated completeness rule invalidates the run. A publication depending on the first quote of the next bar cannot trade on that same quote.
3. Proposed common processing lag is **two seconds** after all required publications. A modeling choice, independent of an actual platform's latency. An actionable quote must be newly observed, with source and receipt both strictly later than readiness in a supported common clock. Reject ambiguous ordering when clock error spans that boundary. If a source only permits hypothetical availability, report a separately named development scenario. Do not silently backdate readiness to a timestamp on the file.
4. At each ordered event, apply scheduled expirations and day boundaries due at or before it. Protect any position and process any resting commitment already effective on the incoming quote. Mark equity and test the daily latch. Finalize newly available bars, then update context, invalidate outstanding setups, record confirmations and schedule decisions. A close learned from that quote cannot cancel a fill that has already happened. At simultaneous publications process larger bars first. New decisions or amended protection cannot act on an earlier event.
5. The first eligible quote after readiness is the **only** activation attempt. The limit must still be passive, the setup intact and the account free. Discard if any observed bid has already reached the chart entry since c ended, including the activation quote. B also tests the path within c as specified in its card. A touch at the confirmation close counts as spent. Log all preceding events, even in the processing interval. No same-quote fill. For the hourly controls only, that first quote is a market entry opportunity within the next contiguous H1 bar. Preserve native signal and exit logic. Label the clock adaptation.
6. A/B and C limits expire at the end of the **fourth scheduled child bar after c**. That gives a maximum of 60 or 20 minutes from the end of c, respectively, including the processing delay. Activation at expiry fails. No order survives a session break or partition. Any earlier parent deadline, loss of parent context, bid touch of T before fill or daily pause retires the intent. Scheduled deadlines win exact-time ties. Observed price-based cancellations work prospectively after existing protections and executable limit checks.

A higher-timeframe decision becoming available mid-child-bar cannot make that child's earlier range eligible. Unexplained gaps invalidate a market comparison even if no candidate trades during the gap. A documented closure suspends new entries and cancels unfilled plans. Continue accounting for open positions through rollover and the first reopening quote.

## Entry and exit prices

Follow standard OTC quote sides in [MetaTrader's order guidance](https://www.metatrader5.com/en/terminal/help/trading/general_concept). These formulas apply to bid-based charts in the proposed comparison. For the symbol tick `q`, freeze spread `s = ask − bid` on the activation quote. Let `X` be the rounded bid chart entry, `U` the adverse child extreme and `T` the parent target. Let `d` be positive price distance from limit to stop. R here is the **gross** initial distance, before costs.

| Quantity | Buy | Sell |
| --- | --- | --- |
| Entry limit L | X + s | X |
| Stop S | U − q | U + q + s |
| Gross 1R distance d | L − S | S − L |
| First exit F | L + 2d | L − 2d |
| Final exit G | T | T + s |
| Must hold | S < L < F < G | S > L > F > G |
| Enter on a later quote | ask ≤ L | bid ≥ L |
| Protective trigger | bid ≤ S | ask ≥ S |
| Target trigger | bid ≥ F or G | ask ≤ F or G |

This translates the short chart stop and target to the ask side once. Never increase the recorded entry spread to rescue a stop or reprice targets on later quotes. A narrower or wider realized exit spread affects which trigger is reached. Require the chart entry strictly inside the U-to-T interval and all levels positive, valid and tick-aligned. Reject if G offers only 2R or less. The room requirement is a lab choice to preserve a distinct second exit. It can remove many otherwise recognizable setups. Record its effect.

- Reject an entry attempt above **1.5 pips** spread, at or beyond the passive limit, through a stop or already at the objective. Check known contract constraints too. After activation, keep the resting limit committed. Do not discard a fill because the triggering spread has widened. Log it and test protection immediately.
- Model a resting limit filled in full at its stated price on first executable touch, with no favorable improvement or adverse limit slippage. This assumes sufficient size and no queue loss. Report exact touches and crossings separately. In a gap through both limit and stop, fill the active limit then immediately apply the observed stop exit with adverse slippage. A pre-existing position's stop has priority over any new entry. Missing exit quote evidence cannot be assigned a favorable fill.
- On reaching F close **exactly half**, paying the proportional exit fee. Keep the remaining stop at S. On reaching G close the remainder. If one observation passes both targets, settle both halves at their separate limits. A later loss on the remainder belongs to the same trade. No trailing, break-even move, scale-in, pyramiding, reversal, recovery wager or time stop after entry. The final liquidation rule still applies. Ordinary position take-profit in MT5 closes the entire position, so an eventual partial action would require separate verification.
- Market entries for controls and all stop or forced-market exits incur the profile's adverse slippage. A long stop crossed at bid B sells at `B − slippage`. A short stop crossed at ask A buys at `A + slippage`. Do not clamp a gap loss to S. Limit targets book their stated prices even on an overshoot. Use [019B's fill-based equity principle](../EXECUTION-019-RESULTS.md) on triggered quantities. Never mark those units at a favorable quote beyond their filled exit.
- At a predeclared partition liquidation time cancel pending entries, suppress further signals and close survivors on the first admissible quote at or after the time, after any pre-existing protection or profit trigger. Schedule this inside the verified session with a bounded exit interval **inside the partition**. All rows share the clock. A missing close leaves an unresolved liability, invalidates the result and never borrows from validation.

## Shared account and cost scenarios

Use [003 base](../../config/tick-pilot-003.json) and [003 adverse](../../config/tick-pilot-003-adverse.json) as explicit hypothetical assumptions for the first EURUSD comparison. Do not change either configuration. [The benchmark review](BENCHMARKS.md) documents where these differ from later engines.

| Item | Base | Adverse |
| --- | ---: | ---: |
| Initial USD equity in each independent cell | 10,000 | 10,000 |
| Spread | Recorded bid/ask | Same observations |
| Commission per standard lot, opening plus closing | $7 | $10 |
| Slippage per market or stop fill | 0.2 pip | 0.5 pip |
| Long financing per lot per charged day | −$3 | −$6 |
| Short financing per lot per charged day | −$1.50 | −$3 |
| Leverage assumption | 10 to 1 | 10 to 1 |
| Minimum, increment, maximum volume | 0.01, 0.01, 1 lot | Same |

EURUSD contract size is assumed to be 100,000 base units per lot. One pip is 0.0001 USD per EUR. The bid/ask sides already incorporate spread. Deduct half the commission rate by executed lot at entry and the remaining half pro rata at each exit. Debit financing on volume open at the next UTC midnight for each elapsed weekday, Wednesday triple, Saturday and Sunday zero. Process missed calendar days in order. Reconcile to an independent sum of fills, charged days and fee events. Real leverage, margin calls, swap holidays, rebates, liquidity and forced liquidation policies require dated evidence before drawing broker-specific conclusions. [Symbol properties](https://www.mql5.com/en/docs/constants/environment_state/marketinfoconstants) distinguish digits, tick size, volume steps, contract size and stop constraints.

### Size once and reserve once

- One flat-started account per strategy, symbol, partition and cost. At most one pending reservation **or** one open trade per account. A partial exit leaves that slot occupied. A signal occurring while occupied is recorded and consumed. Never queue it for retroactive use. No re-entry on an event releasing capacity or on the same parent key. No cross-strategy pooling.
- Use the lower of **0.25% of current executable equity** and unused room to the **1% daily pause** for planned stop risk. This extra room check is a proposed common comparison adaptation. Per-lot estimated loss for EURUSD is `100000 × (d + stop slippage in price units) + round-turn commission`. For market entries measure d from the already slipped simulated entry. Financing and gaps can increase actual loss. If equity or remaining room is nonpositive, abstain.
- Cap lots by budget divided by that loss, the absolute maximum, and the provisional margin bound `available USD / (100000 × entry price / 10 + opening fee per lot)`. Round down to valid steps. A/B/C need two equal legal halves, so round down again to an even number of steps. Below 0.02 lot abstain for these three. Keep single-exit controls on ordinary 0.01 steps. Report how often the split changes sizing. Reserve the full planned exposure through expiry or fill. No optimistic resizing after crossing. If the broker assumptions would invalidate an already committed fill, record the breach and unresolved exposure, never erase the trade.
- Executable equity is cash after booked flows plus open P&L at current liquidation sides, with hypothetical market exit slippage and uncharged exit commission on remaining lots. Do not debit these hypothetical charges twice. Use exact tick and volume arithmetic and retain fractional cents through the ledger. Round display only. If a broker rounds each charge, model it in a separately identified study.
- The first day starts from funded capital. Each later UTC day anchors on the preceding available executable mark **before** new rollover charges and reopening gaps. Carry the last valid mark adjusted for booked cash flows through scheduled closures. At every cost, fill and mark event latch the pause at equity ≤ 99% of reference, including floating losses. Cancel unfilled reservations, keep protection and targets, and block new entries until the next UTC date. Recovery during that day cannot clear the latch. Equity exhaustion or inability to model margin distress makes the run unsuitable for promotion. Publish the loss and stop new risk.

### Cash check using A's example

At 1095 chart units in [the invented long](strategies/A.md), the price is 1.11095 and d = 96 ticks. A tick is $1 per standard lot. With $10,000 and full room, planned risk budget is $25. Base loss per lot is `96 + 2 + 7 = $105`. The raw volume is about 0.2381. Floor to 0.23 then **0.22 lot** for two equal halves. Initial margin is $2,444.09 plus $0.77 opening fee. Planned loss is $23.10.

| Invented path, no financing | Gross on first 0.11 lot | Gross on remaining 0.11 lot | All fees | Net |
| --- | ---: | ---: | ---: | ---: |
| Both targets at 1287 and 1450 | $21.12 | $39.05 | $1.54 | **+$58.63** |
| First target then bid 999 with two ticks of exit slip | $21.12 | −$10.78 | $1.54 | **+$8.80** |
| Both halves stopped normally at fill 997 | −$10.78 | −$10.78 | $1.54 | **−$23.10** |
| Gap to bid 900, stop fill 898 | −$21.67 | −$21.67 | $1.54 | **−$44.88** |

Under adverse costs the same estimated loss is $111 per lot, yielding 0.22 lot and $24.42 planned risk. A triple long debit on a remaining 0.11 lot costs $0.99 base or $1.98 adverse. These are arithmetic checks only. They demonstrate why +2R on half is different from breaking even, and why a stop cannot guarantee a maximum loss.

## Restart and audit boundary

Persist event identity and sequence, dataset and configuration fingerprints, clock and calendar versions, completed and forming bars, pivot confirmation times, armed and consumed keys, frozen K/J/U/V, selected zone and gaps, pending deadlines, sizing and reservation, fills and remaining quantity, stop and target status, last bid/ask, equity marks, peak, daily reference, latch, financing cursor and liquidation status. Replaying a prefix and restarting must reproduce the entire uninterrupted ledger. Reject mismatched inputs, unknown completion or a divergent duplicate. Resume only from an unambiguous checkpoint or deterministic replay. A backtest restart cannot establish broker reconciliation.

No executable component is requested in this research step. An eventual execution path must default off, reject real, contest and unknown account types, recheck the actual [account trade mode](https://www.mql5.com/en/docs/constants/environment_state/accountinformation) immediately before each submission, and reconcile accepted, rejected, partial and ambiguous requests after a crash. A read-only capture may observe any account type under [project rules](../../AGENTS.md). It must never call order functions, alter settings or record identifiers. A successful simulation changes none of these boundaries.
