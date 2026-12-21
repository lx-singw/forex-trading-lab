# Trader Mayne · What would make the pattern worth trading?

[Research guide](README.md) · [Review of reported results](CLAIMS.md)

**Independent evidence review · 21 December 2026**

The hardest distinction runs through all five ideas. A level can attract
a reaction, a trader can predict the direction of that reaction and the
trade can still lose money. How far price moves, how quickly the trader
can act and whether it first crosses the stop all matter. The gap between
those questions is particularly large when a daily Bitcoin illustration
becomes a five-minute EURUSD decision.

The sources below range from studies of actual currency orders to
working papers about retail chart patterns. I found no independent
reproduction of these exact five proposals with complete executable
EURUSD observations, chronological validation and all costs. The
comparisons suggested here would help interpret a future study. They do
not add extra trading rules or runs to the primary plan.

| Question | What existing evidence makes plausible | Most important competing explanation |
| --- | --- | --- |
| A · Swing failure | A prior level can interrupt a move | Stop orders can accelerate the break. Selecting only recoveries hides that competition |
| B · Structure and optimal trade entry | A pullback can offer better terms within an existing trend | Trend, entry depth and reward geometry can explain a result without any special ratio |
| C · Breaker block | Traders may respond to a failed level on a later visit | An ordinary breakout and retest may explain the same opportunity |
| D · Five-minute entry | A fast move can leave a recognizable gap between surrounding bars | News, price discovery and unavailable fills can account for apparent precision |
| E · Power of Three | FX activity and direction vary through the day | Session overlap, scheduled news and benchmark trading can create similar sequences |

## A · When should a broken swing reverse?

