# TM-B · Structure and Optimal Trade Entry

[Guide](../README.md) · [Common H4 origin](../RULES.md) · [Worked example](../WALKTHROUGH.md) · [Matched control](../BENCHMARKS.md)

**Is a precise retracement band useful once the direction, cheaper half, order block, smaller sweep and entry are already specified?**

## Two published instructions to keep distinct

The [Structure + OTE playbook](https://www.chartfanatics.com/strategies/structure-ote) begins with an established trend, a structural break and a range. It looks for a pullback into an area such as an order block, breaker or gap in the appropriate half. The smaller chart then supplies a sweep and break back in the intended direction. The trade is taken on the recovered breaker. The published checklist gives a minimum reward of twice planned risk. The [TradeZella version](https://www.tradezella.com/strategies/structure-ote) describes the same playbook and should not be counted as another trial.

[Episode 9](https://www.youtube.com/watch?v=7emw-Ok9gho) separately teaches Fibonacci placement, settings and combining a retracement area with other levels. [Breakout's written companion at 58:15](https://www.breakoutprop.com/guides/smart-money-concepts/) describes 61.8% through 78.6%. The broad half-range rule does not itself require that narrow interval. No reviewed source gives a universally mandatory entry exactly at 70.2% or specifies how to reconcile every pair of conflicting ranges.

We therefore propose two accounts with one difference. **B50** uses the intact H4 block in the appropriate half and the M15 signal. **TM-B** also requires the M15 sweep extreme to lie in the narrower retracement band. Both execute at the same smaller breaker edge if eligible. A direct Fibonacci limit would change the entry as well as the filter.

## 1. Freeze the anchors

Follow [the H4 origin procedure](../RULES.md). R starts the impulse. T is its first eligible terminal swing after the break. Use the full range from R to T, including wicks, and the same price convention for both. Once known, the endpoints do not walk along with price.

- After an upward move, depth at price x is `(T − x) / (T − R)`.
- After a decline, depth is `(x − T) / (R − T)`.
- Zero is at T, one at R. A depth above 0.5 places a purchase below the midpoint or a sale above it. The entire block must be on the correct side under both policies.
- TM-B requires depth at the sweep extreme from 0.618 through 0.786 inclusive. Compare with exact integer cross-products using 618, 786 and 1000. No rounding to a convenient grid price. A zero-width range fails.

Depth describes the location of the smaller failed excursion. The trade can execute closer to the middle, outside that narrow band. Confusing selection and execution would assign the intraday bottom to a trader still waiting for a later reversal.

## 2. Identify the smaller breaker prospectively

The playbook permits several timeframes. Fix H4 and M15 and the original order block for comparability. Long case below. For a short the original move is down, the smaller swing directions and candle colors reverse, and every price comparison mirrors.

1. Name the first M15 candle whose bid reaches the near edge of the H4 block S. Use the pre-bucket K and L defined in [the shared rules](../RULES.md). For a purchase K is the latest intact smaller swing high above the block, L a prior low between K and the block. The first strict breach of L must occur in S. Neither pivot can be supplied retrospectively by S.
2. For a purchase require the K candle to be bullish and the last bullish candle from K's center through the candle immediately before S. Later intervening bars may be bearish or neutral. For a sale require the K candle bearish with no subsequent bearish candle through the same interval. S must close down on a buy setup or up on a sale setup. This selects one unambiguous smaller candle before the final push.
3. On a buy require S to open above L, sweep below L, close below L and place its low Y inside [a,b]. Its high must stay strictly below K. A sale opens below L, closes above L, reaches a high Y inside the block and stays strictly above K at its low. This push establishes the earlier block's bearish or bullish role. Block failure on a future bar must still occur. The initial close beyond L differs from [A's wick-only failure](A.md).
4. Apply TM-B's additional depth gate to Y at S publication. Preserve B50 regardless of this one result. On both paths require the first subsequent M15 close through K in the H4 direction within four complete M15 bars after S. A wick is insufficient. Abort on any new print at or beyond Y, a target touch or a broken outer zone after S. If the first confirming close arrives too late for the remaining deadline, the trade is missed.
5. The prior K candle now has the opposite role. After confirmation place a passive limit at K, its high for a buy and its low for a sale. The first approach after the confirming bar may already occur before the instruction can be active. Never fill it retroactively. Expire at the end of the fourth M15 bucket after the confirming candle, subject to the earlier common cutoffs.
6. Protect beyond Y and keep the fixed H4 objective T. Apply [the quote-side rules](../EXECUTION.md), including the 2R room requirement. The protective reference follows the sweep in the swing playbook. [C](C.md) uses the other side of the old block for a separate reason.

A prominent alternative is to wait for a structural turn without a close beyond L. Our stricter S close and K-candle selection may exclude examples a reader would accept. They are recorded as explicit choices so that their impact can be counted before any revision.

## 3. Check both directions

The [fabricated tape](../WALKTHROUGH.md) uses integer quote points relative to 1.10000.

| Field | Purchase | Sale |
| --- | ---: | ---: |
| R to T | 1000 to 2000 | 2000 to 1000 |
| H4 block | 1150–1380 | 1620–1850 |
| OTE interval | 1214–1382 | 1618–1786 |
| K and L | 1460, 1400 | 1540, 1600 |
| Sweep Y | 1290 | 1710 |
| Depth | 71% | 71% |
| First qualifying close | 1510 | 1490 |
| Resting limit | 1460 ask | 1540 bid |
| Protective price and target with 10-point spread | 1289, 2000 | 1721, 1010 |

For the purchase, 2000 − 0.786 × 1000 = 1214. The shallow boundary is 1382. A low of 1214 qualifies, 1213 does not. Both remain inside the original zone. Holding all other observations consistent, B50 can still trade at 1213 **as a qualifying low**, with the later order at 1460. A low of 1382 would meet the arithmetic band but fail the block test because the near edge is 1380. The band cannot rescue the wrong location.

## 4. Evidence that would change the reading

For each H4 key record the broad signal, depth fraction and exact reason for rejection before any result. Compare TM-B minus B50 over the whole calendar. Separate the smaller set of blocked trades due to earlier positions from the signals excluded at the band itself. At equal state the prices on a common trade must agree. A difference in paid price on the same shared order calls for investigation.

A higher hit rate alone can hide lost large winners. A favorable result could reflect depth, volatility or changed opportunity cost without anything special about Fibonacci. A later falsification study could predefine equally wide neighboring bands or smooth depth controls. Searching for a better band on the validation sample would invalidate the claim.

For comparison, [ComLucro B](../../comlucro/strategies/B.md) makes a no-gap distinction and uses the midpoint of a retracement interval for a limit. Here the range belongs to the larger move. The additional filter acts on the smaller sweep. B needs no absence of a gap and does not enter at that Fibonacci midpoint.
