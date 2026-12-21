# TM-D · Five-minute entry after displacement

[Guide](../README.md) · [The H4 map](../RULES.md) · [Example candles](../WALKTHROUGH.md) · [Fills and charges](../EXECUTION.md)

**When the larger pullback has already reached an eligible area, does waiting for a five-minute structural change and a return to a fresh gap improve execution enough to justify the misses?**

## What the lesson actually asks for

[Episode 13](https://www.youtube.com/watch?v=pTJVkWNSNOw) is unusually useful because Mayne names the decisions in order. The [larger area](https://www.youtube.com/watch?v=pTJVkWNSNOw&t=173s) precedes a [five-minute structural break](https://www.youtube.com/watch?v=pTJVkWNSNOw&t=230s). [Displacement](https://www.youtube.com/watch?v=pTJVkWNSNOw&t=353s) supplies directional force. An imbalance offers a [pullback entry](https://www.youtube.com/watch?v=pTJVkWNSNOw&t=442s). [Protection and the objective](https://www.youtube.com/watch?v=pTJVkWNSNOw&t=561s) determine whether the setup is worth taking.

The [casebook](../CASEBOOK.md) distinguishes an immediate gap from one that develops after the break, and a limit from market or further confirmation. The walkthrough of BTC illustrates multiple entries and intermediate objectives. The USD/CAD discussion moves through several larger charts. The Russell 2000 illustration combines a swing failure with smaller confirmation. These are possible combinations. None makes every such feature compulsory.

[Episode 14](https://www.youtube.com/watch?v=DeH_2CKtnTU&t=53s) warns that five-minute timing can be unreliable at a larger reversal. It discusses a fifteen-minute option, continuation and a time-window variant. Here we assign D to an existing H4 trend pulling back to an intact area. We do not use it to catch the first bottom of a new daily move.

## A first reproducible choice

Use the [common H4 map](../RULES.md) and K on M5. No Fibonacci filter, M15 trigger, prior failure at L or session-specific entry is required. Long rules follow. Reverse price comparisons and candle direction for a short.

1. **Touch before turn.** Establish the first H4 zone visit in M5 candle V. A bid inside the zone and V closing before any actionable break are required. Reject a first close above K on V. Its intrabar ordering is too easy to reconstruct optimistically. Do not choose a different K.
2. **First break only.** Among the six M5 candles immediately following V, take the first whose close exceeds K. Call it M. The candle must open at or below K and pass the [upward strength test](../RULES.md). A wick alone leaves the search open. A weak first qualifying close ends the search. This version deliberately excludes a gradual break followed by a stronger one.
3. **Pin down risk.** Y is the lowest bid in V through the candle immediately before M. M and its successor must stay strictly above Y. Use the highest bid for a sale with both subsequent highs strictly lower. Abort on loss of the larger block or a visit to T before an order can be active.
4. **Wait for the third candle.** Let P be the M5 candle before M and N the one immediately after. Require N's low strictly above P's high. The gap is [P high, N low]. For a sale require N's high strictly below P's low, using [N high, P low]. A tie is no gap. No prior crossing of a future midpoint is counted as a fill.
5. **Leave one order.** Only after N publishes, request a resting limit at the arithmetic midpoint X. For an odd point width round buys down and sales up to the grid. Classify a price already reached during the delay as missed. The deadline is the end of the sixth M5 interval after N. No second gap, new confirmation or replacement order extends the search.
6. **Exit.** A purchase protects one point below Y and targets T. A sale uses the mirrored ask conversion. Require 2R of gross room at the order price under [the common execution policy](../EXECUTION.md). No partial at the nearest intraday high and no further purchase on a second five-minute pattern inside the same H4 idea.

The choice to center the gap on the first structural break, use its midpoint and expire after thirty minutes is a lab convention. [The published BTC discussion](https://www.youtube.com/watch?v=pTJVkWNSNOw&t=1465s) allows more time and several bars. Restricting the timing is useful for attribution and may sacrifice opportunities. The wick gap does not mean no price traded there. The middle candle may have traded through the full interval.

## Two decisions from the same three candles

In the invented example K is 1460, T is 2000 and Y is 1290. P reaches a high of 1360. M opens at 1330, reaches 1530, trades as low as 1320 and closes at 1500. Its body of 170 is larger than 1.5 times the preceding median body of 10. It occupies about 81% of its 210-point range. The upper quarter starts at 1477.5. The close qualifies.

N subsequently makes a low of 1480. Only its completed low establishes the 120-point interval and the 1420 midpoint. At a constant spread of ten, a bid of 1420 means an ask of 1430. A buy at 1420 needs an ask that low, perhaps on a later 1410/1420 quote. With a stop at 1289, room is 580 for 131 of gross risk.

For the reflected sale, K is 1540. P has a low of 1640. M closes at 1500 after opening at 1670. N has a high of 1520. The interval [1520,1640] has midpoint 1580. The sell uses bid at 1580. Y is 1710, giving a protective ask of 1721 and a target ask of 1010. The 570 points available exceed twice the 141 points at risk.

A single change to N can erase the signal. With its low at 1360 there is no buy gap. A small positive gap may exist but yield no executable retracement. A later high near the objective cannot justify placing a limit before N was known.

## Failure modes and the comparison that matters

Fast news repricing can supply the biggest body and the least forgiving execution. Record clock uncertainty, missed activation, simultaneous widening, immediate stop, fill depth, carried charges and first subsequent target contact separately. [Episode 15](https://www.youtube.com/watch?v=Tv6DJTNobJ4&t=688s) discusses incoming news. The primary unfiltered research policy does not reproduce that discretionary veto. A revised calendar discovered after the event cannot make an earlier decision safer.

Compare D with B50 on the original H4 keys. M5 arrives sooner in some cases and pays a worse price in others. They change both the evidence required and the trigger timeframe. A direct comparison cannot isolate the causal effect of five-minute aggregation. [ComLucro C](../../comlucro/strategies/C.md) shares a midpoint order on M5 but requires its own hourly objective, sweep and later structural change. Matching the final three candles does not establish matched opportunities.

A positive advantage confined to assumed touches, one extraordinary news spike or only the examples selected by the presenter would be weak evidence. Report every first break that failed the body test and every strong break that never offered a fill.
