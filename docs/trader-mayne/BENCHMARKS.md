# Which part of the setup earns its place?

[Guide](README.md) · [Event definitions](RULES.md) · [Account policy](EXECUTION.md) · [Study design](STUDY.md)

The five proposals answer questions at different stages. A can be a larger-chart thesis, B a location filter, C an entry area after a failure, D a timing method and E a reading of the day. A single market path can satisfy several. Forcing all five to agree or counting five wins on one annotated image would remove precisely the distinctions we want to learn about.

## 1. Two comparisons that isolate a decision

### B and B50 share every price

Use [the same H4 and M15 definitions](strategies/B.md). B50 requires the block in the proper half of the range, the smaller failure and return to the breaker, and the common order conditions. It omits only the test that the M15 sweep landed within 61.8–78.6% of the larger leg. Run independent accounts. The signal list before account gating for B must be a subset of B50. The same accepted order under identical account state must have identical price, cost and quantity.

Keep all broad candidates by depth, including those a narrower rule would exclude, rather than comparing the two lists of winners. At the first difference disclose the gate, amount of remaining room, avoided loss or foregone gain and later blocked trades. An advantage can reflect the hours or volatility selected by the gate. The result alone cannot establish a special property of Fibonacci numbers.

### E and E0 differ at the first reclaim

Both [London policies](strategies/E.md) have the identical prior direction screen, quiet range, boundary event, failed candle S, opposing target, protection, spread rule and 16:00 liquidation. E0 attempts a market order on the first eligible quote after S's publication and processing. Every bid after S through the E0 decision must stay strictly inside the range. It expires before the next M15 interval ends or 10:00, whichever comes first. No second confirmation is required. E waits for the additional close through S's other extreme. An E0 rejection cannot block an otherwise valid E on its separate account.

If the breach fails and price races directly to the objective, E can miss a winner. A renewed decline can hurt E0 while E remains flat. Differences include both prices paid and which trades occur. The experiment does not show that the London opening caused a reversal.

### Worked accounting with missed trades

Invented cash units illustrate the bookkeeping. Assume no overlapping trades or carried exposure. A blank opportunity earns zero on the associated key. Invalid data would be reported separately.

| London date key | What happened | E0 | E | E minus E0 |
| --- | --- | ---: | ---: | ---: |
| 1 | Early loss avoided by waiting | −1 | 0 | +1 |
| 2 | Both take profit, later order has less room | +4 | +2 | −2 |
| 3 | Objective touched before confirmation | +3 | 0 | −3 |
| 4 | Both lose | −1 | −1 | 0 |
| 5 | Decision spread too wide for E0 only | 0 | +2 | +2 |
| **Total** | | **+5** | **+3** | **−2** |

E wins two out of three, E0 two out of four. The better winning fraction still earns two units less. Keep both filled, early only, late only and neither counts. Show the reason and counterpart outcome for every one-sided fill. On real account paths earlier choices change later capacity and sizing. Pair calendar equity changes as the primary comparison.

## 2. What the existing lab contributes

Preserve [the baseline](../BASELINE.md), [C00–C04 signal definitions](../../src/forex_demo_lab/strategies.py), [028](../../src/forex_demo_lab/strategy_experiment_028.py), [030](../../src/forex_demo_lab/exit_experiment_030.py) and [115 combinations](../../src/forex_demo_lab/strategy_combination_115.py). The following twelve controls include cash. Their native results cannot substitute for a common replay.

| Control | Keep this definition | Relevant challenge |
| --- | --- | --- |
| CASH | Uninvested USD with zero interest | Is a strategy better than staying flat? |
| C00 | H1 SMA20 crosses SMA50. Allow prior equality, require strict new direction | Primary baseline |
| C01 | Same crossover at 50 and 200 | Slow exposure versus the weekly failure |
| C02 | First closing break beyond the previous 20 highs or lows, comparing the prior close to its own earlier window | What if a failed-looking level keeps going? |
| C03 | Twenty-close population z-score returns to or inside ±2 from outside. Skip zero deviation | Simpler reversion |
| C04 | Twenty-bar absolute change divided by the sum of absolute changes. Use C02 at ≥0.35 and C03 at ≤0.20, otherwise abstain. Skip zero path | Does changing between breakout and reversion require a discretionary range? |
| C05 | C04 breakout branch alone | Directional efficiency versus displacement |
| C06 | C02 only with matching SMA50 versus SMA200 direction, no tie | Trend filter without a Fibonacci band |
| C07 and C08 | C05 and C06 with a prospective cost-aware stop revision after executable net profit reaches 0.5 gross initial R | How much does management change apparent performance? |
| UNANIMOUS and AGREE2 | All three of C00, C05, C06 agree or at least two agree with no opposition | Simpler signal combinations and reduced participation |

