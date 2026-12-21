# Five decisions on invented prices

[Guide](README.md) · [Definitions](RULES.md) · [Cash calculations](EXECUTION.md) · [Acceptance cases](VERIFICATION.md)

These are fabricated chart and quote examples for checking the written specifications. Integers are points above 1.10000, so 1460 means 1.11460. A spread of ten points is one pip. Reflect a bid price x as 3000 − x for the opposite direction. Reverse the order of reflected extrema and add the new spread to the reflected bid to get the ask. Never reflect the original ask as though it were the new ask.

Assume adequate prior history, no conflicting trades, valid clocks, ordinary open sessions and no unlisted invalidation or earlier executable event. All times are UTC unless London or New York is stated. One-second publication lag and two-second processing are assumptions. These examples show paths through a policy. They contain no recorded trade or empirical outcome.

## 1. Weekly failure versus buying the wick

The [A setup](strategies/A.md) has prior levels 1100 and 1900. The weekly chart opens at 1400, prints 1650, runs to 1050 and closes at 1150. At 1050 a breakdown still looks plausible. The move back above 1100 is essential. Even a Friday quote of 1150 seconds before the close does not settle the matter.

After the week's close is known, assume the first valid next-week quote is 1140/1150. The base buyer pays 1152. Chart protection at 1049 is 103 points below the entry. There are 748 points to 1900. The reflected sale at bid 1860 receives 1858, protects at ask 1961 and seeks ask 1110. The favorable distance is the same. A first bid below 1100 on reopening would instead cancel the long before it took risk.

## 2. One H4 area, two different confirmations

### Before the first return to the area

The original trend is up. A swing low of 850 precedes H at 1650. A later swing low R at 1000 is still intact before J. All were confirmed with the required neighboring bars. The last down candle before J opened at 1350, reached 1380, fell to 1150 and closed at 1200. J opened at 1200, stayed above 1000, reached 2000 and closed at 1750. Its right-hand neighbor had high 1800, low 1510 and close 1690. No intervening bid returned to 1380. Assume J's high was confirmed well before the child sequence and the map has not expired.

Thus T is 2000. The block 1150–1380 lies below the midpoint 1500. The buy OTE interval is 1214–1382. The two areas overlap from 1214 through 1380. A future low can be in one area and outside the other.

### Fifteen-minute chart

| M15 start | Open | High | Low | Close | What becomes available later |
| --- | ---: | ---: | ---: | ---: | --- |
| 08:00 | 1510 | 1530 | 1440 | 1450 | Left neighbor for the low |
| 08:15 | 1450 | 1450 | 1400 | 1420 | L candidate |
| 08:30 | 1420 | 1460 | 1410 | 1450 | Bullish candle at K. Confirms L |
| 08:45 | 1450 | 1455 | 1420 | 1435 | Confirms K |
| 09:00 | 1435 | 1442 | 1415 | 1425 | Neither L nor K has been spent |
| 09:15 | 1425 | 1430 | 1290 | 1320 | S takes L and enters the block. Depth 71% |
| 09:30 | 1320 | 1540 | 1310 | 1510 | First subsequent close above K |

K was fixed before the 09:15 visit. The two intervening M15 candles closed down. S is a decline, so the 08:30 candle is the last bullish one immediately preceding that series of down candles. At 09:30:01 the sweep low is known. There is no buy yet. At 09:45:01 the reversal close becomes available. [B](strategies/B.md) and B50 may request the same price of 1460. The narrower test is applied to 1290, **not to the fill**.

### Five-minute chart within those candles

Assume the last three highs of the 08:30 interval were 1445, 1452 and 1460, with the last one containing the 1460 high. Its next neighbor confirms the pivot. All subsequent M5 highs through the candle starting at 09:30 decline or remain below that reference. The M5 hurdle coincides with the M15 hurdle in this example. They need not agree elsewhere.

