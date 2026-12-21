# One morning, five decisions and three independent examples

[Guide](README.md) · [Published examples](CASEBOOK.md) · [Definitions](RULES.md) · [Clocks](CLOCKS.md) · [Cash arithmetic](EXECUTION.md)

**All quotes, candles and account events here are invented.** They are small examples for checking the proposals on paper. They contain no broker observations, historical replay or predicted returns. Each model has its own account. An attractive common ending would not be five independent observations.

## 1. The plan is older than the trade

Use points above 1.10000 on an ordinary eligible day. Add ten points for ask. Assume the evidence is complete, all prior schedules qualify, and each candle becomes final one second after its stated end. Use the two-second processing allowance. Times are in New York. Assume intervening valid observations remain clear of the relevant boundaries unless shown.

Prior session low L = 800, high H = 2000 and final bid Z = 1700. Its normalized close is 900/1200 = 0.75. The upside plan allows T = 2000. No bid has touched T since that reference session ended. Use this same initial plan in the separate C, D and E drawings.

For G, the H1 candles starting 02:00, 03:00 and 04:00 are (1100,1150,1060,1130), (1130,1270,1110,1250) and (1250,1300,1200,1280), in open, high, low, close order. The bullish space [1150,1200] first becomes known after 05:00. Assume no nearer qualifying area and no bid at 1200 or lower from then until the raid. The whole interval is below 1400, the prior midpoint. No post-formation quote is used to choose its original edges.

## 2. The final part of the morning map

Take the following M5 candles. The prior history from 06:00 is complete and makes no later candidate necessary. Times are starts, not publication times.

| Time | Open | High | Low | Close | Information after publication |
| --- | ---: | ---: | ---: | ---: | --- |
| 07:45 | 1400 | 1420 | 1340 | 1360 | Decline |
| 07:50 | 1360 | 1370 | 1310 | 1320 | First of the ten comparison bodies for M |
| 07:55 | 1320 | 1330 | 1270 | 1280 | Decline |
| 08:00 | 1280 | 1300 | 1230 | 1240 | Left neighbor of J |
| 08:05 | 1240 | 1290 | 1220 | 1280 | Candidate J |
| 08:10 | 1280 | 1300 | 1235 | 1240 | J confirmed after 08:15 |
| 08:15 | 1260 | 1320 | 1250 | 1300 | Candidate K, positive body |
| 08:20 | 1300 | 1310 | 1255 | 1260 | K confirmed after 08:25 |
| 08:25 | 1260 | 1310 | 1250 | 1300 | Not published when the snapshot freezes |
| 08:30 | 1300 | 1305 | 1248 | 1260 | Neither reference broken |
| 08:35 | 1260 | 1300 | 1180 | 1240 | S is also P, the first gap candle |
| 08:40 | 1240 | 1410 | 1210 | 1390 | M crosses K |
| 08:45 | 1390 | 1420 | 1340 | 1400 | N completes the gap |

Before 08:30 the latest confirmed low J is 1220, then the high K is 1320. A move from the 08:10 close 1240 to the next open 1260 is a change between consecutive observations. It does not create missing intervening prints. The K candle [1250,1320] qualifies as F's intervening candle. The last pre-open bid of 1300 lies inside the references.

M's ten preceding bodies are nine of 40 and one of 20. Median 40, twice that is 80. M's body 150 passes. Its range is 200 and top quarter begins at 1360. Its close 1390 qualifies. For B and F this is decision evidence. For A the third candle is still in the future.

## 3. Select quotes in event order

| Time | Bid | Ask | Interpretation under separate accounts |
| --- | ---: | ---: | --- |
| 08:35:05 | 1219 | 1229 | The breach has occurred. G's area has not traded |
| 08:35:10 | 1195 | 1205 | First G contact starts processing |
| 08:35:13 | 1190 | 1200 | First eligible G quote. Buy at 1202 after base slippage |
| 08:35:30 | 1180 | 1190 | Y eventually forms. G already has a fixed stop at 1149 |
| 08:36:10 | 1225 | 1235 | First strict recovery through J. The recovery control can now start processing |
| 08:36:13 | 1230 | 1240 | Recovery control can buy at 1242. Original G does not add |
| 08:40:30 | 1210 | 1220 | Lowest bid in M, above Y |
| 08:43:00 | 1410 | 1420 | V in B. Every following bid through M's close stays above 1320 |
| 08:45:03 | 1390 | 1400 | Exactly at the threshold after publication. No action yet |
| 08:45:04 | 1390 | 1400 | First eligible B and F activation quote. Their limits are 1267 and 1320 |
| 08:46:00 | 1340 | 1350 | N prints its low. A cannot already have bought |
| 08:50:04 | 1400 | 1410 | A can now activate at 1340. H can match it given the peer evidence below |
| 08:51:00 | 1338 | 1348 | Bid inside the gap, ask too high to fill |
| 08:52:00 | 1330 | 1340 | A and qualifying H fill. F still waits |
| 08:53:00 | 1310 | 1320 | F fills at 1320 |
| 08:54:00 | 1285 | 1295 | The midpoint comparator for B fills |
| 08:55:00 | 1257 | 1267 | B itself fills |

