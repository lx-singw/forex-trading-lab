# ICT-C · Silver Bullet

[Overview](../README.md) · [Sources](../SOURCES.md) · [Published examples](../CASEBOOK.md) · [Shared rules](../RULES.md) · [Execution](../EXECUTION.md) · [Worked prices](../WALKTHROUGH.md)

**Does restricting a gap return to a particular hour improve net results once the destination and price rules are fixed?** A calendar alone cannot tell us whether to buy or sell. This is the point most easily lost in abbreviated descriptions.

## What is specific and what is discretionary

The [2023 time-based model](https://www.youtube.com/watch?v=tRq1hyGGtl4) identifies three windows in New York local time. [Near 00:40](https://www.youtube.com/watch?v=tRq1hyGGtl4&t=40s) Huddleston distinguishes the size of an available move from a portion actually captured. The FX discussion includes 15 pips of prospective room and comparisons between index points and currency moves. The instruments do not have interchangeable tick values. [At 03:47](https://www.youtube.com/watch?v=tRq1hyGGtl4&t=227s) the intended destination can be an existing liquidity reference or imbalance. None of this selects a single historical target without further decisions.

[From 08:13](https://www.youtube.com/watch?v=tRq1hyGGtl4&t=493s) use the actual New York clock. [Around 11:21](https://www.youtube.com/watch?v=tRq1hyGGtl4&t=681s) the entry window and eventual exit are distinguished. [The afternoon illustration](https://www.youtube.com/watch?v=tRq1hyGGtl4&t=851s) uses a larger context and a smaller return. See also the [time-indexed transcript](https://sozai.app/transcript/ict-mentorship-silver-bullet-trading-model/) and the [case review](../CASEBOOK.md). An illustration including a stop run does not establish that every gap requires one. The first example's Cameron reference is relevant to [ComLucro C](../../comlucro/strategies/C.md), whose additional mandatory sweep and other rules differ.

## Proposed primary specification

| Window | M5 bars wholly inside | First possible three-bar completion | Last completion that leaves time to act |
| --- | ---: | --- | --- |
| 03:00–04:00 | 12 | 03:15 | 03:55 |
| 10:00–11:00 | 12 | 10:15 | 10:55 |
| 14:00–15:00 | 12 | 14:15 | 14:55 |

All limits, including a delayed activation and actual fill, belong **strictly before** the right endpoint. A bar closing there supplies no new position. Publication may remove a nominally possible entry. [South African equivalents and clock tests](../CLOCKS.md) use the dates, never a single annual offset.

1. Carry forward the shared direction and still available T. A prior trade reaching T consumes the destination. A stop does not by itself spend T. Each window can produce one attempt. Another window can qualify independently subject to account capacity and the unchanged daily controls. A busy account at the first decision cannot wait for a new signal in that window.
2. Examine successive overlapping triples, earliest completion first. Use the **first** directional M5 gap toward T with all three bars inside the window. Discard later aligned gaps even when the first is too small economically or its order is rejected. Ignore opposite gaps. No required raid, K break or large-body threshold. Keep those flags descriptively.
3. For a purchase use N's low as X and the minimum low of P, M and N as Y. For a sale use N's high and the maximum high. Place one limit at X after publication and processing, with the normal stop beyond Y. Require both a chart distance of at least 150 five-decimal points from X to T in the intended direction and **2R or more** in actual gross room. A 15-pip chart interval is a feasibility condition, never a promised result.
4. Cancel an unfilled order at the window boundary. A fill before that boundary remains subject to protection, full T and the common 16:00 close. It may block the next window. There is no 5- or 10-handle fixed profit here. No move to break-even, refreshed zone or reversal on a cancellation.

## Concrete window and counterexamples

Suppose the 10:00, 10:05 and 10:10 candles have lows of 1320, 1330 and 1450. P's high is 1410. M rises decisively and N trades above P's high. T is 2000. The earliest opportunity follows publication at 10:15 plus the specified processing delay. The order is **1450 ask**, protection **1319 bid**, room **550** on a distance of **131**. A return after 11:00 is too late, even if the drawing looks perfect later. A position opened at 10:59 can still succeed at 11:20.

The sale mirrors the bid candles. Enter at **1550 bid**, protect at **1691 ask**, objective **1010 ask** with spread ten. A target only 149 chart points away would fail the room condition even if the prospective stop were very tight. A 09:55–10:10 triple straddles the boundary and is ineligible. A new triple using 10:00 onward is evaluated normally.

## Isolate time from selection

The [delayed-window comparison](../BENCHMARKS.md) moves all three clocks forward an hour and changes nothing else. Its final hour ends at the common closing time, so compare holding-time constraints too. Report separate clocks, missed returns, announcement exposure and one-day concentration. A single aggregate can hide three different results. The [external studies](../CLAIMS.md) illustrate how target selection, market, timeframe, order assumption and friction change an apparent conclusion.

An advantage over the comparison could reflect release schedules or remaining trading time. It could not demonstrate that an algorithm deliberately delivers a move every day. A positive result for any particular hour selected afterward requires fresh evidence.
