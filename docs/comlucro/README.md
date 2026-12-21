# ComLucro strategy research

**21 December 2026 · Review before implementation**

[Forex Demo Lab](../../README.md) · [Published rules](SOURCES.md) · [Independent evidence](EVIDENCE.md) · [Comparison plan](STUDY.md)

The question is whether waiting for a pullback, a confirmed change in the smaller trend and a specific entry price adds enough value to beat the lab's existing strategies **after trading costs**. This package describes three experiments. It contains no executable strategy, market return, adopted parameter set or trading authorization.

## The main finding

ComLucro's [complete trading plan](https://comlucro.com.br/videos/complete-smart-money-trading-plan-step-by-step-for-success/) gives **two entry methods**. In a rising market the trader waits for a decline into an area marked on the larger chart. On the smaller chart, a close above a recent lower high suggests the decline may have ended. Only then does the trader decide where to leave a buy limit. Reverse the logic for a sale.

**A and B branch at that decision.** A uses an order block associated with a new gap. B measures a retracement when the confirming move has no gap. Both can start with a gap on the larger chart. If the smaller move makes a gap but has no valid block, neither trades. This matters because reclassifying rejected A signals as B would quietly change the population.

**C is a lab synthesis.** The channel's [lesson on Cameron's model](https://www.youtube.com/watch?v=41F3tNyiXPk) pairs an hourly liquidity objective with a five-minute sweep and gap. Here we also require an hourly trend and a separate five-minute confirmation. We found no public source establishing this entire combination as a third independently tested ComLucro system.

| Proposed rule | Where to look | When to act | Entry under review | What would undermine it |
| --- | --- | --- | --- | --- |
| [A · Order block](strategies/A.md) | Four-hour trend and first revisit of a fresh gap | Fifteen-minute turn creates a gap and an eligible opposite candle | Near edge of that candle's full range | The strongest moves never return and the fills concentrate in failures |
| [B · Fibonacci](strategies/B.md) | Same four-hour context | Fifteen-minute turn has no directional gap by confirmation | 70.2% retracement, the midpoint of the published 61.8–78.6% band | Results depend on redrawing the endpoint or picking a different price after seeing the outcome |
| [C · Sweep](strategies/C.md) | Hourly trend with an earlier high or low as objective | Five-minute price breaches a prior extreme, closes back inside and later breaks the opposing swing with a gap | Midpoint of the new gap | The breach continues or the remaining move is too small after spread and latency |

A price crossing a prior high or low cannot identify whose orders traded. A gap does not reveal an institutional order book. [The evidence review](EVIDENCE.md) covers both reversal and continuation findings, tests of gap and retracement claims, and the limits of the available studies. We found no independent track record establishing profitability for these exact three rules.

## How to review the research

| Reader's question | Document |
| --- | --- |
| Who is behind the material, which rules are actually taught, and where do the examples disagree? | [Source audit with timestamps, article sections and CL1–CL13](SOURCES.md) |
| What evidence supports or challenges the claims? | [Market microstructure, technical trading, Fibonacci and competing explanations](EVIDENCE.md) |
| Which highs, lows, gaps and candles count, and when could we first know? | [Chart definitions and chronological decision diagram](RULES.md) |
| What does an actual decision look like? | [A long and short](strategies/A.md) · [B long and short](strategies/B.md) · [C long and short](strategies/C.md). Each uses invented numbers and failure cases. |
| What happens if the price jumps, a fill is missed or the lab restarts? | [Quote sides, costs, sizing, partial exits and cash examples](EXECUTION.md) |
| Which existing strategies are comparable? | [Hourly, daily, Elliott, trendline and other research inventory](BENCHMARKS.md) |
| Which observations are available, and what would count as persuasive evidence? | [Chronology, comparison matrix, metrics, uncertainty and decision rules](STUDY.md) |
| How would we catch a subtle error before testing markets? | [Hand-worked parent chart and 44 future acceptance cases](VERIFICATION.md) |

## What the lab would change or supply

These are the main decisions to review before implementation. The study has no data-driven adjustments. Where the publisher is silent or inconsistent, the choice below belongs to the lab.

| Decision | Draft interpretation and consequence |
| --- | --- |
| Confirmation | Two neighbors on each side confirm a pivot. A later close through structure is required. The resulting lag can remove trades seen on historical charts. |
| Gap and sweep | Three contiguous candles define a gap. A/B record a sweep without requiring it. C requires a breach and reclaim before the confirming close. |
| Location and expiry | A uses a fresh opposing candle, B and C one specific price each. Wait at most eight child bars for the turn and four more for the fill, subject to earlier invalidation. |
| Risk | Use at most 0.25% planned risk, a 1% daily entry pause, one reservation or position and no recovery sizing. The lesson's larger risk examples and multiple pending limits stay outside this plan. Gaps can exceed the estimate. |
| Exit | Half at twice the gross stop distance and the remainder at a frozen higher-chart extreme, with the original stop retained. An actual tradable split and sufficient room for both targets are required. |
| Comparison | Start with EURUSD on synchronized bid/ask evidence. Use the same two hypothetical cost profiles and calendar for all 15 rows. Record every difference from each control's original engine. |

## What remains open

1. **Review these interpretations.** The material includes public transcripts, articles and indexed descriptions. Private lessons, a complete trade ledger and individual chart annotations were unavailable for verification. No exhaustive search can recover undocumented discretion.
2. **Qualify the inputs.** Prior failures, consumed periods and reserved windows remain in force. A file of hourly bars cannot determine a five-minute trade path. Exact feed, calendar, latency bounds, dates and contract costs remain unassigned. No terminal, order route or market-data file was needed for this review.
3. **Only after review, build and verify offline.** Start with shared chart events and the three independent decisions on invented inputs. Require fill, risk, restart and benchmark parity evidence before market evaluation. A later comparison would evaluate 60 primary cells, with separate coverage for ten more existing strategies and other pairs as evidence permits.

The repository's [project rules](../../AGENTS.md), [context](../CONTEXT.md) and [plan](../PLAN.md) continue to apply. Research results cannot enable real-money trading or activate automation.
