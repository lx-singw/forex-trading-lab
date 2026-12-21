# Can one trader's failed entry be another's opportunity?

[Research guide](README.md) · [Shared sequence](RULES.md) · [Study design](STUDY.md) · [Evidence review](EVIDENCE.md)

The appealing story is that an early demand buyer gets stopped precisely where Marco wants to buy. Three things must be true for a meaningful study. The earlier system must really have entered, its protection must have been active and the Inter Equity decision must be independently recognizable at the time. An overlap between two drawn rectangles establishes none of those facts.

## 1. Learn from one original opportunity

The four proposed accounts share the same larger reference points. S is a control. A, B and C are the three Inter Equity questions. Use the same source, pivot identity, original interval and side to pair their decisions.

| Comparison | One change of interest | What also changes |
| --- | --- | --- |
| A versus S | Require the smaller break before taking the pullback level | Fewer possible entries, a different sequence of blocked trades and potentially different later sizing |
| B versus A | Require the additional completed defense before the same breach | Waiting selects opportunities with a different time history, even though both act at U |
| C versus A | Require an eligible inner block and wait for the deeper contact | Formation eligibility, elapsed time, paid price, risk distance and missed moves |
| B versus C | React to stronger visible participation or to price reaching the block | More than one component changes. Descriptive only |

### What must agree

At the signal level an A event requires an S opportunity. B's event requires A. The existence of W for C requires A's original setup through U. If a raw event violates these relationships, investigate the first disagreement before calculating returns. This implication does **not** hold for funded fills. C may be tradable after A lost a transient quote. A may be free when S is occupied by a prior trade. B may be free after skipping an earlier A loss.

For S, A and B a shared U with identical decision conditions means identical intended price, protection and destination for a given cost profile. Under matched account state quantity and costs must agree too. Comparing just those shared trades cannot establish an advantage for B. Its research question is what happened when it abstained.

Store at least these counts for every branch pair, split by side and cost profile.

1. All eligible H4 parents and parents reaching K and L. Show dry periods, schedule exclusions, expired plans and objectives reached without price coming back.
2. Both triggered, left only, right only, neither. For C separately retain block eligibility **at I**, W and reasons for earlier consumption. No valid block, no trade into the block and an unexecutable visit are different failures.
3. Both filled, left only, right only, neither. For one-sided fills report the other branch's reason and the realized outcome of the filled branch, including losses and scratches. A no-trade contributes zero to that parent's trading cash, without implying a hypothetical outcome.
4. Signed contribution per parent equals the second account's actual net closed cash for that key less the first account's. Include all fees and financing on the correct key. Summing over the union must recover terminal equity difference after settlement. It cannot reconstruct drawdown or explain causal effects by itself.

### A pencil example that penalizes missed winners

These invented units are a bookkeeping illustration, independent of the [price walkthrough](WALKTHROUGH.md). Assume no overlap, one fixed unit of exposure, both sides free and no open liability. The units are already net. None is a forecast.

| Origin | Extra defense | C status | A | B | C |
| --- | --- | --- | ---: | ---: | ---: |
| 1 | Yes | Fills more deeply | +3 | +3 | +5 |
| 2 | No | Also stops | −1 | 0 | −1 |
| 3 | No | Price turns early | +6 | 0 | 0 |
| 4 | Yes | Block had been revisited | −1 | −1 | 0 |
| 5 | Yes | Delay loses the opportunity | +3 | +3 | 0 |
| **Totals** | | | **+10** | **+5** | **+4** |

B wins two of three fills versus A's three of five, yet loses five units relative to A. Its one unit saved fails to replace the six it passed up. C looks better by two units on the two parents both fill. Across all parents C trails by six. These statements can all hold at once. Real capacity, sizing and financing make the paired account comparison even more important.

### How much came from the block?

Separate A's eligible set by whether a fresh block exists when I is published. Within the eligible group split A fills into no W, W but no C fill and shared fills. Report vetoes occurring after I separately. For shared buys price improvement is A's paid price minus C's. For sales use C's sale price minus A's. Also show seconds elapsed, spread and slippage as fractions of initial stop distance, units, maximum adverse excursion from each actual entry and subsequent gap loss.

This table describes how C selects its trades. It cannot tell whether waiting helps if the same block filter were imposed on A. That question needs a fourth candidate using only the block requirement at I and acting at U, with an independent account history. It is a possible later study, outside the proposed primary comparison.

## 2. Controls already defined in the lab

Use [the baseline](../BASELINE.md), [original signal rules](../../src/forex_demo_lab/strategies.py), [028 filters](../../src/forex_demo_lab/strategy_experiment_028.py), [030 exit variants](../../src/forex_demo_lab/exit_experiment_030.py) and [115 combinations](../../src/forex_demo_lab/strategy_combination_115.py). The [JeaFx comparison inventory](../jeafx/BENCHMARKS.md) documents the same twelve controls. Preserve their identities and report every necessary adaptation.

| Control | Decision to retain | What it tells us |
| --- | --- | --- |
| CASH | Remain flat in USD with no interest | Absolute net value of participating in the experiment |
| C00 | H1 close SMA20 crosses SMA50, allowing prior equality | Whether additional selection beats the original baseline |
| C01 | SMA50 crosses SMA200 | Slower trend exposure |
| C02 | First close beyond the prior 20 highs or lows, checking the previous close against its own window | The possibility that a supposed trap continues |
| C03 | A 20-close population z-score returns inside or to a ±2 boundary from outside | Simpler reversal explanation. Skip zero variance |
| C04 | Twenty-bar absolute net change divided by total absolute changes selects C02 at ≥0.35 or C03 at ≤0.20 | Whether path efficiency alone can alternate regimes. Otherwise flat, including zero path |
| C05 | C04 high-efficiency breakout branch only | Continuation after strong directional movement |
| C06 | C02 subject to matching SMA50 versus SMA200 direction | Trend-conditioned breakout. Ties abstain |
| C07, C08 | C05, C06 respectively with the prospective cost-aware stop adjustment at 0.5 gross initial R of executable net profit | Is reduced giveback also attainable through simpler exit management? |
| UNANIMOUS, AGREE2 | C00, C05, C06 with three matching votes or at least two and no opposition | Whether selectivity among existing signals buys the same result |

