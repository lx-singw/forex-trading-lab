# C · Hourly direction, five-minute sweep and gap

[Guide](../README.md) · [Shared chart rules](../RULES.md) · [Source audit](../SOURCES.md) · [Execution](../EXECUTION.md)

**Question.** In a confirmed hourly trend, does a failed break against that trend followed by a five-minute structural turn and a return to a gap improve net results? This is the shortest-horizon model in the proposal. It has the greatest dependence on five-minute ordering and precise executable quotes.

**Attribution matters.** In [Cameron's model as taught by ComLucro](https://www.youtube.com/watch?v=41F3tNyiXPk), the description and chapter markers at 00:57 and 01:41 connect an H1 liquidity destination to an opposing M5 raid and a gap entry. An hourly destination could be above price even in a downtrend. The [complete plan](https://comlucro.com.br/videos/complete-smart-money-trading-plan-step-by-step-for-success/) supplies the H1/M5 pairing and a mandatory change of character. The lab combines them, fixes the H1 direction by trend, requires a later M5 close through structure and uses the gap midpoint. **C is our synthesis.** The selected lessons do not document one validated system with all those choices.

## The sequence is the hypothesis

| Stage | Long | Short |
| --- | --- | --- |
| H1 arms | Rising pivots and upward BOS. Prior high T above price. | Falling pivots and downward BOS. Prior low T below price. |
| Before M5 sweep | J is the latest confirmed M5 low. K is the most recent of two descending highs. | J is the latest confirmed M5 high. K is the most recent of two ascending lows. |
| Sweep t | Trade strictly below J, close strictly back above J | Trade strictly above J, close strictly back below J |
| Confirmation c | Later completed M5 candle first closes above K | Later completed M5 candle first closes below K |
| Gap | Fresh bullish three-bar gap on the turn | Fresh bearish three-bar gap on the turn |
| Resting order | Buy limit at gap midpoint, adjusted to ask | Sell limit at gap midpoint on bid |
| Exit | Stop below U on bid, final at T | Stop above U on ask, final at T translated to ask |

C does not require a separate H1 gap, a nested order block, two approximately equal lows or highs, a London or New York filter, or refinement on M1. Each would add a different eligibility decision.

### Which sweep counts?

At the start of each eligible M5 bar after arming, take only pivots already confirmed. Track the latest J on the relevant side. A newly confirmed J becomes usable only on the following full bar. A wick that merely equals J does not consume it. A prior trade through J since its pivot bar makes it ineligible. Do not substitute older levels.

The first strict excursion through an intact J that closes strictly back inside is t. An excursion that closes exactly at J or beyond it uses up that level without a sweep. Wait for a new J while the parent is still eligible. A bar that sweeps both the latest intact M5 high and low is ambiguous for this model. Retire that parent. On t require the opposing two-swing pattern and an unbroken K. If missing, or already broken on t, retire the parent. Never scan forward to a better-looking second sweep.

After t freeze K and J. A later close at or beyond J against the trade before c rejects the setup. Further wicks can extend the extreme U. Require the first qualifying confirmation no later than the eighth subsequent full M5 close. Evaluate directional gaps from the final U through c. The sweep bar may be the **first** candle of the gap. The gap must be complete by c. Do not wait extra candles to rescue an otherwise ineligible setup.

Select the newest directional gap and retire the key if it has been revisited. Never search backwards for an older fresh gap. Average its two boundary prices exactly. Round down to a bid tick for a buy, up for a sell. This means a one-tick gap uses its deeper boundary. Record that case. Apply the same quote translation, activation rules and frozen spread as [A](A.md). Without a gap retire the key. There is no switch to [B](B.md).

## Worked example and counterexample

Chart units again mean 0.00001 above 1.10000. Assume the H1 trend and protected level P = 850 are established, with T = 1450. The two most recent confirmed M5 highs are 1180 and 1110, giving K = 1110. The latest intact low is J = 1008. These invented prices deliberately resemble A to isolate the entry difference. The H1 and H4 parents need separate evidence.

| M5 start UTC | Open | High | Low | Close | Information at publication |
| --- | ---: | ---: | ---: | ---: | --- |
| 09:10, t | 1080 | 1085 | 1000 | 1010 | Trades eight ticks under J, closes two ticks above. No break of K. |
| 09:15 | 1010 | 1105 | 1005 | 1100 | Another wick below J, close above. K still intact. |
| 09:20, c | 1100 | 1160 | 1095 | 1140 | First qualifying close, gap [1085, 1095] complete. |

The last bar ends at 09:25. With a later activation quote of 1140/1150 the midpoint is 1090, so the buy limit is **1100 ask**, stop **999 bid**, distance **101 ticks**, first exit **1302 bid**, final **1450 bid**. A 1090/1101 quote reaches the bid midpoint but the ask misses the limit. At 1089/1099 the executable side has crossed. The [fill model](../EXECUTION.md) assumes no price improvement.

Reflecting bids via `2400 − price` gives P = 1550, T = 950, J = 1392 and K = 1290. The sweep reaches 1400 and closes at 1390. The confirmation closes at 1260. The gap [1305, 1315] gives a sell at **1310 bid**, stop **1411 ask**, first exit **1108 ask**, final **960 ask**.

**Counterexample.** If the first bar closes at 1007 after reaching 1000, price has broken the prior low without reclaiming it. Even a later gap and a close at 1140 cannot restore that particular J. Likewise a sweep after c cannot retroactively confirm the earlier turn. These exclusions test the ordering claim directly.

## How to challenge the story

- Log attempted excursions, reclaims, later breaks, qualifying gaps, fills and skips separately. An attractive chart can fail at any stage. Report the time from sweep to confirmation and the share of opportunities lost to spread or latency.
- Stop orders may amplify the move through J. A reclaim can be transient. A future study could hold the H1 context fixed and compare following the breach with waiting for the reversal, counting every excursion. See the [evidence review](../EVIDENCE.md).
- C versus A changes timeframe, context, mandatory sweep and entry price simultaneously. Its ranking cannot isolate the value of a sweep. A future matched M5 no-sweep control needs a separately frozen trigger population.
- Five-minute bars can contain a sweep, apparent activation, fill and stop in different orders. An OHLC path that chooses a winning order for those events is inadmissible. Preserve the raw quote sequence and all missed fills.
