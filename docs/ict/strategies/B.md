# ICT-B · Optimal Trade Entry

[Overview](../README.md) · [Sources](../SOURCES.md) · [Published examples](../CASEBOOK.md) · [Shared rules](../RULES.md) · [Execution](../EXECUTION.md) · [Worked prices](../WALKTHROUGH.md)

**How much is a deeper entry worth if it never fills?** The proposed experiment asks for a return to a fixed fraction of an impulse that has already broken a swing. Measuring the leg and choosing the tradable price are separate decisions.

## The numbers in the teaching

In the [OTE primer around 09:06](https://www.youtube.com/watch?v=Cg0-CFJOJvg&t=546s) a directional premise and impulse come before measuring the retracement. [Around 10:45–12:33](https://www.youtube.com/watch?v=Cg0-CFJOJvg&t=645s) Huddleston discusses approximately 62%, the 70.5% central reference and 79%, including interest in a fill near the first level. The [lesson guide](https://bestprops.com/ict/forex-series/market-maker-primer/ict-optimal-trade-entry-primer/) distinguishes location, protection and staged objectives. [OTE Volume 1](https://www.youtube.com/watch?v=E9F_aT9f038&t=1788s) provides another discussion. The [later primer example](https://www.youtube.com/watch?v=Cg0-CFJOJvg&t=2131s) is a reason to retain body-based anchoring as a separate interpretation.

A rounded teaching band is not a uniquely specified order. The midpoint of 62 and 79 is 70.5. The midpoint of 61.8 and 78.6 is 70.2. The latter is the lab's [ComLucro B](../../comlucro/strategies/B.md) choice. [Mayne B](../../trader-mayne/strategies/B.md) uses its band to qualify the sweep and places a limit on a different structure. Replacing all three with one Fibonacci function at one price would change all three questions.

## Freeze a single leg

1. Use the morning J and K map. Starting at 08:30, find the **first** M5 close beyond K toward T on a bar ending no later than 10:30. M must open on the original side or at K and pass the shared strength test. A preliminary raid is optional. No required gap or forbidden gap. Failed first break or missing history ends the attempt.
2. U is the most adverse bid extreme from the center candle of J through the bar immediately preceding M, including both. For a purchase this is the minimum low, for a sale the maximum high. Include the full pre-open portion once final. Require M to stay strictly beyond U on the safe side. This orders the anchors without assuming the high occurred after the low in the same bar.
3. V is M's high for a purchase and low for a sale. M's close locks V. Require U < K < V < T for a purchase or U > K > V > T for a sale. No later extension or alternative endpoints. These are wick extrema. A body-only rule would need a separate protocol.
4. Measure back from V toward U. The unrounded bid level is `(380 × V + 620 × U) / 1000`. Round down to a whole point for a buy, up for a sale. Require the resulting retracement to remain in the closed 62–79% interval and strictly between the anchors. A tiny range can fail. Never transform the number from the opposite endpoint.
5. From strictly after the first quote at V in M through activation, any bid reaching or passing the proposed level on the return consumes it. A subsequent higher or lower print after M cannot redraw V. Ordered ticks matter even when OHLC is known. No purchase below U, sale above U or order after T is visited.
6. Rest one order at X with protection beyond U and the original T, at least 2R gross. Use the common four M5 buckets after M and the earlier 11:00 cutoff. Keep all exposure at the chosen objective or fixed stop until the scheduled exit. The illustrated partial profits and possible discretionary management stay out of this comparison.

## A buyer and seller with the same retracement

In the [morning example](../WALKTHROUGH.md) U is 1180, K is 1320 and V is 1410. A drop of 142.6 points from V gives 1267.4. Buy at **1267**. The resulting depth is 143/230 or about 62.17%. Stop **1179**, target **2000**. The physical price distance is 88 points. The 50% comparison wants 1295. If the lowest later ask is 1280 the latter can enter while B stays flat. If the ask reaches 1267 and the decline continues, both may lose with different quantities.

For a sale U is 1820 and V is 1590. A return of 142.6 points gives **1733** after rounding up. With a ten-point spread use stop **1831** and objective **1010**. A bid of 1732 and ask of 1742 does not fill the sale. Marking on a midpoint would misstate availability.

## What to count

Freeze the same M and both price candidates before the result. Compare [the 50% control](../BENCHMARKS.md) independently, including its different room, sizing and missed-price checks. Report shallow-only fills, both, deep-only and neither. Theoretically the shallower limit trades first on an uninterrupted path with both orders active. It may already have missed activation or failed room while the deeper order survives. No unconditional subset of funded trades follows.

Record the depth actually reached by the executable side **up to expiry**, then the order of protection and objective for live positions. If the deeper rule's better ratio among fills is overwhelmed by missed winners or larger gap losses, the rule has failed its economic test. Even a positive difference cannot identify a special property of a Fibonacci number without separately budgeted neighboring depths.