For hourly controls retain closed H1 bid bars, at least 201 history bars, the simple 14-true-range mean, twice that distance for protection and twice the stop distance for the target. Combinations take one position with the widest supporting stop. The C07/C08 adjustment can affect only later quotes. A changed cost, carry or gap can turn an intended scratch into a loss. C05 and C06 share C02, so their concurrence provides correlated evidence.

Use one common [cost, capacity and mark procedure](EXECUTION.md). Preserve the hourly rules' own entry in the next contiguous hour, subject to common availability and two-second processing, with a single decision. No migration to another hour. A rule built for the [native tick simulation](../../src/forex_demo_lab/tick_simulation.py) can originally use an opening quote. A shared delay, lower leverage for some policies, actual spread, different margin gate and [corrected marks](../../src/forex_demo_lab/execution_metrics.py) can alter later account results. Before prices, prove native decisions on synthetic examples and trace the first divergence from every deliberate adaptation. Never attach a new return to an older study ID.

## 3. Comparisons with the seven earlier teaching proposals

These are conditional on future implementations and qualified common evidence. Preserve each strategy's own clock, exits, freshness and action. Do not force every strategy into a market purchase at U.

| Proposal | Distinction to preserve | What to look for |
| --- | --- | --- |
| [JeaFx A](../jeafx/strategies/A.md) | First fresh H4 zone return with a prior limit | Was an actual early buyer still exposed before U? |
| [JeaFx B](../jeafx/strategies/B.md) | Smaller turn and new M15 zone | Does confirmation keep the earlier trade out, delay it or still precede U? |
| [JeaFx C](../jeafx/strategies/C.md) | H1 correction, M10 slowdown, sweep and later reversal | Does a later turn avoid persistent breakouts or miss the same recovery? |
| [JeaFx D](../jeafx/strategies/D.md) | Weekly direction and daily location with H4 and H1 confirmation | Is common direction simply longer exposure to the same currency move? |
| [ComLucro A](../comlucro/strategies/A.md) | H4 gap return and M15 turn with a gap-linked opposite candle | Does its entry area overlap L or the older block? |
| [ComLucro B](../comlucro/strategies/B.md) | No new gap on the turn and 70.2% pullback | Does the deeper retracement already change which traps it experiences? |
| [ComLucro C](../comlucro/strategies/C.md) | H1 direction, M5 raid, recovery, structural turn and gap limit | What happens between the first crossing and delayed gap fill? |

Retain [ComLucro's half exits](../comlucro/EXECUTION.md) and [JeaFx's separate execution terms](../jeafx/EXECUTION.md). The IE block in C consists of a swept price interval. It does not assert an order block, fresh supply base or gap. Distinguish overlap with the chart area from overlap with an executable fill.

### Prospective test of the earlier trader's stop

Define an event at first U for every eligible A key, regardless of A's eventual fill or return. For each earlier strategy independently, inspect the corresponding account just **before** U. Flag same-side position with effective stop, opposite-side exposure, pending order or flat. Compare its protective level on its actual trigger side to the bid or ask at U. Keep exact quote IDs to distinguish these categories.

- The stop was triggered earlier in the interval from I publication to U, leaving the account flat at U. Retain the last such event and any intervening re-entry separately.
- The stop is crossed on U. Resolve the existing obligation first. Inter Equity can only decide on a later eligible quote in its own account.
- The position survives U. Record subsequent protection, target or other settlement over the next 60 minutes or to the earlier parent deadline. A new adjusted stop cannot explain an earlier event.
- The earlier strategy never entered, had no comparable active stop or took the opposite side. Preserve those cases in the denominator.

Show the fraction with prior exposure, the fraction stopped among those exposed, and A's signed net outcomes with and without a prior stop. Retain C's later contact for the same keys. Compare U times with similarly timed non-IE days only under a separately declared matching plan. Repeated events connected to one earlier position are linked by that position key. Never treat them as different lost trades.

This is descriptive reconstruction across hypothetical accounts. No claim that one participant supplied the other's actual orders is identifiable from these observations. Do not make the earlier stop a new trading filter on inspected evidence.

## 4. Longer horizons and prior research

A further ten possible accounts comprise [three daily rules](../../config/research-candidates-117.json), [daily Elliott pullback](../ELLIOTT-WAVES-124-PROTOCOL.md), [full Elliott](../ELLIOTT-SESSION-COMPARISON-149-RESULTS.md) and [five trendline profiles](../trendline/PROTOCOL.md). Their history, midpoint sessions, angle qualification, waves, partial sessions, stops and time exits require separate readiness checks. Preserve the daily mixture's reduced exposure on a single signal. The [Dhesi manual playbook](../DHESI-TRADES-PLAYBOOK.md) adds useful counterexamples about news and index relationships, with no frozen EURUSD account here.

[008](../COMPARISON-008-RESULTS.md), [028](../STRATEGY-EXPERIMENT-028-RESULTS.md), the [091 concentration review](../RESEARCH-091-RESULTS.md) and [030](../EXIT-EXPERIMENT-030-RESULTS.md) illustrate why reused windows and dependence on a largest winner warrant disclosure. Do not append these rows to earlier sealed studies or rank new hypotheses by a predecessor's results. The [study budget](STUDY.md) counts new comparisons explicitly.