Mayne's [swing failure lesson](https://www.youtube.com/watch?v=kIcgArETaus)
and [Bitcoin discussion](https://www.youtube.com/watch?v=pmiSf7txM60)
motivate looking for a move through a known extreme and a close back
inside. The [claims review](CLAIMS.md) handles his reported statistics.
The independent question is what can still be earned **after** the
recovery becomes observable.

Three results from Carol Osler help distinguish the mechanisms.

1. [Levels distributed by six FX firms](https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html)
   had information about intraday interruptions, with substantial
   variation across firms and currencies. These levels were available
   beforehand. An interruption might last only long enough to produce a
   small retracement. It need not reach a target across the range.
2. [Actual currency orders at a large bank](https://www.newyorkfed.org/research/staff_reports/sr125)
   cluster around round numbers, with meaningful differences between
   buy stops, sell stops and take-profit orders. Profit taking can dampen
   a move near a level. Stops beyond it can reinforce the move. A prior
   swing coinciding with a round price mixes these explanations.
3. [Evidence on stop cascades](https://www.newyorkfed.org/research/staff_reports/sr150.html)
   links known clusters to unusually fast price moves. Effects associated
   with stops could last hours. A strategy buying immediately below the
   low and a strategy buying after the recovery face different risks
   even if both use the word *sweep*.

**The close changes the sample.** Consider an invented old low of
1.10000. Bid falls to 1.09950 and the candle closes at 1.10030.
The eight-pip recovery has already happened when the close confirms the
signal. With the next offer at 1.10045, a 1.09940 stop and a 1.10150
objective, remaining gross room is 10.5 pips above and 10.5 below. The
same drawing measured from the old low shows 15 pips above and six below.
The apparent 2.5-to-1 opportunity has become 1-to-1 before fees or
slippage. An earlier resting order would also have been exposed on days
that never recovered.

Count every eligible first breach. Separate no recovery, recovery too
late, confirmed opportunity, insufficient room, missed order and fill.
Compare the direction after the **same decision time** against a simple
continuation reading. Record the fraction already spent in the reclaim,
the time below or above the reference, its age and proximity to a round
price. A chart marked only after a successful reversal cannot supply
these denominators.

## B · Does a particular retracement add anything to trend?

The [Structure + OTE playbook](https://www.chartfanatics.com/strategies/structure-ote)
asks for a larger structural move, a pullback into a marked area in the
appropriate half of the range and smaller-chart confirmation. Its
midpoint divides the range. The name *optimal trade entry* does not by
itself specify a precise Fibonacci order price.

**Why the broader trend matters.** [Moskowitz, Ooi and Pedersen](https://fairmodel.econ.yale.edu/ec439/mosk.pdf#page=1)
document return persistence over one to twelve months across a set of
futures and forward markets including currencies. This supplies a reason
to compare a trend-conditioned entry with a simpler trend rule. Those
horizons are much longer than a fifteen-minute entry. They cannot tell
us whether one intraday swing is the correct one or whether a pullback
will occur before the next high.

**Why the range width matters.** [Tsinaslanidis, Guijarro and Voukelatos](https://www.sciencedirect.com/science/article/abs/pii/S0957417421012495)
automated the identification of retracements in three equity markets.
They found no statistically distinguishable bounce advantage for
Fibonacci zones over other zones. Wider zones made bounces easier to
identify. The equity setting limits transfer, but the methodological
warning applies directly. A broad half-range and a narrow band have
different chances of being visited.

[Barot's futures working paper](https://mpmmarkets.com/research/do-fibonacci-pullbacks-actually-make-money)
uses a blind halfway retracement and separate 38.2% tests with hourly
confirmation on two US index and two metal contracts. A positive result
under a holding-period exit was matched or exceeded by random entries
with the same holding rule. It concerns long trades in those contracts.
It does not test Mayne's exact swing selection, breaker or EURUSD.

### A geometric advantage can be completely mechanical

Imagine an upward move from 100 to 120, with the old low and high as
fixed stop and target for illustration. A buy at 110 has ten units of
room each way. At 105 it has fifteen to gain and five to lose. Gross
reward relative to risk triples solely because the entry moved. Under
a fair unit-step random walk with those absorbing boundaries and no
costs, the chance of reaching 120 first falls from one half to one
quarter. Both entries have zero expected gain in that artificial
example. The ratio alone cannot settle expectancy.

For any later component study, hold the original extremes, time of
availability, trend, risk policy and exit fixed. Compare the broad
discount or premium idea with a similarly wide alternative at a
comparable depth and with no extra ratio requirement. Include the
trends that never pull back. Preserve the number of candidate levels
tried. A better fill among a few deep returns can coexist with lower
calendar earnings.

## C · What information survives a failed block?

Mayne's [breaker discussion at 16:18](https://www.youtube.com/watch?v=NSTmMdnQg7Y&t=978s)
raises a narrower question than general support and resistance. Does a
specific old area, once violated, add information about the next return
from the other side?

[Chung and Bellotti](https://arxiv.org/pdf/2101.07410#page=7) study
intraday barriers using minute prices including 2018 EURUSD. Their
algorithm finds an association between previous bounces and another
bounce, with evidence of decay. This is a plausible reason to keep the
age and history of a reference. Repeated defense from one side does
not establish that a violated level will reverse its role on the other
side. Equally, uninterrupted continuation after the break can leave a
perfectly chosen retest order unfilled.

An institutional explanation needs much stronger evidence. The [BIS
description of FX execution](https://www.bis.org/publications/qr-202512/fx-trade-execution-landscape-through-prism-2025-bis-triennial-survey)
describes fragmented trading with dealers matching much client flow
internally. A candle on one feed cannot identify the owners, remaining
size or motives of orders at the marked price. A reversal can result
from a position being closed, new trading, hedging or repricing.

**Three comparisons answer different questions.**

- On all eligible breaks, did waiting for a retest help after counting
  both missed continuations and avoided losses?
- Among opportunities where a retest could be placed in time, did
  Mayne's specific candle area add information relative to the broken
  swing price alone? Match depth and distance to protection. Otherwise
  the comparison inherits the geometric effect in B.
- With the same broad context and first breach, how often did the
  recovery in A precede the structure break in C, and how often did
  the price never offer the later entry? If B already uses C for
  confirmation, keep a common event identity.

Freeze the chosen block before observing the return. Retain the exact
event when it first became recognizable. A price reaching the proposed
entry inside the candle that first certifies a structure break cannot
fill a new order conditional on that close.

## D · Does a five-minute gap offer an executable advantage?

[Bootcamp episode 13](https://www.youtube.com/watch?v=pTJVkWNSNOw)
places the smaller break, strong move and pullback in a larger context.
In [episode 14](https://www.youtube.com/watch?v=DeH_2CKtnTU&t=53s)
Mayne qualifies its use around large reversals and discusses slower
confirmation. Record the context before the outcome. Calling a setup
a major reversal because the five-minute trade subsequently failed
would decide the classification using the result.

### The three-candle geometry

For a bullish fair value gap, the third candle's low exceeds the first
candle's high. Reverse highs and lows for a bearish gap. Suppose the
first high is 1.10000, the middle candle goes from 1.09990 to 1.10080
and the third low is 1.10040. The outer ranges leave four pips between
them. The middle candle could have traded at every intermediate price.
This geometry says nothing decisive about whether any prices were
skipped or outstanding orders remain. Even the four-pip interval can
disappear under another choice of bar boundaries.

Distinguish the first return to 1.10040, the midpoint at 1.10020, a
full return to 1.10000 and a subsequent profitable reaction. In an
invented retest of the midpoint, bid/ask of 1.10020/1.10032 touches
the midpoint on a bid chart while the offer is still 1.2 pips higher.
A buy limit requiring ask at or below 1.10020 would be unfilled on
that quote. See [MetaTrader's OTC chart convention](https://www.metatrader5.com/en/terminal/help/trading_advanced/price_data),
[order sides](https://www.metatrader5.com/en/terminal/help/trading/general_concept)
and [CME's comparison of exchange and retail execution](https://www.cmegroup.com/articles/2026/the-limits-of-limit-orders-in-retail-fx-cfd-trading.html).
If price keeps falling, the order may finally fill on a path that
immediately threatens the stop. Include the unfilled bounces.

### The closest empirical leads

These are recent working papers, with differing instruments and
definitions. They deserve less evidentiary weight than an independent
reproduction with the same evidence and complete rules.

| Source and access | What the author reports | Limit on interpretation |
| --- | --- | --- |
| [Kondapally, indexed SSRN abstract](https://doi.org/10.2139/ssrn.6032676) | Less steep gaps in a multi-asset sample had stronger subsequent reactions | A raw price change per second changes with quotation units. Reaction strength alone does not give net results or validate selecting stronger displacement |
| [Barot, public research report](https://mpmmarkets.com/research/does-the-fair-value-gap-strategy-work) | Some reactions exceeded matched random levels. An apparently attractive coarse-bar result collapsed with finer sequencing, and the tested constructions did not establish a usable advantage | US index and metals futures. Sections 2 and 3 describe different timeframe sets. Ignoring exits during the entry minute can still miss real stops or targets. Use as a warning about event ordering |
| [Mahadzva, indexed SSRN abstract](https://doi.org/10.2139/ssrn.7430998) | Several sweep designs favored continuation in four major FX pairs. One structural-turn and gap combination looked stronger in the opposite direction | Independent definitions, including hourly examples. The indexed abstract does not establish all trial counts, fills or overlap with the lab. Selecting the opposite side after inspecting results would require fresh evidence |

For D the useful comparison holds the larger zone, break direction,
time, volatility and displacement comparable. Measure the incremental
contribution of a gap and the cost of waiting for its return. Count
complete breaks without gaps and gaps never revisited. Do not transfer
a reward from an earlier reaction to a later qualifying quote.

## E · Can the clock itself produce Power of Three?

[Mayne's lesson](https://www.youtube.com/watch?v=9LvhsU5YIBA)
describes accumulation, manipulation and distribution at different
scales. A small initial range, a move through one side and a larger move
the other way are observable in order. Calling the middle move deliberate
would require evidence about intent. Three alternative mechanisms have
empirical support in currencies.

**Participation and time zones.** [Breedon and Ranaldo](https://www.snb.ch/en/publications/research/working-papers/2011/working_paper_2011_04)
find local-hour effects in currency returns and order flow. A
[Federal Reserve study of interdealer EBS activity](https://www.federalreserve.gov/pubs/ifdp/2007/903/ifdp903.htm)
found particularly high activity when Europe and North America overlapped.
UK-specific holidays depressed trading even outside the UK. A small
overnight range can be breached simply because subsequent activity
increases. More crossings need not imply more profitable reversals.

**Scheduled information.** The same EBS research finds volume can jump
even when a release matches expectations. A sequence of repricing,
wider spreads and later trading can appear within one five-minute
candle. [One retail provider's spread guide](https://help.oanda.com/uk/en/faqs/market-conditions-spreads-impact.htm)
also flags openings, closings and news. Preserve the scheduled time as
known beforehand, any contemporaneously available release, observed
spread and earliest executable quote. A revised value cannot be the
original signal.

**Benchmark demand.** [Krohn, Mueller and Whelan](https://onlinelibrary.wiley.com/doi/full/10.1111/jofi.13306)
document a recurring strengthening of the dollar before FX benchmark
fixings and weakening afterward across nine currency pairs over
1999–2019. The timing shifts with daylight saving and the introduction
of reference prices. A fixing is a scheduled benchmark calculation,
distinct from a session opening. An apparent false move close to a fix
could arise from hedging or rebalancing.

Record the initial range before the later windows. Compare similar
weekdays, known volatility, range width, time to scheduled news and
time to fixes. Retain days with no breach, one-sided continuation,
both sides taken, reversal too early to trade and no later expansion.
[UK clock changes](https://www.gov.uk/when-do-the-clocks-change) and
[US clock changes](https://www.nist.gov/pml/time-and-frequency-division/popular-links/daylight-saving-time-dst)
can occur on different weekends. Preserve the named local clock and
the dated UTC conversion. A single candle containing both extremes
cannot prove which happened first. Weekly, daily and intraday readings
of the same move share evidence.

## What survives the change from Bitcoin to EURUSD?

[A study of 1,940 pairs on 38 cryptocurrency exchanges](https://link.springer.com/article/10.1007/s11156-024-01304-1)
finds strong time-of-day variation even with continuous trading. An
example of a [retail FX calendar](https://www.oanda.com/us-en/trading/hours-of-operation/)
shows weekly closures and instrument-specific hours. That example
cannot certify a historical lab feed. Fix the venue, quote convention,
daily and weekly boundaries, closure treatment and financing separately.
The first executable quote after a weekend may be far beyond a stop.
A Bitcoin result on exchange trades cannot supply an EURUSD fill,
stop distance or expected return.

## Evidence standards for the whole family

[Hsu, Taylor and Wang](https://doi.org/10.1016/j.jinteco.2016.03.012)
report predictability for some technical strategies across daily currency
series, even after accounting for a large rule search. [Neely and
Weller](https://www.sciencedirect.com/science/article/pii/S0261560602001018)
find no excess returns for the intraday approaches they studied under
realistic costs and trading hours. The markets, horizons and rules differ.
Neither study can decide which of Mayne's proposals would work.

Use common calendar observations and preserve dependence across shared
setups. Count every attempted swing width, displacement definition,
entry price, session boundary, exit and instrument, including abandoned
ones. Freeze the comparison family before opening validation. Publish
missed opportunities, realized costs, drawdown and concentration as
well as completed trades. A gross result driven by one period or lost
after spread and slippage is insufficient evidence.

### Search boundary and prior exposure

This review used published studies, working papers, publisher abstracts,
official documentation and lesson descriptions. Some SSRN records were
available only as indexed abstracts. No underlying orders, price archive,
private course or historical validation input was accessed. Literature
exposure includes 1990s FX levels, 1999–2004 interdealer activity,
1999–2019 benchmark results, 2018 EURUSD barriers, 2019–2026 futures
summaries, the 2025 FX survey and aggregate currency outcomes over
uncertain dates in the 2026 working papers. Include these in the wider
exposure review alongside the examples in [the claims audit](CLAIMS.md).
The [project context](../CONTEXT.md) and [plan](../PLAN.md) govern
reserved and previously studied periods. No dates are released by this
review.
