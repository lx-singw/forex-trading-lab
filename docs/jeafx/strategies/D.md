# JEA-D · A weekly plan with a daily zone and an intraday trigger

[Research guide](../README.md) · [Calendar and geometry](../RULES.md) · [Execution](../EXECUTION.md) · [Historical eligibility](../STUDY.md)

**Question.** Can a weekly direction and an untouched daily location provide enough room for a trade after waiting for a four-hour turn and an hourly retest? The slower horizon trades fewer opportunities for more exposure to financing, market closures and changes in the economic backdrop.

## What the swing guide supplies

The [swing guide](https://jeafx.com/wp-content/uploads/2025/02/jeafx-swing-trading-strategy.pdf) separates weekend preparation from weekday execution. Its five steps cover weekly direction, daily refinement, lower-timeframe confirmation, trade management and exits. It discusses a small watchlist, low trading frequency and aiming for at least three times initial risk. The [systems lesson](https://jeafx.com/lesson/building-trading-systems-2/) gives a compatible example with the four-hour chart used for location and one- or four-hour confirmation.

There are several choices. The daily discussion allows trades within a larger move, including a shorter move before an intended reversal. One management illustration moves the stop. The final section warns against moving it. A separate example includes partial exits. The [source audit](../SOURCES.md) records these differences. The primary lab interpretation is deliberately simple.

- Trade only with the last complete weekly direction. No intermediate countertrend position.
- D1 chooses an actual supply or demand interval. H4 must show the correction turning. H1 must then revisit and hold the broken H4 level. Requiring both in that order is our choice.
- Use the far side of the daily zone for the structural stop. Keep the selected target and initial stop unchanged, both for the entire position. At least 3R gross room is required at the actual proposed fill. There is no automatic profit at 3R if the chosen target is farther away.

## Weekly review card

At the last scheduled close of a venue week, wait for publication of its last D1 bar and the complete W1 bar. Use the later publication as the review event. Record the source calendar, closing bid and all pivots available then. If that information cannot be established before the next session opens, skip the week and report the delay. The first funded review must be after the scoring boundary.

| Decision | Long | Short |
| --- | --- | --- |
| Weekly context | Last two highs and lows rising, last complete weekly close above protected low P | Last two falling, weekly close below protected high P |
| Daily candidates | Fresh demand wholly above P and below the week's closing bid | Fresh supply wholly below P and above the week's closing bid |
| Selection | Highest near edge, then latest separation, then ascending identity | Lowest near edge, then latest separation, then ascending identity |
| Objective | Nearest untouched D1 supply above the weekly close | Nearest untouched D1 demand below the weekly close |
| Protection | One tick below D1 demand | One tick and the frozen spread above D1 supply |

Use the four-bar catalogue definition. D1 locations do not also require a weekly gap or separate daily structural break. A drawing of a nested zone on an unfinished weekly candle would use unavailable information. Freeze one daily area and one target per pair. If this choice fails later gates, do not substitute the next zone. A review is a decision, not an advance order at Friday's closing price.

Unvisited areas can be considered at the next review if still eligible, with a new weekly decision ID and the **same underlying D1 origin ID**. A contact or a gap through the zone consumes the underlying ID permanently. Multiple weekly reviews of the same unused area are related. Report both unique origins and review counts.

## From a weekly plan to an hourly decision

1. Beginning at the next scheduled open, track every bid. The first return must land inside the planned daily interval during a full H4 bucket. An opening jump through it or a touch in a truncated child bucket consumes the setup without an entry. A daily close breaching the protected weekly level, a touch of the objective, or a close past the daily far edge on H4 cancels remaining work.
2. Freeze the latest opposing H4 pivot k from bars known before the contact bucket t starts. Require two descending highs for a buy or two ascending lows for a sale and no intervening close through the latest one. For a buy require k strictly above the daily zone. For a sale require it strictly below. A close already through k on t fails the separate-turn rule.
3. Use the first of the next six complete H4 closes strictly beyond k towards the weekly direction. Call it c. An equal close or a wick cannot confirm. The condition expires at the approaching weekly close even if six bars have not elapsed. Do not search for a smaller, more convenient pivot.
4. After c is published, consider only the next four H1 buckets that start at or after that publication. A bid return to k from the end of c before the first eligible bucket is a missed retest. In the first eligible bucket that trades to or through k, require a long to close strictly above k or a short strictly below k. A first failed retest ends the attempt. Require at least one observed bid at or below k for a long, at or above k for a short. A move entirely inferred during a missing interval supplies no evidence.
5. Take the first eligible market quote after the H1 publication plus the common delay, inside the following contiguous H1 bucket. Require the bid still on the confirmed side of k, an intact objective, no bid at or past the chart stop boundary from the end of the H1 retest bar through the attempted quote (one tick beyond the daily far edge, without using a future spread), and at least 3R from the slipped entry to the translated target. A spread or margin failure consumes the attempt. A scheduled closure between confirmation and entry also ends it. Cancel all unfilled work at week's end.
6. A held trade can cross weekends and later review dates. Continue charging financing and checking the first reopening quote. No second reservation, extra entry or replacement stop. An opening beyond the stop can lose substantially more than planned. Partition liquidation overrides the intended holding horizon.

## Worked long and short

Use invented bid ticks above 1.10000 with q = 0.00001. The completed weekly swings have risen, the last protected low is 950 and the review bid is 1500. The nearest eligible daily demand is [1050, 1160] and daily supply begins at 2100. All were known before Monday. Assume the first visit occurs on a normal Wednesday, before any relevant deadlines. H4 highs 1370 and 1240 were already confirmed before t.

| UTC bucket | Bid observations | Decision when available |
| --- | --- | --- |
| H4 04:00–08:00 | Open 1180, high 1210, low 1080, close 1170 | First contact at demand. The last opposing H4 high k = 1240 still stands. |
| H4 08:00–12:00 | Open 1170, high 1300, low 1165, close 1265 | Turn through k. Assume publication at 12:00:01. |
| H1 12:00–13:00 | Range 1250–1310, close 1290 | Already in progress at publication. No touch of k. |
| H1 13:00–14:00 | Open 1290, high 1300, low 1230, close 1270 | First eligible retest. Close above 1240. |
| Later eligible quote | 1270/1280 | A market buy incurs two ticks of assumed slippage. |

Entry **1282 ask after slippage**, stop **1049 bid**, final **2100 bid**. Distance is 233 ticks, gross reward 818, or about 3.51R. At 3R, bid 1981, a position can still give back its gain. The fixed policy has not exited. If the target had been 1900 instead, 618 ticks of room would be less than 699 required. The account would remain flat even if price later rallied.

For the **short** reflect all bid values using `3000 − level`, swapping high and low. Protected weekly high 2050, daily supply [1840, 1950], hourly retest level 1760, objective at bid 900. After confirmation, quote 1730/1740 gives **1728 sell**, **1961 ask stop**, **910 ask target**. The gross distances again equal 233 and 818 ticks.

## Where a slow system can mislead

- One weekly idea can lead to several days of correlated observations. Daily marks are useful for account comparison but are not independent trades. Report review count, unique daily zones, completed trades and independent calendar blocks separately.
- A large nominal reward can accumulate enough financing or suffer a reopening gap to change the sign of a small gain. Reconcile each charged night and report weekend exposure.
- A selective swing rule on EURUSD may produce too few observations. Do not lower the validation threshold after seeing that. A five-pair watchlist would require symbol-specific schedules and costs, a common capital limit and a new study budget.
- Economic narratives, scheduled news and discretionary contingency exits are deliberately unmodeled. A later macro test would need release vintages and information available at the weekly decision. A revised data series cannot be substituted for that evidence.
