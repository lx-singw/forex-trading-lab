# What the reported numbers actually measure

[Research guide](README.md) · [Public source audit](SOURCES.md) · [Examples](CASEBOOK.md) · [Independent review](EVIDENCE.md) · [Proposed study](STUDY.md)

**Review date 21 December 2026.** These are public claims, third-party reports and arithmetic checks. The lab did not acquire their datasets, inspect market files or run the strategies. No cited record supplies an independently reconciled account history for the eight proposals. A teaching video can establish what was said. It cannot supply a denominator for what was omitted.

## 1. Five different denominators

| Question | Correct population | What is still missing for a stronger claim |
| --- | --- | --- |
| Did a pattern appear somewhere? | Predeclared markets × scheduled windows, including empty ones | Fixed instruments, selection time and definition of a pattern |
| Was a level reached? | Every eligible reference identified in advance | Starting price, path, deadline and comparison level |
| Was a trade possible? | Timely orders including misses | Receipt order, sides of the quote, expiry and executable size |
| How often did a position earn money? | Closed positions after all costs, retaining zero outcomes | Sizes, opportunity losses, account availability and tails |
| Did the strategy add value? | Aligned funded calendar returns including idle days | Comparable costs, independent validation and uncertainty |

In [the Silver Bullet lesson](https://www.youtube.com/watch?v=tRq1hyGGtl4&t=493s), a recurring daily opportunity can involve different instruments. That is weaker than saying one predefined EURUSD account gets an executable fill every day. Even if six **independent hypothetical** markets each had a 30% daily pattern probability, the chance of at least one pattern would be 1 − 0.7⁶, about 88.24%. The single-market rate stays 30%. Actual markets need not be independent. The calculation illustrates the selection problem only.

The [2023 opening lecture's own disclosure](https://www.youtube.com/watch?v=XN8tuO4QIRw) flags limitations of illustrated or simulated results. A public execution clip, reported payout, marketing figure or follower count cannot resolve fill quality, losing accounts, deleted attempts or net returns. We make no determination about personal wealth, personal profitability or misconduct. The [casebook](CASEBOOK.md) shows how inconsistent price captions and contract multipliers can change even one apparent risk calculation.

## 2. A published event rate with a useful opposite-side control

[Does It Repeat's review of the new-student lessons](https://doesitrepeat.com/blog/ict-new-students-backtest) attributes an approximately 70% first-half-hour midpoint touch claim to the teaching and reports its own NQ analysis on 2,636 nonzero opening gaps during 2016–2026. This concerns the distance from an opening price toward a previous close. **An opening gap is different from the three-candle FVG used by A and C.** It is useful here for the logic of a fair comparison.

The report gives 1,522 midpoint contacts, 651 midpoint-only contacts and 608 opposite-only contacts. Place the opposite reference equally far away on the other side of the open. The complete paired table follows by subtraction.

| Same morning | Opposite touched | Opposite missed | Total |
| --- | ---: | ---: | ---: |
| Midpoint touched | 871 | 651 | 1,522 |
| Midpoint missed | 608 | 506 | 1,114 |
| Total | 1,479 | 1,157 | 2,636 |

- 1,522 / 2,636 is 57.74%. The equally distant opposite level achieves 56.11%. The difference is 43 / 2,636 or **1.63 percentage points**. The source's month-block interval for the difference spans zero.
- On the 871 mornings reaching both, an opposite stop of equal distance could have come first. The two possible orderings cannot be recovered from those totals. With symmetric hypothetical exits and no frictions, the count of first favorable hits could range from 651 to 1,522. Unreached levels still need a time rule.
- A high touch rate can simply mean the distance was small. The usable question for a model is which event occurs **after entry**, before protection and before the clock runs out. The table cannot answer whether a filled FX trade earns anything.

## 3. Three incompatible Silver Bullet reconstructions

### Selection of the draw

[Does It Repeat's Silver Bullet study](https://doesitrepeat.com/blog/ict-silver-bullet-backtest) preserves an earlier Nasdaq sweep-direction experiment alongside a revision that sets the destination before the entry pattern. The earlier 1,518 trades averaged about +0.139R under its rules. The later work evaluates several destination definitions. It reports a three-minute midpoint specification aiming at a fifteen-minute imbalance with 1,832 trades, −0.021R average and profit factor 0.98 at two points of friction. On the same fills at 1.5 points the reported mean becomes +0.019R.

A half-point change moves the mean by 0.040R. Linear interpolation on fixed fills gives 1.5 + 0.5 × 0.019 / 0.040 = **1.7375 points** for zero estimated mean. That threshold is a property of those assumed fills. If wider spreads also prevent entries and change later exposure, the interpolation need not hold. The reported split for this specification is negative in 2018–2024 and slightly positive in 2025 to August 2026. An alternative positive OTE selection in the same article has just 62 trades including 13 in the later partition. A search over targets and intervals changes how impressive any one result is.

The first and revised experiments are different hypotheses. Keep both in the search record. The lab's directional close proxy and prior-session target are different again.

### Sensitivity to costs and weighting

[FxBacktest's five-market reconstruction](https://fxbacktest.app/ict-silver-bullet/) uses M5 bid bars over January 2015 to October 2026, a near-edge limit and a spread approximation. Its stops refer to the first two candles, and its exit choices include fixed multiples. It reports no swap or commission charge. The windows below use the first-gap version at 2R. Values are the site's rounded means.

| New York window | Count | Before spread | Spread in R | After spread |
| --- | ---: | ---: | ---: | ---: |
| 03:00 | 9,180 | −0.019 | 0.107 | −0.126 |
| 10:00 | 9,105 | +0.013 | 0.072 | −0.059 |
| 14:00 | 9,107 | −0.008 | 0.146 | −0.154 |
| Reweighted from displayed rows | 27,392 | −0.0047 | 0.1083 | −0.1130 |

The published headline before costs is about −0.004R. The rounded row inputs cannot reproduce all underlying precision. Each row's difference agrees at displayed precision. These are pooled trade weights, not the return of an equal-capital portfolio. The 10:00 EURUSD row alone reports 1,928 trades with −0.098R at 2R. Even a positive difference against random entry would not turn a negative absolute result into a profitable account.

### Win rate versus payout

[YuRa Trading's six-market analysis](https://yuratrading.com/blogs/ict-silver-bullet) describes 2,200 in-sample cases over 2019–2021, one-minute data, a prior sweep, midpoint entry and nominal 2R objective. The reported hit rate is 36.1% and mean about −0.24R. Its discussion of high advertised percentages does not establish a promise by Huddleston. Its version chooses different signals from the preceding study.

If every winner were exactly +2R and every loser exactly −1R in the same sample, 0.361 × 2 − 0.639 = **+0.083R** before costs. A reported −0.24R leaves a gap of about **0.323R** per trade against that binary illustration. Commission, actual spread, different exits, denominators, partial returns and risk units could matter. The aggregates alone do not allocate that gap. Request a trade ledger and definitions before interpreting it. Likewise, do not infer that the quoted win rate establishes positive gross performance.

## 4. What could change the conclusion?

Require an inclusion log of every plan, level and conflicting signal, independent timestamps for all judgments, original notices before releases, chart and contract identity, clock corrections, rejected attempts, every order and fill, fee and funding records, settlement of open risk and reconciled equity. Redact credentials and personal identifiers. Match the full period to a methodology frozen before outcomes. Separately report performance of an educator, a publisher's reconstruction and the lab's specification. Evidence for one does not automatically verify the others.

The [independent evidence review](EVIDENCE.md) addresses nearby tests of the other seven ideas and the underlying mechanisms. The [study register](STUDY.md) must treat all reported periods, including pooled currency results, as prior knowledge. None of these studies supplies a lab validation observation. The exercise provides reasons to test net value carefully and insufficient evidence to select a winner.
