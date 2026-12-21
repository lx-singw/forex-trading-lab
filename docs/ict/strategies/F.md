# ICT-F · Breaker block

[Overview](../README.md) · [Sources](../SOURCES.md) · [Published examples](../CASEBOOK.md) · [Shared rules](../RULES.md) · [Execution](../EXECUTION.md) · [Worked prices](../WALKTHROUGH.md)

**After a level is taken, does the swing candle between the two extremes become useful on the return?** Which candle is chosen matters more than the label on the rectangle.

## Reconstruct the intervening swing

In the [Month 04 breaker lesson at 03:15](https://www.youtube.com/watch?v=UrS-mtGHtAA&t=195s) the bearish example focuses on a down-close candle at a swing low between an old high and its violation. In the [bullish reading at 05:11](https://www.youtube.com/watch?v=UrS-mtGHtAA&t=311s), identify an up-close candle at the high between an old low and its violation. [Around 06:28–09:29](https://www.youtube.com/watch?v=UrS-mtGHtAA&t=388s) the larger explanation connects the raid, shift, candle range and revisit. [Timed captions](https://info.quagmyre.com/xwiki/bin/view/Forex/The-Inner-Circle-Trader/ICT-2016-Premium-Mentorship-Core-Content-Lectures/29-ICT-Mentorship-Core-Content-Month-4-ICT-Breaker-Block/) help identify the order.

A breaker can be part of the reason for a trade without setting the order. In the [March 2023 example](https://www.youtube.com/watch?v=hQ379EuyNKQ&t=2673s) reviewed in the [casebook](../CASEBOOK.md), several concepts coexist. A gap entry and a trade at the breaker are different experiments. F isolates the latter. Do not automatically substitute a nearby gap, merge a family of adjacent candles or call a swing with no raid the same pattern.

## Two highs or two lows

| Mark | Bullish breaker | Bearish breaker |
| --- | --- | --- |
| J | Previously intact low | Previously intact high |
| K occurs after J | Up-close pivot high, full candle [a,b] with b = K | Down-close pivot low, full candle [a,b] with a = K |
| S occurs after K | Trades below J without reaching K, low Y | Trades above J without reaching K, high Y |
| M | Later close above b, open at or below b | Later close below a, open at or above a |
| First passive return | Buy at b on ask | Sell at a on bid |
| Protection and objective | Below Y, seek the earlier plan high | Above Y with ask conversion, seek the plan low |

Use [the frozen morning references](../RULES.md). Require the **actual pivot candle** to have the specified body and a positive range. Reject dojis, wrong colors, ambiguous pivots and missing intervening swings. For a buy require a > J, for a sale b < J. A visually appealing earlier neighbor cannot replace an ineligible K. The entire range is recorded even though only the near edge supplies the proposed limit.

After S the first qualifying crossing close must arrive in the next four M5 bars. A wick may precede it. No extra large-body criterion, required M5 gap, Fibonacci band or mandatory S close outside J. Any return to Y before activation or earlier consumption of T kills the idea. The candle M must complete first. A trade at K earlier inside M cannot serve as a retest. Record a return that occurs after M ends but before activation as missed. Once active, the order follows the four-bucket lifetime, 11:00 cutoff, full objective and 2R test.

We retain the original raid extreme Y for comparable protection. A stop just through the far edge of the breaker is a plausible alternative with a smaller denominator and different gap exposure. Keep it outside the primary proposal.

## A practical difference between two retests

The invented sequence has low J = 1220 and an intervening up candle with low 1250 and high K = 1320. S reaches Y = 1180, then M closes 1390. The first available order after publication is **1320 ask**, with **1179 bid** stop and **2000 bid** objective. A later ask of 1330 fills [A's](A.md) already active 1340 order yet misses this one. Alternatively a quick drop directly after M can fill F while A still awaits a third candle. The latter event may prevent A's gap from ever forming.

In the reversed sequence J = 1780, the down candle is [1680,1750], Y = 1820 and M closes 1610. The return permits **1680 bid**, protection **1831 ask** and objective **1010 ask**. The entry comes from the low of that candle. A sale at its midpoint 1715 would be another order.

## An important correction to the comparison

The closest structural analogue is [Mayne B](../../trader-mayne/strategies/B.md) because it too uses a smaller failure and recovered intervening swing. It adds an H4 location, specific candle selection, an initial close beyond the smaller reference and a depth test. [Mayne C](../../trader-mayne/strategies/C.md) instead needs the **whole H4 area** to fail. It can take the other side of the earlier thesis. The broader meaning of breaker in that guide cannot erase the specific sequence in this lesson.

Compare the intersection with A on the same morning map. Record which K candles fail color, which shifts lack force, which turns lack a qualifying gap and which retests happen before an order exists. The difference between F and A changes selection, delay and price, so it cannot establish the isolated value of a breaker. A large share of missed strong continuations or repeated failures through the area would weaken this translation.