| M5 start | Open | High | Low | Close | Absolute body |
| --- | ---: | ---: | ---: | ---: | ---: |
| 08:45 | 1450 | 1455 | 1438 | 1440 | 10 |
| 08:50 | 1440 | 1452 | 1426 | 1430 | 10 |
| 08:55 | 1430 | 1448 | 1420 | 1435 | 5 |
| 09:00 | 1435 | 1442 | 1420 | 1425 | 10 |
| 09:05 | 1425 | 1439 | 1415 | 1435 | 10 |
| 09:10 | 1435 | 1436 | 1417 | 1425 | 10 |
| 09:15 | 1425 | 1430 | 1370 | 1380 | 45 |
| 09:20 | 1380 | 1390 | 1310 | 1320 | 60 |
| 09:25 | 1320 | 1340 | 1290 | 1320 | 0 |
| 09:30 | 1320 | 1360 | 1310 | 1330 | 10 |
| 09:35 | 1330 | 1530 | 1320 | 1500 | 170 |
| 09:40 | 1500 | 1540 | 1480 | 1510 | 10 |

Read in groups of three. The four groups reproduce the M15 bars starting at 08:45 through 09:30. During the 09:15 candle price first reaches the area. The ten bodies before 09:35 have median 10. The 09:35 bar is the first close past K, and its body and close meet the impulse rule. A return to a gap is only a possibility until 09:40's candle completes. The gap now spans 1360–1480. [D](strategies/D.md) proposes 1420. Its structural stop reference is still the 1290 low, not the 1320 low of the displacement candle.

### Observe the quotes in order

| Time | Bid | Ask | Decision |
| --- | ---: | ---: | --- |
| 09:45:01 | 1510 | 1520 | Both publications known. No order yet |
| 09:45:03 | 1505 | 1515 | Exactly two seconds later. No activation on equality |
| 09:45:04 | 1504 | 1514 | B, B50 and D may activate independently. Still no fill |
| 09:46:00 | 1460 | 1470 | Bid reaches B's limit but the ask is too high |
| 09:46:02 | 1450 | 1460 | Ask fills B and B50 at 1460 |
| 09:47:00 | 1420 | 1430 | D has a chart touch only |
| 09:47:04 | 1410 | 1420 | D can fill at 1420 |

This is one original H4 opportunity, two different entry policies and an extra comparison. No new order is placed in B because D has also qualified. On a branch where 1450 is the low and price rises to T, D never fills. On a branch which gaps through the stop after all orders are active, trading both would increase shared downside.

For the reflected sale, the H4 interval is 1620–1850. The M15 sweep reaches 1710 and the turn closes at 1490. B sells at bid 1540 and D at bid 1580. Effective protection for both is ask 1721. The objective is ask 1010. A bid-chart crossing can therefore lead to a different fill time in the reflected version.

## 3. A separate failure of an older block

The [C chapter](strategies/C.md) gives two different maps with the **same** original 1150–1380 block. In the first, R = 1000 remains the nearest untouched low. F reaches 1030 and closes at 1070. A short at 1150 has only 140 points to ask 1010 against 241 of risk. Reject it.

For the second, use another history in which R = 500 and T = 2500. That older upward move also has a midpoint of 1500. The rise has left no nearer intact low below 1150. On first return F opens at 1520, reaches 1540, drops to 930 and closes at 980. Its 540-point body occupies 88.5% of the range. The preceding median is 170. Its close is inside the bottom quarter. Neither R nor T was reached.

After timely publication and activation with a ten-point spread, a rally to bid 1150 gives a sale. If bid first drops to 500 before activation the sale is unavailable. The reflected buy order is at 1850 and still needs the ask to reach it. C cannot choose the second map after seeing the first fail.

## 4. A timed range and a false move

Use London civil time. [E](strategies/E.md) observes an overnight range of 1200–1600 within the allowed 450 points. The prior day's 900–2100 range closed high at 1800. A brief fall below 1200 to 1180 closes back at 1210. The first eligible close above that bar's 1230 high is 1238. At 1240/1250 the purchase pays 1252. Stop 1179 and destination 1600 leave 348 points for 73 at risk. A wider spread or late confirmation can remove the opportunity. The sale mirror enters at 1758 and targets ask 1410.

If the next candle opened at 1210, printed both 1170 and 1600 and closed at 1238, a retrospective chart still shows a strong recovery. E has already failed both its range and available-target checks. The early control could have had an active position, but a candle alone cannot tell whether its stop or target came first. Preserve that ambiguity.

## 5. What the illustrations prove

Arithmetic can establish which events should occur in an invented sequence. It cannot establish that these events occur often enough in a qualified source, that a broker would fill all orders or that the net result would be positive. See the [manual checks](VERIFICATION.md) and [future evaluation](STUDY.md).
