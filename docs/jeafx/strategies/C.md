# JEA-C · A slowing approach, a sweep and a reversal

[Research guide](../README.md) · [Source audit](../SOURCES.md) · [Shared geometry](../RULES.md) · [Quote rules](../EXECUTION.md)

**Question.** As an hourly correction approaches a previously mapped zone, can we distinguish a failed final push from an accelerating breakout early enough to retain a net return?

## The example and what it leaves out

James's [February 2024 EURUSD account](https://jeafx.com/february-2024/) describes a short involving declining momentum, a sweep of a smaller-chart level and distribution at a refined ten-minute supply area. In [Accumulation and Distribution, page 2](https://jeafx.com/wp-content/uploads/2025/02/Accumulation-Distribution.pdf#page=2) the schematic moves from consolidation through a final excursion to a reversal with renewed momentum. His [liquidity guide](https://jeafx.com/wp-content/uploads/2025/02/Liquidity-PDF.pdf) includes similar highs and lows among possible locations of stops. The [Phase 2 lesson](https://jeafx.com/lesson/great-trades-phase-2/) covers liquidity and momentum together.

There is no complete public rule for measuring the slowdown in that trade. The following H1 filter, nesting, six-bar change, shelf width, entry timing, mirrored purchase and targets are **lab hypotheses**. C describes a reversal of the approaching correction in line with the larger trend. It is different from simply chasing a strong candle, fading every new high, or using the separate [Asian range exercise](https://jeafx.com/wp-content/uploads/2023/10/ALS-Strategy-EURUSD.pdf).

## 1. Identify a location before looking for exhaustion

Apply the common structure-breaking rule on H1. Freeze the nearest fresh opposing H4 objective T at selection. Within the parent look for an already published M10 base on the same side with both base candles inside the two H1 base bars, and its departure and separation inside the H1 departure bar. The entire M10 interval must be contained within the H1 zone. Both sets of bars must satisfy their own separation test. The smaller base needs no additional BOS.

Consecutive M10 bars make that placement unique. The last two M10 bars of the second H1 base candle must lead directly into the first two M10 bars of the hourly departure. If the area is stale, do not take a different one. Record the absence of a nested area explicitly. The containment requirement is restrictive. In a future feasibility review, count how many candidate H1 breaks survive it.

Treat the first H1-zone visit as one continuous approach. The first bid entering the parent must occur on a full M10 bar that starts after activation of chart monitoring. In this draft that **same bar t** must also reach the nested zone and deliver the sweep. If the parent is touched and price bounces before reaching the child, the setup is spent. A later visit to the child cannot rescue it.

## 2. Define the slowdown without seeing the reversal

Use the seven consecutive M10 bars ending at or before the start of t. Label their closes C−7 through C−1 relative to t. The immediately preceding candle ends at the start of t and may still await publication. Freeze the seven **scheduled** candles by their identities, then verify them once published, no later than the publication of t. No decision can precede those publications. Do not shift the sample back to a more favorable sequence.

Let `a = +1` for a rising approach to supply and `a = −1` for a falling approach to demand.

- Earlier progress is `E = a × (C−4 − C−7)`.
- Recent progress is `F = a × (C−1 − C−4)`.
- Require `E > 0` and `0 ≤ 2F ≤ E`. Price is still approaching or has stalled, and recent net progress is at most half the earlier amount. Contraction after the sweep cannot qualify the earlier approach.
- Define the shelf from the last three full bars before t. Set J to the highest high for a sale or lowest low for a purchase. Set k to the opposite edge and W to the positive distance between them. Require at least two highs within two ticks of J for a sale, or two lows within two ticks for a purchase. Require `2W ≤ E`. The shelf must lie entirely outside the parent, on the approach side.

This test uses net displacement. A noisy oscillation can produce the same result as a genuinely quiet market. Record total absolute close-to-close movement, total high-low range, spread and duration alongside E and F. Do not use those extra observations to change the signal after inspecting outcomes.

## 3. Require a failed excursion and a distinct break

| Event | Distribution at supply, sell | Accumulation at demand, buy |
| --- | --- | --- |
| t | High strictly above J, enter nested supply and close strictly inside the shelf | Low strictly below J, enter nested demand and close strictly inside the shelf |
| Ambiguous t | Reject a simultaneous low below k or a jump over the entire nested interval | Reject a simultaneous high above k or a jump over the entire nested interval |
| Before c | No higher high than t, no close back at or above J | No lower low than t, no close back at or below J |
| Confirmation c | First close below k within three later M10 bars. Bearish body at least W. | First close above k within three later M10 bars. Bullish body at least W. |
| Entry | First eligible later bid less adverse market slippage | First eligible later ask plus adverse market slippage |
| Stop reference | Higher of the nested top and the t high | Lower of the nested bottom and the t low |
| Exit | Opposite H4 demand translated to ask | Opposite H4 supply on bid |

An extension beyond the sweep extreme also invalidates c itself. Equality with k does not confirm. A weak initial break exhausts the setup. One cannot pick a stronger candle later. Wait for the first eligible new quote after confirmation and latency, within the next M10 bucket. From the end of c, cancel if the quote or intervening bid tape has reached or crossed the chart protection level (one tick beyond the adverse reference, before translating to ask) or T, or if the bid has already returned inside the shelf at the attempted entry. Require bid strictly below k for a short and above k for a long at entry. No fresh limit at the shelf or refinement to M1.

## 4. A complete short calculation

Units are ticks above an invented reference of 1.10000 with q = 0.00001. Assume H1 is bearish, the protected high is 1500, the prior low is 1170 and H4 demand begins at 800. The H1 supply interval is [1300, 1430]. The last two M10 candles of the hourly base produce [1320, 1360]. For instance, their ranges [1320, 1355] and [1328, 1360] overlap. The next M10 candle opens at 1340 and closes at 1250. The following high is 1290. Both later candles belong to the hourly departure. Assume its close is 1110 and the next hour's high is 1230. The newly confirmed parent and nested zone are unvisited.

Before t, the seven closes are **1120, 1170, 1220, 1260, 1270, 1275, 1280**. Therefore E = 140 and F = 20. The last three candles and subsequent turn are below.

| M10 start UTC | Open | High | Low | Close | Interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| 14:10 | 1260 | 1290 | 1250 | 1270 | Shelf begins |
| 14:20 | 1270 | 1292 | 1258 | 1275 | Highest high J = 1292 |
| 14:30 | 1275 | 1291 | 1260 | 1280 | Three highs within two ticks, k = 1250 and W = 42 |
| 14:40, t | 1280 | 1348 | 1270 | 1284 | Sweep into fresh supply and close back inside |
| 14:50, c | 1284 | 1290 | 1220 | 1232 | Close below 1250 and body 52 exceeds 42 |

Both `2F = 40` and `2W = 84` are below E. The prior H1 context is assumed still intact at 15:00. At a timely quote of 1230/1240 with two ticks of adverse slippage, sell at **1228 bid after slippage**. The nested top of 1360 is higher than 1348. With the one-tick buffer and ten-tick spread, protection is **1371 ask**. The final objective is **810 ask**. Initial distance 143, available gross reward 418, or about 2.92R. The market could instead continue straight through supply.

**Long mirror.** Reflect every bid via `2400 − level` and exchange high and low. Nested demand is [1040, 1080]. J = 1108, k = 1150, sweep low 1052, confirmation close 1168. The new quote is 1170/1180. Buy at **1182**, stop **1039 bid**, target **1600 bid**. The arithmetic is symmetric in this illustration because the same spread and market slippage apply.

## Which detail actually matters?

Change only the high of t to 1292 and there is no sweep or zone visit. Change only its close to 1292 and there is no strict reclaim. If t instead falls to 1230 and closes at 1240, it crosses both sides and skips the separately observed reversal. Change the first later close to 1248 and the bearish body is just 36 ticks, too small. A clean-looking chart can fail all four tests for different reasons.

Measure counts from **all eligible H1 breaks**, including absent refinements, fast approaches, breaches that keep running, weak closes, missed market entries and spread failures. Report the subsequent outcome only from the executable entry. The movement that produced confirmation has already happened. Optional separately registered tests could remove the slowdown screen, reverse the breach interpretation or hold the shelf population constant and vary the delay. They would test distinct explanations for any observed result.
