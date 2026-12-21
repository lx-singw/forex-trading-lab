# TM-A · Swing Failure Pattern

[Guide](../README.md) · [Published counts](../CLAIMS.md) · [Casebook](../CASEBOOK.md) · [Execution](../EXECUTION.md)

**Can a weekly move beyond an established FX swing, followed by a close back through it, support a profitable decision after the market reopens?**

## How to recognize the claim

A recent high becomes an obvious reference. During the week price rises above it. At that moment a breakout and a future failure can look identical. The distinction appears only when the testing candle closes. If it ends below the old high, the wick shows an excursion that did not survive to the close. A corresponding low works the other way.

[Mayne's SFP lesson](https://www.youtube.com/watch?v=kIcgArETaus) and his [discussion around 17:06–19:18](https://www.youtube.com/watch?v=8lhYu10v0NQ&t=1026s) distinguish that drawing from a candle closing outside and a subsequent candle returning. In the [indexed transcript](https://sozai.app/transcript/real-reason-smart-money-traders-use-liquidity-sweeps/) he also describes looking for force in the move away. A wick, a subsequent break back and a later momentum confirmation have different decision times.

The [weekly Bitcoin analysis](https://www.youtube.com/watch?v=pmiSf7txM60) and the [reported next-candle procedure](https://www.benzinga.com/crypto/cryptocurrency/26/01/49703712/this-bitcoin-chart-signal-has-91-accuracy-but-heres-why-it-could-be-different-this-time) motivate this specific experiment. BTC has a continuous market across a boundary where EURUSD may be closed. The next available ask or bid can already be past the opportunity. This transfer changes venue, calendar, target and sample. The 20-of-22 figure is audited [separately](../CLAIMS.md).

## Proposed weekly experiment

Use the [common definitions](../RULES.md). The following choices are for a reproducible first test. They are not claimed as universal Mayne settings.

1. Before the first quote of each complete normal FX week, freeze the nearest untouched confirmed weekly low L below the last bid and the nearest untouched confirmed high H above. Require both already available. Use only eligible three-bar swings with centers among the last 40 weeks. If a pivot has already been visited after its center, remove it. No redrawing after the open.
2. Require the testing week to open strictly between L and H. Count the first penetration, elapsed time and maximum excursion. Wait for finality regardless of how persuasive it looks intraday.
3. For a purchase require the low Y strictly below L and the close strictly inside (L,H). Require the week's high strictly below H. For a sale require Y strictly above H and a close inside, with the week's low strictly above L. Contact with both sides disqualifies the opportunity. A close exactly on the failed level, an equal extreme or a close on the outside followed by a later reclaim does not meet this definition.
4. The intended target T is H for a purchase or L for a sale, frozen at the start of the testing week. Y is the actual failed extreme. Use only A's completed week for the setup. No moving-average trend, session condition, further candle or discretionary displacement requirement in this version.
5. Take the first eligible market decision in the **first 60 elapsed minutes of the immediately following regular scheduled week**, after weekly publication and the processing allowance. The ordinary weekend closure is deliberately allowed here. A scheduled exceptional next opening disqualifies the entry. A late publication never extends the hour.
6. From the first quote after the testing close through the decision, require every bid strictly inside (L,H). This prevents claiming a recovery after an opening gap through the original swing or a visit to the objective. Reject an already invalid opening, unavailable protection, excessive spread or insufficient net capacity. There is no second decision on this weekly key.
7. Apply [the common market rules](../EXECUTION.md). A long protects one point below Y. For a short use one point above Y plus the decision spread. Require at least two times the initial gross stop distance to the fixed objective. Hold the full position until protection, objective or study settlement. Record the financing, market gaps, other weekly signals blocked and number of weekly boundaries crossed.

## Worked purchase and sale

Prices are integer points above 1.10000. The whole worked set uses a ten-point spread and two points of base market slippage.

| Evidence or action | Purchase | Sale |
| --- | ---: | ---: |
| Existing L and H | 1100 and 1900 | 1100 and 1900 |
| Testing week open, high, low, close | 1400, 1650, 1050, 1150 | 1600, 1950, 1350, 1850 |
| First eligible new quote | 1140/1150 | 1860/1870 |
| Modeled entry | 1152 | 1858 |
| Executable protective price | 1049 | 1961 |
| Executable target | 1900 | 1110 |
| Initial distance and room | 103 and 748 | 103 and 748 |

The weekly long looks especially attractive if one draws a buy at 1050. That price was reached **before** the weekly failure was confirmed. It is unavailable to this policy. If the first following quote instead has bid 1090, the original low is already lost again. If it opens at 1800 the long has little room left. Neither case licenses a fill at Friday's close.

### What can go wrong even when the reading is accurate

- A late-week squeeze produces an impressive wick. The actual move back inside is already large by publication. The target distance can be smaller than the stop.
- A fresh low can attract momentum traders. A further stop cascade may follow after the apparent recovery. The [evidence review](../EVIDENCE.md) discusses why stop concentration can help continuation.
- A second sweep can occur before a durable move. The [BTC example around 23:21](https://www.youtube.com/watch?v=8lhYu10v0NQ&t=1401s) is a reason to count multiple approaches. The week's ultimate low is not a usable stop for an earlier intraday trade.
- Carry and weekend moves can dominate a slow trade. A correct directional forecast is insufficient when it takes too long to realize or when the stop triggers first.

## What this experiment can establish

Report the count of eligible weeks, inside weeks, untouched-swing tests, actual failures, qualifying next openings, blocked entries and net exits. Identify double-sided weeks and incomplete weeks separately. On eligible development data a descriptive audit can retain subsequent penetration order and the amount of movement prior to entry. Do not introduce a favorable look-ahead horizon after seeing the results.

Compare against flat cash and the hourly baseline on shared dates, with frequency and exposure visible. A weekly pattern is inherently sparse. Two years contain only about 104 opportunities even before geometry, direction, cost and overlapping positions remove most of them. The [study](../STUDY.md) explains why A could remain inconclusive even if a faster model can be evaluated. A separate displacement-confirmed test would use a later quote and a separate evidence budget.
