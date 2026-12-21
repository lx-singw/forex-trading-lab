# A · Four-hour pullback to a fifteen-minute order block

[Guide](../README.md) · [Shared chart rules](../RULES.md) · [Source audit](../SOURCES.md) · [Execution](../EXECUTION.md) · [Compare B](B.md)

**Question.** Once the smaller decline has turned inside a larger rally, does waiting for price to revisit the candle before the surge improve net returns enough to pay for missed entries? Reverse the directions for a sale. This is a limit entry. A fast continuation without a retracement earns nothing.

**Source boundary.** The [published plan](https://comlucro.com.br/videos/complete-smart-money-trading-plan-step-by-step-for-success/) at 09:38–10:35 supplies the confirmation, gap, block and bullish spread adjustment. Its EUR/USD example at 12:57–14:34 also shows why an anticipated sell can disappear. The [later block lesson](https://www.youtube.com/watch?v=SbzmX4MFWSE) adds freshness and structure tests. The candle selection, single attempt and price conventions here are lab decisions.

## Reading the setup

| When | Long | Short |
| --- | --- | --- |
| Higher chart arms | Rising H4 pivots, close above prior high, fresh bullish H4 gap | Falling H4 pivots, close below prior low, fresh bearish H4 gap |
| First visit t | M15 returns to the gap with lower child highs | M15 returns to the gap with higher child lows |
| Reversal c | Later M15 close above the frozen lower high K | Later M15 close below the frozen higher low K |
| Move into c | A bullish three-candle gap exists on the confirmed leg | A bearish three-candle gap exists on the confirmed leg |
| Resting price on bid chart | High of the selected bearish candle | Low of the selected bullish candle |
| Executable entry | Buy limit at chart level plus the frozen spread | Sell limit at the chart level |
| Protection and objective | Stop below U, final target T on bid | Stop above U, final target at T adjusted to ask |

A liquidity sweep at the first visit supplies a diagnostic flag. A/B do not require it. C has its own compulsory sequence.

### Exactly which block?

1. At confirmation c take the **newest** qualifying directional M15 gap on the U-to-c move as specified in [the common rules](../RULES.md). Require freshness through c. No gap routes the chart to B's test.
2. Identify the gap's middle candle. Search backwards from the candle immediately before it to the bar of U inclusive. Pick the first candle with close below open for a long, above open for a short. Skip dojis. If none qualifies, record `NO_BLOCK`. Do not look on the other side of U.
3. Use its whole wick-to-wick interval. For longs the block high must be at or below the bottom of the gap. For shorts the block low must be at or above the top of the gap. Reject overlap beyond that boundary. Require that the middle candle closes beyond the block in the trade direction.
4. The departure candle can itself trade within the block. Starting with the gap's **third** candle, any bid touch of the block through c disqualifies it. A bid jump to the far side also fails. Reject stale blocks, even when CHoCH eventually arrives. No older substitute, switch to B or second order on the same impulse.

This deliberately narrow association makes “caused the gap” auditable. It cannot identify resting institutional orders. A body-only block or entering the gap at its midpoint changes the hypothesis.

## Worked chart, both directions

All numbers are invented. One chart unit is one tick of 0.00001 above a reference of 1.10000, so 1095 means 1.11095. Times are bar starts on a hypothetical ordinary UTC trading day. Context is supplied here to isolate the entry calculation. The [verification cases](../VERIFICATION.md) test context separately.

Assume confirmed H4 rising structure with P = 850, T = 1450 and a fresh gap [970, 1050]. On M15 two recent highs fall from 1180 to K = 1110. No prior close has broken K. The latest intact low J is 1060, just above the untouched gap. After arming, the eligible tape first enters the zone in t.

| M15 | Open | High | Low | Close | Knowledge after publication |
| --- | ---: | ---: | ---: | ---: | --- |
| 09:00, t | 1080 | 1085 | 1000 | 1065 | First touch and sweep below 1060. The candle closes back above J. |
| 09:15 | 1065 | 1105 | 1005 | 1100 | Bullish push. K is still intact. |
| 09:30, c | 1100 | 1160 | 1095 | 1140 | First close through K. Third low 1095 exceeds first high 1085. |

At 09:45 the last bar has ended. It still needs publication and processing. The gap is [1085, 1095]. The latest bearish candle before the middle candle is t, whose block is [1000, 1085]. The last bar leaves it untouched. Even if a quote traded at the entry before the signal became available, that quote cannot fill this trade.

Assume the first eligible activation quote is 1140 bid and 1150 ask. Freeze ten ticks of spread. The limit is **1095 ask**, the stop **999 bid**, distance **96 ticks**, first exit **1287 bid** and final exit **1450 bid**. A later quote at 1084/1094 passes through the limit. Under the draft convention it fills at 1095. A subsequent return to 1000 bid narrowly avoids the stop. A move to 998 triggers an exit at the worse executable price with slippage.

**Mirror check.** Reflect every bid level around 1200 by taking `2400 − level` and swapping the high and low fields. The downtrend now has P = 1550, T = 950, K = 1290 and a gap on the M15 turn at [1305, 1315]. The bullish block's low is 1315. With spread ten, sell at **1315 bid**, stop **1411 ask**, first exit **1123 ask**, final **960 ask**. A wider ask alone can trigger the short stop. The [Portuguese article](https://comlucro.com.br/smart-money-concepts/plano-completo-de-trading-com-conceitos-de-smart-money-passo-a-passo/) gives conflicting short placement cues. This bid-based mirror is a testable interpretation.

## What can go wrong

- The apparent block was only identifiable **after** price revisited it. Record the earlier touch, never a historical fill.
- An impressive surge leaves no retracement. Count the expiry and zero contribution per opportunity.
- A new gap exists but has no fresh opposing candle. Count a rejected A and an ineligible B. This is a real third outcome in the A/B classification.
- The block entry is so deep that a fill disproportionately selects failed moves. Compare the proportion reaching T before fill, stop frequency after fill, elapsed time to fill and net return per parent setup. A high filled-trade win rate alone cannot answer the question.

A useful future control would keep the **same gap-present** reversals and replace only the location of the resting order. Comparing A to B alone changes both the price and the population. No such extra variant is included in the proposed primary run.
