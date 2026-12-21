# One chart, three different entry decisions

[Guide](README.md) · [Definitions](RULES.md) · [Position arithmetic](EXECUTION.md) · [Cases to verify](VERIFICATION.md)

This is a fabricated teaching example. The integers denote points **above 1.10000** on an EURUSD-like five-decimal quote. Thus 1100 denotes 1.11100. Times are UTC on a hypothetical fully open weekday. All histories and account conditions stated as given are assumptions. There are no market observations, simulated returns or reconstructed claims about Marco in this exercise.

## A map before the move

| Bid level | Why it matters | When it first matters |
| ---: | --- | --- |
| 1600 | T, a previously untouched high and eventual objective | Before the H4 origin opens |
| 1180 | K, first confirmed child high | After the right M15 neighbor |
| 1100 | L, pullback level that appears to hold | After its own right neighbor |
| 1060 | E, previously untouched H4 low | Before the origin opens |
| 1040 | Z, upper edge of the smaller block | Only when the origin and child sequence are complete |
| 1000 | Y, outer low and pre-entry failure level | From publication of the H4 origin |
| 999 | Long protective stop if a trade is accepted | Effective at the actual fill |

The intended destination is above all the activity. Read down the table to see why it is possible to reach L and never reach Z. The same fall can produce an early buy, a later buy or no buy depending on the policy. The chart bid, submitted price and eventual cash result belong in different columns of any future record.

## 1. Establish what was knowable

Assume the full warmup is available. The last eight eligible H4 high/low pairs before the origin, oldest first, are 1450/1220, 1500/1150, 1600/1110, 1490/1090, 1450/1060, 1400/1100, 1320/1080 and 1250/1070. The third high and fifth low exceed their neighbors in the required directions. Both were confirmed well before the origin. No intervening touch or closer surviving level exists. The last bid was 1140.

The 04:00–08:00 H4 origin opens at 1140, reaches 1170, drops to 1000 and closes at 1140. The first eight M15 bars stay above 1060, supply the high and end at 1090. Three consecutive children establish the smaller interval.

| Child | Start | Open | High | Low | Close |
| --- | --- | ---: | ---: | ---: | ---: |
| P | 06:00 | 1090 | 1100 | 1040 | 1050 |
| Q | 06:15 | 1050 | 1080 | 1000 | 1070 |
| N | 06:30 | 1070 | 1110 | 1055 | 1100 |