G's decision uses only the old gap and the quote sequence. S's final low could not have supplied its stop. B uses 1410 as V, even though 1420 appears later. F's price is older than the gap in A. A's X is 1340 and the midpoint of its gap is 1320, which happens to equal F's K here. A uses the near edge. In a second invented N with low 1350, A changes to 1350 and the midpoint to 1325 while F stays at 1320. Coincidence on the first drawing would have hidden that distinction.

**Peer evidence for H.** Assume GBPUSD's low on S is 5300 in its own local points. M and N on that pair have respective lows 5290 and 5305, with the peer finality message sequenced before EURUSD at the shared 08:50:01 publication timestamp. EURUSD's later lows are 1210 and 1340, both above 1180. The weaker pound retains H. If the GBPUSD minimum is 5300 exactly, H never activates. If the record arrives at 08:50:01.100, the same pattern is late. If initial coverage is unknowable, mark unresolved.

**Paths beyond the selection.** A reversal from an ask of 1280 without the last fill leaves B flat at expiry if no other price intervenes. A jump to bid 1100 after all fills produces losses through multiple stops. A rally to T before any retracement consumes unfilled orders and can realize a gain for G. These are alternative endings, not additional independent trials. The [cash table](EXECUTION.md) reports ordinary stop and target arithmetic conditionally.

## 4. Three other days

These histories are separate from each other and from the morning above. In particular E's quiet box has a 1200 low that would already have spent G's gap. A set of separate positive examples cannot simply be pasted into one all-confirming trade.

| Policy | Pre-existing references | Ordered bid observations | First possible market action or order |
| --- | --- | --- | --- |
| C | T 2000, 10:00 hour | First M5 triple (1370,1410,1320,1380), (1380,1510,1330,1500), (1500,1550,1450,1490) | 10:15:04 bid 1490 activates 1450. Later 1440/1450 fills. Stop 1319 |
| D | Twenty M15 bars set [1300,1450], midnight O 1380 | 00:42 bid 1451 first. 03:00 bar reaches 1260 and closes at 1390 inside, above O | 03:15:04 at 1390/1400 buys 1402 base. Stop 1259 |
| E | Four M15 bars set [1200,1350], 08:30 O 1280 | First excursion in 08:30 bar reaches 1150 and closes at 1300. 08:45 bar (1300,1410,1290,1400), ten preceding bodies median 40 | 09:00:04 at 1400/1410 buys 1412 base. Stop 1149 |

## 5. Mirror the drawings, then rebuild the asks

Replace each bid by 3000 minus that bid, reversing high and low roles. Use the same times. Add ten to the new bid for a new ask. Do not reflect the previous ask. For GBPUSD mirror about 5500, meaning 11000 minus each of its local bid points. Now the peer high of 5700 is extended to 5710 while EURUSD's high of 1820 holds. The plan's new range [1000,2200], close 1300, gives a sale and T = 1000 with target ask 1010.

| Policy | Buy price or market ask before slip | Sale price or market bid before slip | Buy stop | Sale stop |
| --- | ---: | ---: | ---: | ---: |
| A and H | 1340 | 1660 | 1179 | 1831 |
| B | 1267 | 1733 | 1179 | 1831 |
| C | 1450 | 1550 | 1319 | 1691 |
| D | 1400 | 1610 | 1259 | 1751 |
| E | 1410 | 1600 | 1149 | 1861 |
| F | 1320 | 1680 | 1179 | 1831 |
| G | 1200 | 1810 | 1149 | 1861 |

A sale's bid can hit a mirrored limit earlier than the buy's ask reached its limit. For instance at 08:51 the reflected bid is 1662. That already executes the 1660 sale under the passive convention. Matching the chart does not guarantee matching timestamps or cash. Reconcile all rows before using any observed prices.
