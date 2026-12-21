# What the evidence says about the three setups

[Research index](README.md) · [Source audit](SOURCES.md) · [Lab benchmarks](BENCHMARKS.md)

Research review, 21 December 2026. No lab strategy has been run for this review.

**A price pattern can be measurable, predict a reaction and still lose money.**
The most relevant FX studies give plausible reasons for both a bounce and a
continuation at a widely watched price. The evidence is much weaker for
selecting one outcome in advance using a candle pattern. None of the studies
below establishes an after-cost advantage for any of the three proposed rules.

| Setup | Claim that needs evidence | Strongest challenge |
|---|---|---|
| [A · H4/M15](strategies/A.md) with a fair value gap and order block | The location selected after a structure change adds information about a profitable pullback | A large move can produce both chart features. A limit can miss the best continuations and fill on failures. |
| [B · H4/M15](strategies/B.md) without the entry gap | A retracement within the nominated band is especially informative after this kind of turn | Band width, measurement anchors and distance to the stop can explain apparent differences between levels. |
| [C · H1/M5](strategies/C.md) with a sweep and gap | A failed break followed by confirmation adds value to the shorter setup | A breach can accelerate the move. A return inside the level is already a partial reversal. Remaining movement must pay for the later entry and costs. |

The labels refer to the lab's interpretations. The
[published ComLucro lesson](https://comlucro.com.br/videos/complete-smart-money-trading-plan-step-by-step-for-success/)
describes two entry methods. Evidence about a five-minute variation cannot be
attributed to the educator as a third independent system.

## What can a chart actually establish?

**A candle records price extrema.** For example, the high of the first candle
can lie below the low of the third while a continuous path through the middle
candle visits every price tick between them. The outside candles alone cannot
establish a lack of transactions, a queue of unfilled orders or an obligation
for price to return. A gap caused by a missing interval is a data problem.
Neither interpretation provides evidence for an executable fill.

**A quote is local to the feed.** The [BIS review of the 2025 Triennial Survey](https://www.bis.org/publications/qr-202512/fx-trade-execution-landscape-through-prism-2025-bis-triennial-survey)
describes a decentralised spot market where a large proportion of customer
trades are matched internally by dealers. Several trading venues, dealer
streams and methods of execution coexist. A feed may show a new high even
if another feed does not. A wick crossing a prior high cannot identify the
triggered volume, trader type, motive or existence of a coordinated stop hunt.

**Order flow requires additional observations.** [Berger et al., Federal Reserve IFDP 830, revised 2006, sections 1–2](https://www.federalreserve.gov/pubs/ifdp/2005/830/revision/ifdp830.htm)
used buyer- and seller-initiated interdealer volumes and one-minute EBS
returns on EUR/USD and USD/JPY over 1999–2004. Contemporaneous associations
were substantial at short horizons and varied during the day. Even these
transaction records omitted participant identities. An association measured
in the same minute leaves the direction of the *next* move unresolved.

For the proposed study, an **order block** describes a mechanically chosen
candle range. A **liquidity sweep** describes a breach and rejection relative
to a previously observable reference. Evidence should be reported in those
observable terms. Statements about banks absorbing orders would require
different data and a separate identification method.

## A level can interrupt a trend or amplify it

Three related studies by Carol Osler answer different questions. Their
common author, periods and currency coverage limit how much independent
confirmation they provide.

| Evidence | Finding | Limit for the lab |
|---|---|---|
| [Support for Resistance, 2000](https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html), [sample and findings](https://www.newyorkfed.org/newsevents/news/research/2000/rp000622a) | Levels published by six firms in 1996–98 helped locate intraday trend interruptions. Results varied by firm and pair. | The levels were supplied in advance. Picking only the pivots that later turned price would change the question. An interruption can be too small to trade. |
| [Currency Orders and Exchange-Rate Dynamics, 2001](https://www.newyorkfed.org/research/staff_reports/sr125.html) | A dealing bank's stop and take-profit orders clustered around round numbers. The two types showed different clustering and directional effects. | One dealer's order data give a reason to investigate salient prices. The evidence cannot identify resting stops at every equal low, block or gap. |
| [Stop-Loss Orders and Price Cascades, 2002](https://www.newyorkfed.org/research/staff_reports/sr150.html) | Exchange rates moved unusually rapidly around likely stop clusters. The stronger effects persisted over hours in the study. | A breached low can lead to further selling, precisely the adverse path for an attempted long reversal. A protective stop can also fill well beyond its trigger. |

For C, keep a denominator of *all* eligible first breaches, including
continuations that never reclaim the level. Then count reclaims, subsequent
changes of character (CHoCH), gaps, entries and outcomes. Excluding the
failures to reclaim can turn the statement “some breaches reverse” into an
apparently impressive reversal rate by definition. Start any post-confirmation
measurement at the time confirmation becomes available. No part of the rally
used to qualify a long belongs in its subsequent profit.

## Direct research on gaps and structure changes

The most relevant material found here is working-paper evidence. The findings
below come from the authors' indexed SSRN abstracts. Full manuscripts,
implementation, trial histories and underlying feeds were not independently
verified. Treat these findings as competing hypotheses, with lower confidence
than a reproducible test of the exact rules.

* [Mahadzva, *Smart Money or Costly Folklore?*, SSRN 7430998, 2026](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7430998)
  reports six intraday ICT/SMC rules on EUR/USD, GBP/USD, AUD/USD and USD/JPY.
  Across three sweep definitions, 65 of 66 fold-level choices favoured
  continuation through the swept level. These are choices by the study's
  selection procedure. The trade win rate cannot be inferred. The author
  also reports that trading against a CHoCH-plus-gap reversal looked promising
  in some cases, yet its two highlighted hourly cases failed a Deflated Sharpe
  sensitivity check across plausible trial counts. The study describes an
  order-block detection bug and cost sensitivity with tight stops. No exact
  match to ComLucro's higher-timeframe filter, entries and exits was established.
* [Barot, *Fair Value Gaps Work — Until You Try to Trade Them*, SSRN 7148099, 2026](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7148099)
  reports roughly 40,000 occurrences across four futures markets, seven years
  and three chart frequencies. Reactions exceeded those at distance-matched
  random levels, yet five attempted trade constructions failed to retain a
  convincing net advantage. Resolving exits at finer granularity removed a
  striking apparent result on hourly bars. Futures trading, quote formation
  and costs differ from spot FX. The useful lesson for A and C is the
  separation of reaction frequency from net, path-dependent outcomes.

Independent adjacent work gives a similar measurement warning.
[Ben Omrane and Van Oppens, 2004](https://research.dial.uclouvain.be/server/api/core/bitstreams/b4472704-16de-4786-8a0d-5a575d0b4e11/content)
examined a dozen intraday EUR/USD patterns with two ways of identifying
extrema. The apparent profits of two patterns were too small to cover costs.
[Orquín-Serrano, 2020](https://www.mdpi.com/2227-7390/8/5/802)
reported no positive average net returns from the EUR/USD candlestick methods
tested out of sample. Both studied different pattern definitions. Neither
settles whether ComLucro's particular conjunction works.

## Does B depend on Fibonacci levels?

A price that travels deeply into a retracement can improve the proposed entry
price and reduce the distance to a fixed stop. It can also signal that the
original move is failing. The same geometry can raise the reward expressed in
stop units while lowering the chance of receiving that reward.

* [Tsinaslanidis, Guijarro and Voukelatos, 2022](https://www.sciencedirect.com/science/article/abs/pii/S0957417421012495)
  automated retracement zones across three equity markets. Wider zones raised
  measured bounce probabilities. They found no statistically discernible
  difference in behaviour between their Fibonacci and comparison zones.
  This is evidence about measurement in equities.
* [Shanaev and Gibson, SSRN 4215708, 11 September 2022 version](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4215708)
  report support for some retracement levels in FX and equity indices. Their
  abstract lists 61.2% among important levels and reports weaker prediction
  when adding levels including 78.6%. Their portfolio result concerns S&P 500
  stocks. This is a different test from a 61.8%–78.6% entry following a
  no-gap CHoCH.
* [Mahadzva, *The Fibonacci Illusion*, SSRN 7430898, 2026](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7430898)
  reports weak support for the reverse direction in a **38.2%–61.8%**
  continuation setup, short of conventional significance in the pooled test.
  The same researcher produced the SMC paper. This band only shares one
  endpoint with B. The abstract reports samples
  through September 2026 while the listing gives July as the writing date.
  The version history and timing of the specifications remain uncertain.

For B the two SSRN claims are abstract-level leads. The
[lab's 70.2% entry](strategies/B.md) is the arithmetic midpoint of the proposed band.
None of these sources shows that price should favour that midpoint. A defensible
test freezes the anchors when known and compares levels using the *same
eligible moves*.
Comparing A directly with B changes both the presence of an entry gap and the
placement rule. That comparison ranks complete policies and cannot isolate a
Fibonacci effect.

## Trend, time of day and news compete with the chart explanation

[Hsu, Taylor and Wang, 2016](https://www.sciencedirect.com/science/article/pii/S0022199616300472)
report predictive and profitable technical rules after a stepwise check for
data snooping across over 21,000 rules, 30 currencies and 45 years of daily
data. This gives reason to retain simple technical benchmarks. It gives no
estimate of the value of five-minute entries.
[Neely, Weller and Ulrich, 2009](https://doi.org/10.1017/S0022109009090103)
found that earlier filter and moving-average gains disappeared by the early
1990s in their subsequent-sample analysis. [Neely and Weller, 2003](https://www.sciencedirect.com/science/article/pii/S0261560602001018)
found intraday predictability before costs, with no excess returns under their
realistic cost and trading-hour assumptions. Rule family, horizon, period
and implementation all matter.

There are also specific intraday explanations for apparent sweeps and turns.

* [Ito and Hashimoto, 2006](https://www.nber.org/papers/w12413) document
  different daily activity patterns across trading centres and an association
  between transaction frequency and spreads in EBS data.
* [Krohn, Mueller and Whelan, Bank of Canada, 2021](https://www.bankofcanada.ca/2021/10/staff-working-paper-2021-48/)
  document intraday dollar drifts and reversals around three benchmark
  fixings. An apparent C reversal could be concentrated around these times.
* [Andersen et al., 2002](https://www.nber.org/papers/w8959) link unexpected
  macroeconomic announcements to abrupt dollar exchange-rate changes.
  [Federal Reserve IFDP 903, 2007](https://www.federalreserve.gov/pubs/ifdp/2007/903/ifdp903.htm)
  documents volume increases after US releases even when the figures match
  expectations, and weaker activity around UK holidays.

Use time-of-day and weekday breakdowns as diagnostics. Event labels need a
date-effective, time-zone-aware calendar. A filter available before an
announcement could use the then-known schedule. An after-the-fact surprise or
revised figure would contaminate that decision. If reliable timestamps are
absent, report the limitation and leave these effects unresolved.

## Why execution can change the answer

* **A touch may occur on the wrong side.** [MetaTrader 5's order definitions](https://www.metatrader5.com/en/terminal/help/trading/general_concept)
  check standard OTC buy limits against ask and sell limits against bid.
  Protection and take-profit checks use bid for longs and ask for shorts.
  A bid low reaching a buy limit can coexist with an ask that stayed above it.
  Activation, available quantity and fill are separate assumptions.
* **A bar loses sequence.** A long already open at 100, with a stop at 98 and
  a target at 104, can see either 105 or 97 first in a bar opening at 100
  and closing at 101. Both paths have identical OHLC. A pending entry and two
  exits create even more possible paths. The illustrative numbers are
  invented. [MT5's tick documentation](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation)
  describes generated ticks when minute bars lack ticks, ignored ticks when
  minute bars are missing and different spread handling. Audit actual coverage
  even when using a real-tick setting.
* **Partial exits require their own mechanics.** The same
  [MT5 guide on take profit and trailing stops](https://www.metatrader5.com/en/terminal/help/trading/general_concept)
  describes a position's ordinary take profit closing the whole position and
  native trailing running in the terminal. A simulated half exit therefore
  needs explicit volume, sequence, costs and restart behaviour. Ordinary stops
  can slip through gaps, as illustrated by this
  [broker's execution FAQ](https://www.forex.com/en/help-and-support/desktop-trading-platform/).
  The example cannot certify historical terms for the lab's source.
* **Tight stops magnify friction.** For an illustrative mid-price model, one
  pip of round-trip friction is 0.20 of a five-pip planned stop distance and
  0.05 of a twenty-pip distance. Use actual side-specific prices in a quote
  simulation. Charging the spread again would double count it. Fees, financing,
  adverse fills and currency conversion still require separate accounting.

## Experiments that could distinguish the explanations

These are optional development diagnostics. They do not expand the three
candidate strategies or license any run on reserved data. Declare each test
and its analysis before looking at outcomes. Keep the same dates, limits,
costs and causal event ordering as its parent wherever the comparison permits.

| Question | Comparison | Evidence against a special pattern effect |
|---|---|---|
| Does the gap add information to A? | Compare eligible turns with and without a gap at the same decision horizon, matched on instrument, direction, session and pre-event volatility. Use a common fixed-horizon response before testing different entries. | Similar forward movement after matching, or only the qualifying candle accounts for the difference. |
| Does the exact order block matter? | On the same A opportunities compare a prespecified alternative pullback level, with offsets fixed before replay. Report reach distance and fill frequency alongside net return per opportunity. | A generic retracement works equally well, or better per-fill returns come only from ignoring many unfilled setups. |
| Does B have a special depth? | Keep the original anchors. Compare predefined neighbouring bands of equal width with the same within-band rule. Separately compare a simple fixed-depth limit. | The measured advantage moves with width or follows a smooth depth relationship with no local advantage in the proposed band. |
| Does the sweep help C? | To avoid defining the sample by the sweep itself, index both groups at the first test of the intact child swing under the same H1 trend. Compare confirmed turns with and without a breach and reclaim. Also count all breached levels that fail to reclaim. | The benefit disappears after conditioning on time and volatility, or ends before the order can be active. |
| Does the partial exit help? | Replay identical filled entries through separately declared exit policies, then compare complete capital-constrained paths. | Lower volatility comes with a larger reduction in net return, or executable lot steps prevent the proposed split. |

Include no-fill and blocked opportunities in the counts, and report unmatched
observations. Offset, matching and horizon choices are additional trials.
The [Sullivan, Timmermann and White study, 1999](https://onlinelibrary.wiley.com/doi/10.1111/0022-1082.00163)
illustrates why the full family of examined rules matters when assessing the
best result. Use these controls to explain failures. Any change prompted by
the results becomes a new hypothesis requiring fresh evaluation. A small or
imprecise difference can remain inconclusive.

## Search scope and evidence limitations

The public search covered the educator's name with strategy and performance
terms, ICT and SMC with CHoCH, order blocks, sweeps and fair value gaps,
Fibonacci retracements with FX and comparison levels, and intraday trading
with order flow, costs and data snooping. It included central bank and BIS
research, journal publisher pages, NBER, university repositories and targeted
SSRN and arXiv searches. Priority went to original studies with identifiable
instruments, methods and limitations. Some conclusions rely on abstracts or
publisher summaries. This is a targeted review. Unindexed research, private
results and later revisions may change the evidence.

Search results included [commercial aggregate gap statistics](https://yuratrading.com/blogs/fair-value-gap-strategy)
covering 2016–25, [other public sweep diagnostics](https://www.expeed.co.jp/ict-buy-side-sell-side-liquidity-an-empirical-test/)
and the overlapping FX studies above. The [candlestick study](https://www.mdpi.com/2227-7390/8/5/802)
also exposed the outcome of an illustrative EUR/USD trade on 14 July 2010
in its Figure 13 caption. Treat prior exposure to public examples
and aggregate outcomes, including material through 2026, as part of the
date review before designating any untouched period. No lab price file or
account was inspected for this literature review. The search supplies neither
an independent audit of ComLucro's trading nor an eligible validation window.
