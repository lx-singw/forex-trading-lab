# B · Four-hour pullback with a fifteen-minute Fibonacci entry

[Guide](../README.md) · [Shared chart rules](../RULES.md) · [Source audit](../SOURCES.md) · [Execution](../EXECUTION.md) · [Compare A](A.md)

**Question.** If the smaller chart confirms the turn without creating a fresh directional imbalance, can a deep retracement into the move provide a worthwhile entry? The potential benefit is a tighter price distance to the structural stop. The costs include missed trades, greater sensitivity to spread and a possible concentration of fills in weak moves.

CL1 at 10:35–10:59 and 12:18–12:44 measures a retracement of the change-of-character move when the gap is absent. The [CL2 FAQ](https://comlucro.com.br/smart-money-concepts/plano-completo-de-trading-com-conceitos-de-smart-money-passo-a-passo/) identifies 61.8% and 78.6%. The lesson provides a band. The lab needs a specific order price.

## What has to be missing?

| Observation at the first confirmed M15 break | B decision |
| --- | --- |
| No qualifying H4 context or no first visit | No setup |
| H4 gap present, no confirmed M15 close through K | Wait until the deadline, then retire |
| H4 gap present, confirmed M15 break, zero directional M15 gaps from U through c | Measure B |
| Directional M15 gap, valid or invalid block | B is ineligible |
| A directional M15 gap once existed on that leg but has already been revisited | B is still ineligible |
| Only an opposite-direction M15 gap, or a gap before U | Neither is a qualifying directional gap on this leg |
| A gap appears one bar after the break | Keep the classification and limit fixed |

This definition prevents a failed order-block test from becoming an ex post Fibonacci trade. It also makes a very short turn eligible when there are too few bars to form a gap. Record the leg length and split counts for fewer than three bars versus longer legs. That diagnostic cannot change eligibility.

## Anchors and direction

Take U and V from the [completed reversal leg](../RULES.md), using only observations available at c. Let D be the absolute difference between V and U. Stop if D is zero. Measure **backwards from V towards U**.

| Direction | Shallow end | Deep end | Single chart level before rounding |
| --- | --- | --- | --- |
| Long after a rise | V − 0.618D | V − 0.786D | V − 0.702D |
| Short after a fall | V + 0.618D | V + 0.786D | V + 0.702D |

The arithmetic midpoint `(0.618 + 0.786) / 2 = 0.702` avoids choosing a successful price retrospectively. It has no special status as a Fibonacci ratio. Retain exact fractions until rounding. Round the bid chart location down for a buy and up for a sell. Reject if the rounded location leaves the original closed band, falls at or beyond U, or was already touched or crossed after V's extreme before activation. For this last check use the ordered bid tape beginning strictly after the first observation of the frozen V **following U**. If the order of extremes inside one bar is unknown the case is unresolved. A V reached exclusively before U is unusable. The chart location is distinct from the executable quote adjusted for spread.

Apply the [same risk and target rules](../EXECUTION.md) as A. A subsequent expansion never moves V, even if the pending entry looks too far away. There is one limit and no additional attempt at the deeper edge.

## Worked chart

Use [A's invented H4 context](A.md) and unit convention. P = 850, T = 1450, H4 gap [970, 1050], K = 1110 and J = 1060. Assume the later high occurs before the final close with no intervening bid below 1100. Only the last bar differs from A.

| M15 | Open | High | Low | Close | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| 09:00, t | 1080 | 1085 | 1000 | 1065 | First revisit, sweep recorded |
| 09:15 | 1065 | 1105 | 1005 | 1100 | No break |
| 09:30, c | 1100 | 1200 | 1070 | 1140 | Close above K. Third low 1070 overlaps first high 1085. No qualifying gap. |

**Long.** U = 1000, V = 1200 and D = 200 ticks. The pullback band runs from 1042.8 to 1076.4. Its center is 1059.6. Rounding down gives 1059. With a later activation quote of 1140/1150, the buy limit is **1069 ask**. Stop **999 bid**, initial distance **70 ticks**, first exit **1209 bid**, final exit **1450 bid**. A later low of 1060 bid with ask 1070 misses the limit. Even a subsequent bid of 1059 can miss if the spread widens.

**Short.** Mirror the chart using `2400 − price` on bid levels. U = 1400, V = 1200, D = 200, K = 1290. The band is [1323.6, 1357.2]. The center rounds from 1340.4 to **1341 bid**. With ten ticks of spread, the stop is **1411 ask**, first exit **1201 ask**, final **960 ask**. Measuring 70.2% from U instead of V would put the raw price at 1259.6, on the wrong side of the intended band.

### Failure checks

- If the last low were **1085**, equality still gives B. At **1086** a one-tick bullish gap would exclude B even if A fails its other checks. Report how often the distinction is one tick.
- A candle may print V and then traverse the intended limit before its closing confirmation. The trade is missed. A candle's high and low alone cannot tell which came first.
- A trade can enter the band but miss its midpoint. Count a band touch and an expired order separately. Do not substitute a fill at 61.8% retrospectively.
- Thin retracements can put the spread or the minimum price increment on the same scale as the trade. Track spread divided by initial stop distance, rounded size, rejection counts and realized costs.

**Interpretation.** Profit on these setups would support the entire selection and execution rule on that sample. It would not show that Fibonacci ratios are special. That question requires a separately declared equal-population comparison against other depths or a simple midpoint on the same no-gap breaks. Report missed entries as zero per eligible opportunity and count any alternative depth in trial history.
