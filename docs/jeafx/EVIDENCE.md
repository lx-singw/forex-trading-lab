# JeaFx · Evidence for the four trading hypotheses

[Research guide](README.md) · [Source catalogue](SOURCES.md) · [Casebook](CASEBOOK.md) · [Benchmarks](BENCHMARKS.md)

Independent literature review · 21 December 2026 · No lab backtest

**The best-supported reason to study these setups is that order placement,
trading activity and price responses vary around identifiable levels and
times.** The evidence becomes much thinner at the point where a trader must
choose a particular base, decide whether to wait, predict the direction of
the next move and get an executable price. I found no independent evaluation
of the four exact JeaFx interpretations under comparable costs and chronology.

| Proposed setup | What would have to be true | Most informative comparison |
| --- | --- | --- |
| A · First retest | The base that preceded a break remains unusually informative at its first eligible return. | Comparable pullbacks into equally reachable areas after similar breaks |
| B · Confirm and retest | Losses avoided by waiting outweigh the missed winners, altered entry and extra friction. | A and B on the same parent opportunities, including those that never confirm |
| C · Exhaustion and sweep | Weakening momentum and rejection add predictive information beyond a normal failed break into a zone. | Similar approaches with each of those conditions present and absent |
| D · Swing alignment | Weekly direction adds information and the daily refinement plus lower-timeframe entry preserve it after holding costs. | Weekly direction alone, then the incremental effects of location and timing |

These are questions for research. The comparison ideas here are optional
diagnostics. Each would require advance specification and its own trial
record before use. They do not alter the four proposals.

## What is observable at a supply or demand zone?