The other five children remain above 1040 and no higher than 1170. Q alone supplies the outer low. N separates from the block. E has been crossed and the larger close recovers. Only now is [C's proposed block](strategies/C.md) available. A hypothetical buy during Q would have used the future.

Suppose finality is established at 08:00:01. The 08:00 bucket is already under way. Keep watching it for invalidation and block touches. Its bid stays between 1120 and 1160 and ends at 1140. Use 08:15 as the first complete child for selecting swings. Parent expiry stays at 14:00, independent of publication delay.

## 2. Observe the smaller move

| Start | Open | High | Low | Close | Decision after publication |
| --- | ---: | ---: | ---: | ---: | --- |
| 08:15 | 1140 | 1160 | 1130 | 1150 | Left neighbor only |
| 08:30 | 1150 | 1180 | 1145 | 1160 | Candidate high. Still unknown as a swing |
| 08:45 | 1160 | 1172 | 1120 | 1130 | Confirms K at 1180 |
| 09:00 | 1130 | 1140 | 1100 | 1120 | Possible L. No order |
| 09:15 | 1120 | 1165 | 1110 | 1160 | Confirms L at 1100. S can wait for a breach |
| 09:30 | 1160 | 1190 | 1150 | 1186 | I after publication. [A](strategies/A.md) can now wait for the breach |
| 09:45 | 1186 | 1196 | 1155 | 1170 | Stays well above the defense band |
| 10:00 | 1170 | 1192 | 1112 | 1184 | F after publication. [B](strategies/B.md) now has an extra defense |

For this example each publication occurs one second after its interval ends. No relevant crossing occurs on those events. At 09:30:01 L is known. I requires a subsequent close, so the interval already in progress is eligible. The break is learned at 09:45:01. The 09:45 bar starts too early to supply F even if its low were different. The defense is known at 10:15:01. The band is [1100,1120]. A low of 1112 and a close of 1184 qualify. C already knows Z but must still see the trap and its first touch.

## 3. Follow actual quote sides

Assume the following times apply to both source and receipt with known ordering. Omitted updates are covered, stay inside the relevant bounds and supply no earlier decision quote. Between 10:15 and 10:16 price declines without reaching L early. Each policy has its own free account.

| Time | Bid | Ask | What can now happen |
| --- | ---: | ---: | --- |
| 10:16:00 | 1100 | 1110 | Equality at L, no breach |
| 10:16:01 | 1099 | 1109 | U. S, A and B start processing. C observes |
| 10:16:03 | 1097 | 1107 | Exactly two seconds, still too early |
| 10:16:04 | 1096 | 1106 | S, A and B can buy at 1108 with base slippage |
| 10:20:00 | 1040 | 1050 | W. C starts processing while the earlier buyers have open losses |
| 10:20:03 | 1036 | 1046 | C can buy at 1048 with base slippage |

All four policies observed one opportunity. There are three identical early decisions and one deeper decision. No take-profit, stop or subsequent direction was needed to classify any of them. Quoting a win rate here would be meaningless.

## 4. Reflect the sale correctly

Reflect **bid** values by subtracting each from 2600. In a bar, exchange the reflected extrema so that high remains high. Add the spread to each new bid to obtain the new ask. Reflecting the ask without changing sides would create an inverted quote.

| Feature | Purchase | Sale |
| --- | ---: | ---: |
| E, Y, T | 1060, 1000, 1600 | 1540, 1600, 1000 |
| Z | 1040 | 1560 |
| K, L | 1180, 1100 | 1420, 1500 |
| I close | 1186 | 1414 |
| F near extreme and close | 1112, 1184 | 1488, 1416 |
| U bid | 1099 | 1501 |
| S/A/B decision | 1096/1106 | 1504/1514 |
| C decision | 1036/1046 | 1564/1574 |

Gross distances match under the constant ten-point spread and identical slips. The short ask stop at 1611 reflects both the boundary and the fixed spread conversion. Different financing rates or a changing spread can break the cash symmetry. See the [calculation table](EXECUTION.md).

## 5. Change one observation at a time

These are alternative invented paths, never additional observations in one sample.

| Change from the original | First effect | What remains comparable |
| --- | --- | --- |
| Cap all later M15 closes through U at 1180, preserving the swings | No I | S can act. A, B and C pass |
| Change F low from 1112 to 1121 | No defense within twenty points | S and A can buy. C can still wait for the deeper level |
| Change N low from 1055 to 1040 | No separation at formation | C loses its block. The earlier triggers remain possible |
| Let price turn at 1041 and return through K | No block touch before cancellation | A and B had a chance. C stays flat |
| At 10:16:02 let bid return to 1100 | The early opportunity disappears in processing | C can still wait provided K has not been reached |
| Let the bid jump from 1100 to 1038 at U and remain there for the delay | U and W share one quote | All paths with the required prior evidence can attempt at the same later quote |
| Instead jump directly from 1100 to 995 | Outer invalidation wins while flat | No fill at either theoretical boundary |
| After entry gap to 900/915 | Protective exit uses the observed side with adverse slip | Both long positions can lose more than estimated |

### An ambiguity a candle cannot resolve

After I and F, consider a candle opening at 1150 with high 1600, low 1030 and close 1140. It could reach T first, retiring the entire plan. Or it could spend several seconds below L and inside the block, allow purchases, then trade to T. A third path could flick below both entry levels too quickly to fill. The four candle values agree. The opportunities and liabilities differ. This is why an OHLC count cannot answer the execution question.
