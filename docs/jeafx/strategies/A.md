# JEA-A · Direct entry at the first return

[Research guide](../README.md) · [Chart definitions](../RULES.md) · [Order and risk rules](../EXECUTION.md) · [Compare B](B.md)

**Question.** Does a limit placed before the first revisit of a fresh four-hour zone earn enough when it works to offset buying into a continuing decline or selling into a continuing rise?

The term *risk entry* describes the decision to commit before seeing a lower-chart turn. It does not mean increasing the amount risked. A and B use the same planned risk ceiling.

## Source and interpretation

[JeaFx's zone guide](https://jeafx.com/wp-content/uploads/2024/03/Supply-Demand-Cheat-Sheet.pdf) connects the chosen area to the movement through a prior swing. The [first higher-timeframe example](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=2) describes a limit from four-hour demand in an uptrend with daily supply as the objective. His [entry techniques lesson](https://www.youtube.com/watch?v=ynUExO5vCeU) distinguishes risk and confirmation examples at 04:44 and 08:51.

Those sources make a direct limit a reasonable research hypothesis. They do not dictate two base bars, the exact edge, a two-second delay, a one-tick buffer, a fixed reward floor or a lifetime of eight H4 candles. The lab fixes those choices before testing. The [market-efficiency lesson](https://jeafx.com/wp-content/uploads/2025/02/Market-Efficiency-PDF.pdf) suggests waiting for the relevant open range to be filled. The limit can be prepared in advance because its price lies at the origin of that range.

## Read the chart in time order

| Event | Buy | Sell |
| --- | --- | --- |
| Before departure | Rising H4 sequence ending in a higher low | Falling H4 sequence ending in a lower high |
| Departure and separation | Compact demand base below K, first close above K, next candle wholly above the base | Compact supply base above K, first close below K, next candle wholly below the base |
| Before any return | Lock the closest fresh daily supply | Lock the closest fresh daily demand |
| Activation | First eligible quote above the demand top. Reserve a buy limit at that top. | First eligible quote below the supply bottom. Reserve a sell limit at that bottom. |
| First visit | Ask must reach or pass the buy price | Bid must reach or pass the sell price |
| Invalidity and objective | Bid stop one tick below demand, bid exit at daily supply | Ask stop above supply, ask exit at translated daily demand |

There is no M15 confirmation, required sweep, Fibonacci price, fixed session of entry, trend-line filter or manual redraw. A decision made only at the close of the candle that **touched** the zone comes too late for this test.

### When the first tap does not fill

The chart is bid-based. A bid at the top of demand can register a first visit while the ask stays outside. Keep the order only through the same continuous bid visit. The first later bid back above the top cancels the unfilled buy. A move through the far edge with an ask still too high to fill also retires it. For a sale reverse the sides of the chart interval. An active order touched on its executable side settles before a price-based cancellation. A jump below a resting buy and its stop can produce both an entry and a loss on one quote. An already crossed zone discovered before activation supplies no historical fill.

## A four-bar example a reviewer can reconstruct

All prices in the four strategy cards are invented. Here a unit is one EURUSD tick of 0.00001 added to 1.10000. For example, 1080 is 1.11080. One pip is ten ticks. Assume earlier H4 lows 850 then 930 and highs 1150 then 1200, with time order high 1150, low 850, high 1200, low 930. K = 1200 and P = 930 were known before departure. No earlier close broke K. The two H4 bars immediately before b1 have lows 960 and 970 after the confirmed 930 low. This prevents 980 becoming an extra local low at separation. A fresh daily supply begins at T = 1600. Assume the active session and intact trend last throughout the example.

| H4 start UTC | Open | High | Low | Close | What is known after the close becomes available |
| --- | ---: | ---: | ---: | ---: | --- |
| 00:00, b1 | 1060 | 1080 | 990 | 1010 | A possible base has begun |
| 04:00, b2 | 1010 | 1060 | 980 | 1030 | Combined zone [980, 1080], width 100 |
| 08:00, d | 1030 | 1280 | 1010 | 1240 | Body 210 and first close above 1200 |
| 12:00, e | 1240 | 1340 | 1130 | 1280 | A 50-tick gap remains from 1080 to 1130 |

Only after e ends at 16:00, publication and the common delay can the first new quote activate A. At a bid/ask of 1280/1290 the buy limit is **1080 ask**, stop **979 bid**, final exit **1600 bid**. The initial distance is 101 ticks. Available gross reward is 520 ticks, about 5.15 times that distance. There is no guaranteed reward.

| Later observed bid/ask | Interpretation |
| --- | --- |
| 1120/1130 | Before 06:00 the next day, price has entered the open range without reaching the base. |
| 1080/1090 | First chart touch. The buy remains unfilled. |
| 1072/1082 | Still in the same visit, ask above the limit. |
| 1070/1080 | First executable touch. Model a full fill at 1080. |
| 1030/1040 | A floating loss. Neither exit has triggered. |

Replace the last two rows with 1081/1091. The first visit ends unfilled. A later plunge to 1050 cannot restore the order. The [B card](B.md) follows the original path further instead.

**Short mirror.** Subtract each original bid from 2400, interchanging highs and lows. Add a fresh ten-tick spread to each reflected bid. Supply becomes [1320, 1420], K = 1200, P = 1470, T = 800. The sale is **1320 bid**, stop **1431 ask**, target **810 ask**. That gives 111 ticks of risk distance and 510 of potential gross reward. This difference from the long is intentional. A bid chart with a buy resting at the numeric edge and a sell resting at the numeric edge has different executable geometry. Never reverse the original ask into a fictional bid.

## What to measure even if the trade loses

1. Count qualified zones, price returns and actual fills separately. Flag chart-only contacts, first-touch reversals and through-gaps.
2. Save the time from publication to first approach and distance from the limit to the daily objective. Do older zones remain competitive once opportunity count and exposure are included?
3. Separate immediately adverse fills from trades that reached a favorable level before stopping. Never remove a losing gap from the first group.
4. Compare A and B using the same original H4 keys. A can catch a turn B misses. A can also enter before B learns that the setup has failed.

A useful falsifier is that the apparent advantage disappears when the first touch must be actionable on the correct side of the spread. A secondary study could compare first and subsequent retests of the same area at matched ages. Reusing a spent zone in this primary rule would invalidate that comparison.