JeaFx's [public description of price-action concepts](https://jeafx.com/lesson/good-trades-phase-1/)
connects structure, supply and demand, liquidity and momentum. The
[supply and demand worksheet](https://jeafx.com/wp-content/uploads/2024/03/Supply-Demand-Cheat-Sheet.pdf)
illustrates how chart readers might connect a departure with a later entry.
There are three different claims to separate in such a picture.

1. **Price previously moved away from the area.** A feed's completed candles
   can establish that observation. The first time we know it is after the
   required departure and structure break. A reaction during that formation
   cannot count as a later executable retest.
2. **Trading interest remains there.** In [BIS Working Paper 405](https://www.bis.org/publications/working-paper-405-information-flows-foreign-exchange-markets-dissecting-customer-currency-trades),
   Menkhoff and colleagues report that customer order flows contain information
   about future FX returns. Predictive content differs across types of customer.
   That study used actual customer transactions. A candle cannot reveal how
   many orders remain, who placed them or whether they were withdrawn. The
   [BIS review of FX execution](https://www.bis.org/publications/qr-201912/fx-trade-execution-complex-and-highly-fragmented)
   explains how dealers can match orders internally and how participants
   transact across multiple venues. A local quote stream sees only part of
   this activity.
3. **That interest will reward a specific entry.** [Gau and Wu, 2014](https://www.sciencedirect.com/science/article/abs/pii/S1042443114000109)
   report substantial informational content in patient limit orders on EBS
   for EUR/USD and USD/JPY. [Chaboud, Hjalmarsson and Zikes, 2020](https://www.federalreserve.gov/econres/feds/the-evolution-of-price-discovery-in-an-electronic-market.htm)
   find that the contribution of limit orders to price discovery rose and
   prices adjusted faster over their ten-year study. Both papers use message
   or order information unavailable in an ordinary candle. Informed orders
   can change today's price without providing a predictable bounce days later.

For this project a zone can be identified by its formation time, boundaries
and subsequent quote history. “Unfilled institutional orders” remains a
possible interpretation outside the measurements. Even a successful result
would demonstrate a property of the tested price rule on the sampled feed.

## A · Is the first return special?

### Evidence on barriers and their age

[Osler, *Support for Resistance*, 2000](https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html)
tested levels supplied to customers by six FX firms. The
[New York Fed summary](https://www.newyorkfed.org/newsevents/news/research/2000/rp000622a)
reports that these levels helped anticipate interruptions to intraday trends
in 1996–98, with differences by firm and exchange rate. Advance publication
matters. It prevents drawing the line through the best subsequent reaction.
Even a correctly predicted pause may fail to cover the spread or reach a
profit target before the stop.

[Chung and Bellotti, 2021, sections 3–4](https://arxiv.org/abs/2101.07410)
provide a particularly useful challenge to A. Using rolling extrema and
price bands, including an intraday EUR/USD series from 2018, they report
more bounces at levels with more previous bounces, alongside weaker effects
as levels age. This work uses different definitions and a bounce statistic.
It provides a reason to examine **age and prior contacts separately**. A
general belief that each revisit consumes the available demand cannot be
deduced from these findings.

There is a selection problem in both directions. For example, only a level
that survives its first encounter can record a second successful bounce.
Conversely, a fresh zone close to price may be reached quickly while an
equally fresh but distant zone may never be tested. An apparent first-touch
effect can therefore reflect time since formation, distance or survival.

### What would distinguish the proposed explanation?

- Register every qualifying base at the first decision that can know the
  break. Include unvisited zones, zones crossed before activation and gaps
  straight through the range. Record the spread and volatility known at that
  decision, the width relative to recent movement, the distance to the zone
  and the size of the departure.
- Compare reactions with predeclared reference areas constructed from
  earlier information. Match reach distance, width, direction, time of day
  and volatility as far as the sample allows. Use the same observation
  horizon and executable-side exit rules. Report unmatched observations.
  A distant reference area with few touches is a poor control.
- Separate first arrival, quote eligibility, actual modelled fill and movement
  after fill. A frequent small bounce with worse losses when the level fails
  would undermine the case for direct entry. If nearby comparison areas
  perform similarly, ordinary retracement depth could explain the result.

This interpretation also faces competition from simpler signals. In
[Chang and Osler, 1999](https://doi.org/10.1111/1468-0297.00466), a different
technical pattern in exchange rates produced profits yet was dominated by
simpler rules. That is a good reason to keep this lab's existing benchmarks
on the same price path as the new candidates.

## B · Does the later entry earn back the wait?

Waiting for a smaller-chart break and subsequent retest changes who qualifies,
when capital is committed, the entry price and often the size of the stop.
An apparent improvement in win rate can arise even if the total opportunity
is worth less. A limit entry can also select the cases where price is already
moving back against the desired direction.

[Lo, MacKinlay and Zhang, 2002](https://www.sciencedirect.com/science/article/pii/S0304405X02001344)
compared observed limit-order executions for large US stocks with estimates
based on price crossings or transactions. Those proxies were poor substitutes
for actual fills. The [authors' summary](https://web.mit.edu/~alo/www/Papers/limit10.html)
distinguishes first fill from completion. Equity queue behaviour cannot
calibrate a retail FX broker. The transferable warning is that even a trade
print or a quote through the level leaves execution assumptions to verify.

### Keep the same starting population

Pair A and B at the point where the common parent zone and break are known,
before seeing confirmation. For any differences in parent eligibility,
report both the common subset and each policy's complete opportunity set.
For an eligible parent, classify the observed sequence.

| Later history | What a comparison restricted to completed B trades loses |
| --- | --- |
| First touch fails immediately | A possible loss that B avoided |
| First touch runs directly to the objective | A possible gain that B sacrificed |
| A smaller break occurs but its retest never arrives | Further cost of the second wait |
| Both entries fill | Differences in arrival time, entry, exit, planned size and realized costs |
| A quote or order sequence is unknowable | A data limitation that can bias either side if silently removed |

**Invented illustration.** Consider 100 common eligible zones under constant
one-unit planned risk, with complete evidence and no capacity conflicts.
Assume A earns 0.10 net units on average across 60 fills. B earns 0.20 net
units across 20 fills. Their totals are 6 and 4 units respectively. B earns
twice as much per fill but less per original opportunity. Neither figure
describes JeaFx performance.

Use zero contribution for a known no-trade outcome when measuring the
original opportunities. Keep unresolved observations separate. Track the
price movement already spent on confirmation so it cannot be credited to
B. Then compare the actual account paths, including positions that prevent
later entries. A second diagnostic can hold exits and risk constant where
feasible to separate timing from sizing. If B's measured gain disappears
once missed setups are included, the higher conditional hit rate did little
for the complete policy.

## C · A sweep can precede continuation as well as reversal

The [February 2024 recap](https://jeafx.com/february-2024/) describes an
EUR/USD sale after a slowdown and sweep near refined ten-minute supply.
The [source catalogue](SOURCES.md) distinguishes the details attributed to
that report from the lab's formal rejection test and mirror-image buy.
A retrospective example starts with a known outcome. To evaluate
the idea fairly, start with all qualifying approaches, including those that
accelerate through the reference.

Three different pieces of evidence bear on that choice.

* **Stop orders can fuel the breakout.** [Osler's bank-order study](https://www.newyorkfed.org/research/staff_reports/sr125.html)
  documents clustering near round prices and differences between stop and
  take-profit orders. [Her study of currency price cascades](https://www.newyorkfed.org/research/staff_reports/sr150.html)
  finds rapid movement near probable stop clusters. These related studies
  do not locate stops at an arbitrary prior wick. They give a reason to
  expect failures with unusually large adverse moves.
* **The direction can depend on the horizon.** [Caporale and Plastun](https://dspace.brunel.ac.uk/handle/2438/20567)
  report that abnormal FX moves often continued during the same day and
  reversed the following day. Their [working paper](https://www.brunel.ac.uk/economics-finance-and-accounting/research/pdf/1909-Mar-GMC-Overreactions-and-trading-strategies.pdf)
  studies five pairs over 2008–18. A finding about unusually large daily
  moves cannot determine the next intraday candle. The size of the completed
  day is also unavailable to a decision earlier that day.
* **Information beyond price may matter.** [Cespa et al., 2022](https://doi.org/10.1093/rfs/hhab095)
  associate stronger next-day currency reversals with unusually low OTC
  trading volume. Shortening candle bodies, fewer broker ticks and falling
  market-wide transaction volume measure different things. A chart-based
  exhaustion definition needs its own evidence.

### Disentangle exhaustion from rejection

Freeze the prior reference and the momentum measurement before the sweep.
Keep the lead-in separate from the rejection candle. Smaller net progress
can result from increased two-way movement even if the high-low range grows.
A volatility contraction can shorten all candles without a directional
change. Report directional progress, overall range and spread separately.

An exploratory comparison could use four groups at a common, predefined
observation deadline inside the same type of zone.

| | No qualifying breach and reclaim | Qualifying breach and reclaim |
| --- | --- | --- |
| No measured slowdown | Baseline response at the zone | Response after rejection alone |
| Measured slowdown | Response after slowdown alone | Joint condition proposed for C |

Also tabulate outright breaks, failures before the deadline and moves
already complete by that time. A baseline that quietly drops early failures
would favour patience. Measure subsequent direction from the same deadline
for this diagnostic, and keep the actual policy's entry clock in its own
ledger. If the effect lies entirely inside the rejection candle or rejection
alone explains the outcome, the extra exhaustion condition lacks support.
If the groups rarely occur in similar conditions, report that the separate
effects remain unresolved.

## D · What carries from a week to an hourly entry?

The [JeaFx swing guide](https://jeafx.com/wp-content/uploads/2025/02/jeafx-swing-trading-strategy.pdf)
uses a weekly starting point. The proposed study then refines the area on
the daily chart and looks for timing on H4/H1. Several distinct meanings of
momentum can be mistaken for evidence for this chain.

| Research | Finding | Difference from D |
| --- | --- | --- |
| [Raza, Marshall and Visaltanachoti, 2014](https://www.sciencedirect.com/science/article/pii/S0261560614000400) | Momentum in relative rankings across 63 currencies over one to four weeks | A portfolio of stronger versus weaker currencies differs from forecasting the direction of one pair from its weekly swings. |
| [Moskowitz, Ooi and Pedersen, 2012](https://www.aqr.com/insights/research/journal-article/time-series-momentum) | An instrument's own past return had predictive value across 58 futures and forward contracts, with a prominent 12-month lookback. | The instruments, horizons and entry method differ, and the sample spans several asset classes. |
| [Huang et al., 2020](https://www.sciencedirect.com/science/article/abs/pii/S0304405X19301953) | Much weaker evidence in individual-asset tests of the 12-month to one-month relationship | A result pooled across markets can overstate support for a single instrument. |
| [Menkhoff et al., BIS Working Paper 366](https://www.bis.org/publications/working-paper-366-currency-momentum-strategies) | Currency momentum differed from carry and faced material practical barriers to exploitation. | Directional price movement, financing effects and implementable net profit need separate attribution. |

Treat all entries against one weekly thesis as related. Ten lower-chart
signals can reflect one macroeconomic event. Weekly, daily and hourly bars
also reuse many of the same observations. Counting them as three independent
votes exaggerates the information available.

Record what each completed weekly decision predicts over a fixed horizon,
then how many directions yield a daily zone, a reachable refinement, an
eligible trigger and an actual fill. Compare the complete policy with a
simpler direction-only benchmark under the same risk and calendar. If an
hourly rule and a four-hour rule are alternatives, choosing the better one
afterwards is another trial. If they operate in sequence, a lower bar inside
the still-open higher bar cannot use its final high, low or close.

For multi-day exposure distinguish underlying price return, executable
spread, financing by direction, commission, conversion and any reopening
gap. [One broker's rollover description](https://www.forex.com/en/about-us/financial-transparency/rollover-rates/)
illustrates how overnight credits and debits can arise. Historical symbol
terms, holidays, rollover cutoffs and charges need independent verification
for the instrument under study. A result driven by favourable financing,
a single weekend or a handful of weekly trends would weaken a broad claim
about the chart sequence.

## Common causes and execution checks

**Time of day and news.** [Krohn, Mueller and Whelan](https://onlinelibrary.wiley.com/doi/10.1111/jofi.13306)
document systematic intraday movements and reversals around FX benchmark
fixings. [Lee and Wang, 2020](https://www.sciencedirect.com/science/article/abs/pii/S138641811830243X)
find currency jumps cluster in time and occur more frequently around
scheduled information releases. The [Federal Reserve's EBS study](https://www.federalreserve.gov/pubs/ifdp/2007/903/ifdp903.htm)
describes one release with a nearly immediate price jump followed by a
later volume surge. A conspicuous departure or apparent failed break may
be a scheduled market event. Record session, local daylight-saving regime,
weekday and distance to then-known announcements where verifiable. Revised
outcomes or today's calendar cannot determine a historical entry.

**Liquidity can change during the signal.** [FCA Occasional Paper 63](https://www.fca.org.uk/publications/occasional-papers/op-63-hfts-dealer-banks-liquidity-fx-trading)
reports different responses from dealer banks and high-frequency liquidity
providers before announcements and under severe stress. The
[BIS investigation of sterling on 7 October 2016](https://www.bis.org/media-releases/20170113-report-sterling-flash-event-released-markets-committee)
identifies the time of day, option hedging and stop execution as contributing
factors. An extreme example cannot estimate normal fill probabilities. It
illustrates why a thin market, a price jump and an adverse fill can occur
together. Model stops at available executable prices with slippage and
preserve overshoots in both loss and drawdown statistics.

**A chart touch is an observation.** The [MT5 order definitions](https://www.metatrader5.com/en/terminal/help/trading/general_concept)
use ask for an ordinary OTC buy limit and bid for a sell limit. Long exits
depend on bid and short exits on ask. An apparent retest visible on a bid
chart can miss a buy order. Use ordered, paired observations. Separate
activation, crossing, assumed fill, adverse movement and exit. If a single
bar permits either the target or the stop first, it cannot certify which
occurred. Document the unresolved path. Account for commissions, slippage
and variable spread without charging the spread twice.

[Neely and Weller, 2003](https://www.sciencedirect.com/science/article/abs/pii/S0261560602001018)
found no excess returns from the intraday methods they tested under realistic
trading hours and costs. This bears particularly on narrow refinements. For
the same monetary risk, halving a price stop roughly doubles the uncapped
position size and therefore doubles a proportional per-unit fee. Report
the effect of actual lot rounding, size limits and rejected trades.

## Reading any future result

1. Separate the chart question, the executable entry and the net account
   outcome. A higher bounce rate can coexist with lower realized equity.
2. Compare common calendar returns including idle periods. Show how much
   exposure each rule took, how often it was blocked and how concentrated
   gains or losses were across weeks, pairs and directions. Preserve time
   dependence and shared currency exposure in uncertainty estimates.
3. Count the complete search, including discarded pivots, alternate zones,
   expiry rules, timeframe choices and filters.
   [Bajgrowicz and Scaillet, 2012](https://www.sciencedirect.com/science/article/pii/S0304405X1200116X)
   found that selecting future winning technical rules in advance proved
   elusive in their long Dow Jones study. Its relevance here is methodological.
4. An improvement over a weak benchmark can still lose money. Require an
   absolute after-cost comparison with staying out, a paired comparison with
   existing strategies and separate evidence from untouched later observations.
   Sparse or unresolved evidence leaves the question open.

## Search boundary and prior exposure

This targeted public review searched JeaFx teaching material and economic
research using supply and demand bases, first retests, confirmation entries,
structure breaks, support and resistance, FX order flow, limit execution,
overreaction, reversal, momentum horizons, news, liquidity, financing and
technical-rule selection. Sources include original author versions, central
bank and regulator reports, journal pages and a preprint. Several journal
findings were available only through abstracts or indexed publisher extracts.
This review did not examine private course material or a complete trade
ledger and did not verify JeaFx's personal results. Unindexed or unpublished
research may exist.

Published results and case descriptions were visible during review. These
include 1990s FX levels, 2008–18 currency research, the 2018 EUR/USD barrier
example, the Swiss franc de-peg discussed by the FCA and the 2016 sterling
event. Search results also exposed descriptions of JeaFx teaching charts,
including the [higher-timeframe example](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf)
and swing guide. Upload dates alone cannot date the illustrated market
periods. Log this exposure alongside the February 2024 source example in any
future date review. No underlying price archive, broker account or lab
validation file was opened for this review. No date range is certified
untouched by this document.
