# JEA-B · Confirm the turn, then wait for a second price

[Research guide](../README.md) · [Chart definitions](../RULES.md) · [Execution](../EXECUTION.md) · [Direct entry on the same zone](A.md)

**Question.** When price first reaches four-hour demand or supply, does waiting for a change in the fifteen-minute trend and a retest of the new base improve the outcome after missed moves and costs?

The word *second* refers to **another price area**. The original H4 zone has been used. B waits for the first revisit of the M15 base that emerged from the turn. It never gets a second try at A's entry.

## Published support

- [JeaFx's reversal article, sections 3 and 4](https://jeafx.com/mastering-market-reversals-a-straightforward-guide/) advocates evidence of a change in the smaller trend at a relevant level.
- [Example 6](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=7) illustrates an hourly confirmation at H4 demand. [Example 11](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=12) mentions fifteen-minute confirmation and an additional thirty-minute opportunity.
- The [entry class](https://www.youtube.com/watch?v=ynUExO5vCeU) presents confirmation separately from risk entry. No public rule found makes the exact following sequence mandatory across all his trades.

The lab uses one M15 interpretation. Switching to M30 or H1 when M15 fails, taking both entries or moving to a five-minute replay after the fact would give B extra chances that A never receives.

## Confirmation test

1. Begin at precisely the same H4 parent and D1 target as [A](A.md), before either account accepts a trade. Wait for the first recorded in-zone bid. A jump through the entire parent before B can see an in-zone quote retires B. Never infer that intermediate prices traded.
2. Call the M15 bar containing that first visit t. It must start after parent availability. Use only pivots confirmed and published before t starts. A buy needs two descending M15 swing highs, a sale two ascending swing lows. The more recent level is the smaller break threshold **k**. Since its center, no earlier M15 close may have crossed k towards the planned trade. Check the most recent pending publication for integrity when t becomes final.
3. For a buy require t to close at or above the parent far edge and at or below k. For a sale require at or below the far edge and at or above k. A wick through k is insufficient. A close through k on t is too early. Keep k fixed.
4. Let c be the first **later** M15 close strictly through k in the intended direction within t+1 through t+8. Demand the two consecutive base candles immediately before c lie at or after t. Thus t+1 cannot support this four-bar construction. A break there consumes the attempt as `EARLY_BREAK`. Do not skip it and search for a later break.
5. Apply [the formation test](../RULES.md) on b1 = c−2, b2 = c−1, d = c and e = c+1. Require the two-bar base interval to overlap the original H4 interval by at least one tick of width. It may extend beyond the parent. Require the break through k and the separation bar. No additional continuation trend is required on M15. If c is bar eight, the ninth bar can finish separation, subject to the earlier parent deadline.
6. After e publishes and the common delay elapses, attempt a single limit at the new base's near boundary. Reject a revisit before activation. Wait through the first continuous bid visit only, and expire no later than the end of the fourth full M15 bar after e. Use the child far edge for the stop and the original daily objective. Retain the parent's deadline and cancellation rules.

The smaller stop can make the indicated payoff look attractive while raising costs relative to risk. Reject the trade if the intended M15 levels cannot be supported. Never substitute the H4 stop after seeing a near miss.

## Walk through the same H4 opportunity as A

Use A's [980, 1080] H4 demand, K = 1200, P = 930 and T = 1600. All prices are invented integer ticks above 1.10000. On the following ordinary trading morning assume the last two M15 highs, 1190 and 1140, were confirmed before 06:00. At 06:00 the smaller k is therefore 1140. No earlier visit has occurred. The 1120/1130 approach quote in A comes before 06:00. The remaining four quotes in its table occur inside t.

| M15 start UTC | Open | High | Low | Close | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| 06:00, t | 1090 | 1100 | 1030 | 1050 | A can fill. B records the contact. |
| 06:15 | 1050 | 1095 | 1040 | 1080 | Base width 70, with 50 ticks of overlap with H4 |
| 06:30, c | 1080 | 1190 | 1060 | 1170 | First close above k. The 90-tick body exceeds the 70-tick width. |
| 06:45, e | 1170 | 1210 | 1120 | 1190 | Low 1120 stays above 1100. Earliest formation end is 07:00. |

With a later activation quote of 1190/1200, rest a buy at **1100 ask** with **1029 bid** protection and **1600 bid** target. A quote of 1090/1100 fills. The 71-tick distance and 500-tick objective give about 7.04 gross R. This is the available geometry, not an observed gain. If price instead runs straight to T, B records zero P&L on that parent. A may already have a profitable trade.

**Short mirror.** Reflect child bids with `2400 − level`, swap highs and lows and retain a ten-tick spread. Parent supply is [1320, 1420], child supply [1300, 1370], k = 1260. A close at 1230 clears k. The next high of 1280 leaves the new supply untouched. Sell at **1300 bid**, stop **1381 ask**, exit **810 ask**. Initial distance is 81 ticks. The reference prices differ from A even though both signals have the same parent.

## Contradictory-looking cases

| Observation | Treatment |
| --- | --- |
| H4 price turns without ever touching the zone | Neither branch can invent a first visit |
| Price reaches A's limit before the smaller close | Only A can fill then |
| First break has no compact base, a later one looks perfect | B is finished on this key |
| e touches the prospective child zone by one tick | Failed separation. No earlier limit |
| H4 touch occurs while B's account is occupied | Keep chart observations. Only the actual B activation attempt consumes the slot check. |
| B wins while A is stopped by a gap | Record the loss and the separate valid B outcome. Never claim confirmation could have cancelled A retrospectively. |

## What would count against confirmation?

Compare B minus A on **all common parent keys** and on aligned account days. Report how many losing A entries B avoids, how many profitable A entries B misses, the delay to a confirmed opportunity and the change in spread relative to stop distance. A higher hit rate on B's fills can coexist with lower account returns. A new study isolating information value alone would need identical stop geometry and execution timing for both branches. The present comparison measures the complete policies.
