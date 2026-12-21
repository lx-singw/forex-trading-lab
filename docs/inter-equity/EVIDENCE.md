# Inter Equity · What does a sweep tell us?

[Research guide](README.md) · [Source audit](SOURCES.md) · [Common rules](RULES.md) · [Order model](EXECUTION.md)

Independent evidence review · 21 December 2026 · No lab backtest

**There is evidence that FX orders cluster and that exchange rates behave
differently near certain prices. The direction after a breach is the hard
part.** A rush of selling below a low can run out of sellers or trigger the
next wave of sales. Both paths start with the same low being crossed. A
rule that recognises only the first path after price has rebounded has
already used part of the move it claims to predict.

[Marco Accettone’s public curriculum](https://www.chartacademy.com/masterclass/liquidity-trading-system)
connects traps, inducement, engineered liquidity and entries at liquidity
blocks. The three proposals share a price history. They ask different
questions about that history. I found no independent net performance study
of these exact rules on comparable data.

| Lab question | Strongest competing explanation | What would distinguish them? |
| --- | --- | --- |
| A · Does a higher-timeframe objective and the sequence before a sweep help choose direction? | A nearby target often gets hit anyway. The apparent signal may simply select upward momentum before a dip. | Compare against the same initial opportunities with the intermediate break requirement relaxed. Examine how far each target is from the decision. |
| B · Does another defended reaction improve the subsequent opportunity? | Only longer-lived levels can survive to produce another reaction. | Keep the whole population before that extra wait. Separately examine levels of comparable age and reach. |
| C · Does a finer candle location improve the entry? | A narrower price band selects a different, often smaller set of trades. Spread changes can create a crossing. | Compare the number of opportunities, actual entry distances, executable costs and subsequent paths, including missed reversals. |

The comparisons below are ways to interpret or challenge a future result.
Any extra analysis beyond the adopted study plan would need its own
advance specification and trial record.

## How far the evidence reaches

A trader can mean two different things by *liquidity*. At a visible high,
Marco may infer orders that will generate buying if price rises through it.
In [the BIS discussion of market liquidity](https://www.bis.org/publ/r_qt0011e.pdf#page=1),
a liquid market allows prompt transactions with little price impact.
A burst of triggered buying can consume the available offers. A concentration
of potential orders above the high can therefore coexist with poor execution
for someone buying there.

| Claim | What a researcher would need |
| --- | --- |
| A low was crossed on this feed | The previously known level, quote side, timestamps and ordered observations |
| Stop orders were present at that low | Relevant order records with trigger conventions, amendments and cancellations |
| The breach triggered sales by earlier buyers | Order, position and execution records linked over time, with enough coverage to identify those participants |
| Someone deliberately caused that breach | Additional evidence of conduct and intent, such as communications and an investigation of trading around the orders |
| A particular entry was profitable | A prospective decision rule, executable prices, losses, costs and a complete set of opportunities |

### Orders, intent and alternative explanations

[Osler’s study of orders at a large FX bank](https://www.newyorkfed.org/research/staff_reports/sr125.html)
finds that requested prices cluster around round numbers. Stop-loss and
take-profit orders have different distributions, as do buy and sell stops.
That supports the possibility of concentrated order flow around visible
prices. It gives no count of the stops below a particular fifteen-minute
low. Roundness itself is a competing explanation for apparent success at
a selected pivot.

The [UK Financial Conduct Authority’s Barclays findings](https://www.fca.org.uk/news/press-releases/fca-fines-barclays-284432000-forex-failings)
document attempts to trigger client stops and describe trader communications.
This is direct evidence that such conduct has been attempted. The cases
were selected for investigation. They supply no rate of occurrence among
ordinary chart patterns and no attribution for a new wick.

A contrasting example comes from the [Markets Committee investigation of
sterling on 7 October 2016](https://www.bis.org/media-releases/20170113-report-sterling-flash-event-released-markets-committee).
Sterling fell sharply and recovered much of the move. The investigation
identified several contributors, including the trading hour, hedging of
option exposures and stop execution. A rapid recovery can be compatible
with many participants acting for different reasons. This extreme episode
cannot calibrate routine EURUSD risk.

### What transfers between spot FX and futures?

The [BIS review of the 2025 FX survey](https://www.bis.org/publications/qr-202512/fx-trade-execution-landscape-through-prism-2025-bis-triennial-survey)
describes a fragmented over-the-counter market. Dealers matched more than
80% of customer trades internally in the activity described. That figure
concerns customer trading across the surveyed market. It provides no estimate
of the coverage of any one retail feed. [Menkhoff and colleagues](https://www.bis.org/publications/working-paper-405-information-flows-foreign-exchange-markets-dissecting-customer-currency-trades)
find that the information in customer currency flow differs across customer
groups. A count of quote changes cannot identify who was buying or selling.

Even on an exchange, the displayed book has limits. [CME’s explanation
of futures orders](https://www.cmegroup.com/education/courses/things-to-know-before-trading-cme-futures/futures-order-types)
describes stop orders that become active following a qualifying trade.
An observer of resting bids and offers cannot simply count all those stops.
For currency futures the [difference between futures and spot prices](https://www.cmegroup.com/education/courses/introduction-to-fx/importance-of-fx-futures-pricing-and-basis)
also depends on interest rates and time to expiry.

An illustration in an equity index future can motivate a question about
EURUSD. It supplies neither a spot price level nor a EURUSD fill. A later
futures study would need the exchange, contract month, roll policy, tick
size, session breaks, triggering rules and trading costs for that contract.
A change of contract can create an apparent crossing in a joined series.
Keep the original observations on each side of a roll distinguishable.

## A · Direction, inducement and the Da Vinci sequence

The interview host [separates higher-timeframe direction from the entry](https://www.linkedin.com/posts/chartfanatics_chartfanatics-trading-liquidity-activity-7482335529808625664-WzzB).
For a proposed buy, the lab can ask whether a recovery after a four-hour
low is breached makes a previously selected high a useful objective. A
second question is whether a fifteen-minute rise through a local high K
before the undercut of a higher low L changes the prospects of that entry.
These questions can have different answers.

**Why a level might matter.** [Osler’s study of levels distributed by
six FX firms](https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html)
reports predictive information about intraday trend interruptions, with
variation across firms and currencies. The levels were available to
customers ahead of the outcome. The endpoint matters. A pause close
to a level gives little information about whether a distant opposing
pivot will be reached before the trade fails.

**Why a breach might keep going.** [Osler’s study of currency cascades](https://www.newyorkfed.org/research/staff_reports/sr150.html)
finds unusually rapid trends near documented stop clusters. The effects
associated with stops were larger and longer-lived than those associated
with profit-taking. Many findings persisted for hours. This is a specific
challenge to buying while a low is being taken. Record how far the move
continues and the worst executable price encountered before a recovery.
An eventual rally after a stop cannot repair the realised loss.

### Three ways a target can look better than it is

1. **Distance.** In an invented fair, independent one-tick random walk,
   start at zero with boundaries at +3 and −1. Stop on first arrival at
   either, without a time limit, gaps or costs. Expected terminal change
   is zero, so the upper-hit probability p solves `3p − (1 − p) = 0`,
   or 25%. Move the upper boundary to +1 and it becomes 50% with exactly
   the same price process. This is a mathematical illustration. Real prices
   can jump, a study can end early and management changes realised payouts.
   Compare objectives with comparable distances to both boundaries, measured
   relative to volatility known at the time.
2. **Survival.** A high selected because it remained untouched until the
   final sweep has passed an additional test. Fix the eligible high when
   the plan first becomes knowable. Count plans that reach it before entry,
   expire or fail. Redrawing the high after price passes it would erase
   the cost of waiting.
3. **Hindsight.** A pivot confirmed by later candles becomes available only
   after those candles close and arrive. A low inside a still-forming
   four-hour bar cannot use that bar’s eventual recovery. Preserve the
   original observation time, confirmation time and earliest executable
   time separately.

The [simple sweep control S](RULES.md) permits an undercut of L without
first requiring a close above K. S and A react to the same first crossing
when both qualify. The extra condition filters opportunities. It cannot
improve the price of a shared signal. With identical costs and no account
constraints, the difference comes from the trades A passes up. Separate
that effect from later differences in account size, open positions or
loss limits. Since both paths inherit the same four-hour plan, their
comparison cannot establish the independent value of that plan.

## B · Another reaction, another sweep or just more time?

The [host’s short example](https://www.linkedin.com/posts/chartfanatics_chartfanatics-trading-liquidity-activity-7483422728721534976-iOAS)
features a second excursion above highs after an intervening fall. A
reaction near a level that holds, a crossing of the level, and a later
return across it are three different observations. The lab’s extra
defended reaction before the eventual undercut tests a narrower claim.
A literal second sweep would be a separate variant.

[Chung and Bellotti’s study of temporary barriers](https://arxiv.org/abs/2101.07410)
includes one-minute EURUSD observations from 2018. Under their rolling
extrema method, levels with more prior bounces tended to bounce again
more frequently. The effect also varied with the age of the observations.
There are two implications for B. Reactions may carry information. Yet a
level that keeps holding can prevent the very breach needed for entry.
A study of bounces alone cannot measure the outcome **conditional on a
later breach**.

One rival explanation is the price grid. [Lallouache and Abergel](https://arxiv.org/abs/1307.5440)
studied EUR/USD and USD/JPY on EBS around a tenfold reduction in tick size.
Order concentrations persisted at prices allowed by the former grid and
halfway between them. They also found orders a tick ahead of clusters.
A group of almost equal highs can arise from quote conventions and
competition for execution priority. Record tick size, distance from round
prices and how much two visits actually differed in ticks and spreads.

### Preserve the cost of waiting

Suppose two otherwise eligible lows form at the same time. One is breached
immediately and price runs straight to the target. The other holds once,
is breached later and then fails. A review restricted to the second
reaction cannot see the first winner. Reverse their eventual outcomes
and the same omission hides a loss. Either bias is possible.

- For the policy comparison, start before the additional reaction. Keep
  parents that never revisit, those that pierce too soon and those for
  which the target is reached before entry. Count known abstentions as
  zero trading contribution. Preserve missing or unordered evidence as
  unresolved.
- In a diagnostic using one fixed risk unit per trade and identical
  treatment of shared triggers, sum the net outcomes of A signals filtered
  out by B. If those sum to a loss of three units, B gains three units
  relative to A by abstaining. Compare this with the actual simulated
  accounts. Different results there can reveal the cost of blocked
  opportunities or changes in sizing.
- For a diagnostic about the reaction itself, compare levels still eligible
  at the same elapsed time with similar prior movement, spread, location
  and volatility. Use only information available by that moment. Show
  how many levels have no comparable counterpart. This narrower diagnostic
  cannot replace the complete policy comparison.
- For the proposed link to JeaFx or ComLucro, establish whether the other
  rule would actually have entered and still held a position before the
  sweep. Its stop must be known beforehand and triggered on the appropriate
  quote side. A shared price path can establish overlap between simulated
  strategies. It cannot identify real counterparties.

### The clock can produce a convincing trap

[Savaser’s GBP/USD bank-order study](https://www.banqueducanada.ca/wp-content/uploads/2010/09/savaser.pdf#page=1)
reports increased stop placement several hours before scheduled news.
The [Federal Reserve’s EBS study](https://www.federalreserve.gov/econres/ifdp/trading-activity-and-exchange-rates-in-high-frequency-ebs-data.htm)
documents a specific release where price jumped before trading volume
surged. [Krohn, Mueller and Whelan](https://www.bankofcanada.ca/2021/10/staff-working-paper-2021-48/)
find intraday currency drifts and reversals around benchmark fixings.
A fifteen-minute push and reversal could reflect any of these timing
effects. Record the session, local clock changes, proximity to fixings
and known release schedules. A revised release value or a calendar
reconstructed with hindsight cannot justify skipping a losing trade.

## C · What precision costs at a liquidity block

[Chaboud, Hjalmarsson and Zikes](https://www.federalreserve.gov/econres/feds/the-evolution-of-price-discovery-in-an-electronic-market.htm)
find that limit orders contributed an increasing share of price discovery
in two currency pairs on EBS over ten years. Price adjustment also became
faster. An order book can convey information while an earlier candle’s
edge has little remaining value by the next visit. C uses the candle
to time a market entry. No standing order reserves its price.

A particularly relevant comparison is [Ben Omrane and Van Oppens, 2004](https://research.dial.uclouvain.be/server/api/core/bitstreams/b4472704-16de-4786-8a0d-5a575d0b4e11/content#page=1).
They tested twelve chart patterns on five-minute EUR/USD midquotes from
May to November 2001. Detecting turning points with highs and lows gave
different risk and profit results from using closes. Several patterns
showed predictive ability. The two with statistically significant
profits still fell short of covering costs. Those patterns and that
sample differ from C. Their comparison shows why switching between a
wick and a close after inspecting outcomes would be consequential.

### A sweep with no movement in the midpoint

[MetaTrader’s description of OTC price data](https://www.metatrader5.com/en/terminal/help/trading_advanced/price_data)
explains its bid-based chart convention. [Its order documentation](https://www.metatrader5.com/en/terminal/help/trading/general_concept)
explains how bid and ask apply to each side. Consider this invented
illustration with a previously marked bid low of 1.10000. Assume the
other prerequisites are satisfied. The times denote successive quotes.

| Quote | Bid | Ask | Midpoint | What happened |
| --- | ---: | ---: | ---: | --- |
| 1 | 1.10004 | 1.10016 | 1.10010 | Bid above the low |
| 2 | 1.09998 | 1.10022 | 1.10010 | Bid crosses below the low |
| 3 | 1.09999 | 1.10021 | 1.10010 | Illustrative next available ask for a purchase |
| 4 | 1.10004 | 1.10016 | 1.10010 | Bid recovers |

Buying at quote 3 and selling at quote 4 would lose 0.00017, or **1.7
pips**, before commissions or additional slippage. The bid chart shows
a successful recovery. Only the spread changed in this illustration.
The spread at quote 3 is 2.2 pips. If this were the decision quote,
the [proposed 1.5-pip cap](EXECUTION.md) would reject the purchase.
The 1.7 pips illustrate the cost before applying that filter.
For a short, the ask can rise through the protective stop while the bid
chart stays below it.

A useful audit would separate crossings visible only on one side from
those accompanied by midpoint movement. Keep the original trigger and
charge the executable spread once. A midpoint is a diagnostic reference.
No calculation here presumes that a trade at the midpoint was available.

### Where a better chart entry can disappear

- A deeper return can miss an immediate winner and select moves that
  continue through the block. Record intended level, first eligible
  trigger, first actionable quote, assumed fill, size and slippage. Show
  the difference between the intended and realised distances to the
  protective stop and target.
- The [Global Foreign Exchange Committee report on last look](https://www.globalfxc.org/uploads/gfxc_report_last_look-1.pdf#page=2)
  describes venues where a quoted trade request can still be rejected.
  This wholesale practice cannot be assigned to a particular broker without
  evidence. Label execution assumptions and preserve the possibility of
  a skipped entry or a worse exit.
- At equal planned cash risk, halving the stop distance roughly doubles
  the uncapped quantity and proportional commission. Show any size caps,
  margin constraints, rounding and missed trades. Include financing if
  held over rollover. A jump past protection can exceed planned loss.
- If one candle spans trigger, stop and target, its four prices cannot
  establish event order. A block confirmed only at the close cannot
  claim an earlier intrabar entry. Reliable paired quotes, availability
  times and gap evidence matter most on the narrowest examples.

## What a defensible result would report

[Hsu, Taylor and Wang](https://hub.hku.hk/handle/10722/229640) found evidence
of profitable technical rules in a broad daily study of 30 currencies
after accounting for extensive rule selection. [Neely and Weller](https://www.sciencedirect.com/science/article/abs/pii/S0261560602001018)
found no excess returns for their two intraday approaches under realistic
costs and hours. The horizons, methods and markets differ. Both results
can hold without settling the intraday Inter Equity question.

1. Preserve every eligible parent, each timed transition and why a
   candidate disappeared. Report counts through fills and exits alongside
   after-cost calendar returns, drawdown, exposure and losses beyond stops.
2. Report gains relative to staying out and to simpler controls on the same
   dates. Identify overlap among A, B and C. Multiple entries responding
   to one four-hour event share information. Preserve dependence across
   strategies and time when estimating uncertainty.
3. Record the full search, including alternatives discarded after viewing
   results. [Sullivan, Timmermann and White](https://www.fmg.ac.uk/publications/discussion-papers/data-snooping-technical-trading-rule-performance-and-bootstrap)
   illustrate why the full set of tried rules matters in a long equity
   index study. Count entry timing, candle boundaries, sweep counts and
   chart selection among those choices. Report all prespecified comparisons,
   their uncertainty and the effect of correcting for multiple tests.
4. Keep development decisions separate from a later untouched evaluation.
   A sparse sample, unresolved timing or gains confined to one news event
   can leave the question open. Even a replicable price effect would leave
   deliberate inducement and trader identity unproven.

## Review scope and exposure

This targeted public search covered the named model, its independent
evaluations, stop placement, market conduct, price barriers, order flow,
quote grids, price discovery, technical trading, execution and statistical
selection. It used regulator and central bank publications, exchange and
platform documentation, research papers, author manuscripts and publisher
abstracts. One [third-party Da Vinci interpretation](https://blog.pickmytrade.io/marco-trades-da-vinci-strategy-liquidity-setup-explained/)
explicitly leaves its historical performance untested. Private records and
unindexed work may exist.

The review encountered historical descriptions including 1999–2002 bank
orders, 2001 EUR/USD patterns, the 2011 EBS tick change and 2012 observations,
the October 2016 sterling event, 2018 EURUSD barriers and the 2025 FX survey.
These are literature exposures alongside the [teaching examples](SOURCES.md).
No underlying quote archive, validation data or trading account was opened.
The [project context](../CONTEXT.md) and [plan](../PLAN.md) govern prior
exposure, clock evidence and reserved periods. This review releases no
dates for testing and establishes no after-cost edge.