Use 201 or more complete H1 bars, the mean of 14 true ranges, protection at twice that distance and a target at twice the stop distance. Voting uses the largest supporting distance and one position. C07/C08 changes apply only to later quotes. C05 and C06 can describe a single breakout. Three votes are not independent observations.

Preserve original signal identity and distinguish adapted execution. For each hourly account allow one decision in the next contiguous hour with the common publication and processing rules, in place of assuming an immediate [native opening quote](../../src/forex_demo_lab/tick_simulation.py). Use common cost scenarios, 10 to 1 leverage, loss room, liquidation marks and partition boundaries. Reconcile [exit overshoot](../../src/forex_demo_lab/execution_metrics.py) and all remaining exposure. Before making comparisons, verify equal decisions on invented inputs, then document intentional differences one event at a time. Never reopen or enlarge the earlier study contracts.

## 3. Compare the three other educators

Preserve each earlier proposal's own decisions and exit differences. These rows require compatible future implementations. A common input and calendar matter more than a similar name.

| Existing proposal | Where it meets Mayne | First important difference |
| --- | --- | --- |
| [ComLucro A](../comlucro/strategies/A.md) | Larger area and smaller turn | An associated lower-chart gap and opposite candle can qualify without B's precise sweep |
| [ComLucro B](../comlucro/strategies/B.md) | A Fibonacci interval | No-gap branch and 70.2% limit on a different leg. Mayne B gates the sweep and rests at K |
| [ComLucro C](../comlucro/strategies/C.md) | M5 gap midpoint | The hourly destination, initial raid and subsequent turn differ from D's H4 continuation |
| [JeaFx A](../jeafx/strategies/A.md) | Fresh first return | An earlier direct limit could be filled before any M15 confirmation |
| [JeaFx B](../jeafx/strategies/B.md) | Wait for a smaller turn | A new two-candle base replaces Mayne's specific former K candle |
| [JeaFx C](../jeafx/strategies/C.md) | Failed push and reversal | M10 slowdown and subsequent market entry differ from a weekly close or resting gap order |
| [JeaFx D](../jeafx/strategies/D.md) | Weekly information | A hierarchy of daily location, H4 turn and H1 hold can act at a different time from A |
| [Inter Equity A](../inter-equity/strategies/A.md) | A larger objective, smaller apparent breakout and subsequent breach | An attempt during the breach may precede any reclaim or later breaker |
| [Inter Equity B](../inter-equity/strategies/B.md) | An additional participation condition | Extra defense before the breach, compared with B's location and subsequent reversal |
| [Inter Equity C](../inter-equity/strategies/C.md) | A precisely defined block | Waiting deeper inside an older sweep differs from reversing after the whole area fails |

### A test of the apparent chain

For each original Mayne H4 area, record what was knowable before contact. At first contact, at the M15 sweep and at the later turn, identify each comparator's state on the quote immediately before the event. Distinguish flat, pending, open same side, open other side, stopped earlier and exit triggered on that event. Use the exact order-side history. Preserve an earlier exit alongside later re-entry. Do not infer a stop just because bid crossed a chart line.

Trace whether a Marco-style entry existed at the breach, whether JeaFx had already committed, whether ComLucro required an additional gap, and whether B or D ever secured a return. Publish the converse cases too, including Mayne trades without any earlier trade and apparent traps where no Mayne signal arrived. Earlier strategies use other clocks. Pair these descriptions by event and position IDs, then compare funding outcomes by common dates. Do not merge unrelated keys or claim anyone's real stop supplied another position.

## 4. Wider controls and exclusions

[Three daily rules](../../config/research-candidates-117.json), [daily Elliott](../ELLIOTT-WAVES-124-PROTOCOL.md), [full Elliott](../ELLIOTT-SESSION-COMPARISON-149-RESULTS.md) and [five trendline profiles](../trendline/PROTOCOL.md) could add ten accounts. Their session midpoints, pattern histories, closing clocks, time exits and reliable quote requirements remain distinct. Preserve the mixture's fractional exposure. A development-only opening assumption cannot qualify performance. The [Dhesi playbook](../DHESI-TRADES-PLAYBOOK.md) has additional discretionary and cross-instrument requirements without a corresponding EURUSD account.

These contrasts are diagnostic. A claim about timing alone would need the same origin, location, stop, clock and exit with only the trigger changed. A claim about portfolio diversification would need one actual shared risk budget. Keep the [proposed study](STUDY.md) separate from either future project.
