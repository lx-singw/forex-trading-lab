# JeaFx · Four strategies for research

**21 December 2026 · Review before implementation**

[Forex Demo Lab](../../README.md) · [Original sources](SOURCES.md) · [Published case audit](CASEBOOK.md) · [Independent evidence](EVIDENCE.md) · [Comparison design](STUDY.md)

**The most informative question is what waiting for confirmation costs.** Suppose EURUSD rallies out of a narrow range, breaks an earlier high and then returns. One trader already has a buy limit there. Another waits for the smaller decline to turn and for a second buying opportunity. The first can buy into a collapse. The second can watch a winner leave without ever entering. Comparing only winning percentages among filled trades misses both effects.

JeaFx is the education brand of the trader who publicly uses [James Edward](https://jeafx.com/7-steps-confirmation/) and runs [@JeaFxForexTrading](https://www.youtube.com/channel/UC1Jp-8YnEz3pjPkhCC555gA). His [technical framework](https://jeafx.com/lesson/good-trades-phase-1/) combines structure, supply and demand, liquidity, price imbalances and momentum. He also teaches planning, risk and psychology. We found several methods and illustrations with overlapping ingredients. **JEA-A through D are the lab's four proposed interpretations.** James does not present these four exact algorithms as an independently validated package.

## Read the four proposals

Each chapter identifies the supporting lessons, separates the lab's choices, walks through an invented purchase and sale, explains when to abstain, and states what would count against the idea. H4 means four-hour candles, M10 ten-minute candles, D1 daily sessions and W1 completed weeks.

| Proposal | What to wait for | Entry and destination | Main uncertainty |
| --- | --- | --- | --- |
| [A · Direct zone entry](strategies/A.md) | A four-hour trend break from a fresh supply or demand area | Rest a limit before the first visit. Target opposing daily supply or demand. | A visible first touch may never fill. A through-move may fill and stop the trade immediately. |
| [B · Confirmation entry](strategies/B.md) | The same first visit, then a fifteen-minute break out of the correction | Rest a limit at the new smaller base, keeping A's daily objective. | A better filled-trade result can hide missed winners. |
| [C · Momentum exhaustion and sweep](strategies/C.md) | A slowing approach to an hourly area, ten-minute consolidation, failed excursion at a refined zone and a later reversal | Market entry on the first eligible quote after the turn. Target the opposing four-hour zone. | One reported short motivates the setup. Its quantitative speed test and mirrored purchase are lab choices. |
| [D · Weekly swing plan](strategies/D.md) | Weekly trend, daily location, four-hour turn and a later hourly retest | Market entry after the hourly hold, with at least three times the initial stop distance available. | The guide permits more flexibility. The fixed sequence can produce very few trades and expose them to financing and gaps. |

## Three findings that changed the design

1. **Freshness is part of the strategy.** The [supply and demand sheet](https://jeafx.com/wp-content/uploads/2024/03/Supply-Demand-Cheat-Sheet.pdf) treats the first revisit as decisive for both entries and targets. A and B therefore share one original opportunity record. B cannot revive an H4 zone by waiting. It needs a new M15 area.
2. **The headline percentage depends on the denominator.** The [EURUSD replay](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=15) displays 79% over 14 individual entries. The author's grouped calculation reports five wins, three losses and two break-evens. Excluding the latter gives 62.5%. Including all ten gives five labelled wins in ten. [The casebook](CASEBOOK.md) traces all 13 numbered examples, including three marked misses, and explains why the summary's five misses and the balance figures cannot be fully reconciled. These are teaching results, not estimates for A–D.
3. **The closest ComLucro overlap is B, with important differences.** Both B and [ComLucro A](../comlucro/strategies/A.md) wait for a smaller structural turn. Here the new zone is a two-bar base. ComLucro A uses an opposite candle associated with a gap. [ComLucro B](../comlucro/strategies/B.md) measures a no-gap Fibonacci retracement. JeaFx B has no such fallback. Both C proposals examine a failed break, but [ComLucro C](../comlucro/strategies/C.md) waits for a five-minute gap limit. JeaFx C measures a ten-minute stall and takes a later market quote. Similar words can yield different trades.

## Research map

| What to review | Where to find it |
| --- | --- |
| Which claims come directly from James? | [Source audit](SOURCES.md) with 19 numbered primary references, page locators, public channel chapters, qualifications and exposure register |
| What did he actually report trading? | [Casebook](CASEBOOK.md) with every numbered example from the reviewed higher-timeframe replay, the February short, the separate Asia exercise and the swing illustration |
| What do other researchers find? | [Evidence review](EVIDENCE.md) on repeated levels, execution bias, continuation after sweeps, momentum horizons, confounding events and alternative explanations |
| How are zones, swings, publication and freshness determined? | [Common chart rules](RULES.md) with a decision diagram and definitions for each event |
| What does a missed fill, widening spread or weekend gap do? | [Simulation and risk](EXECUTION.md) with order precedence, size calculations for all four models, two cost profiles and restart policy |
| Which existing strategies belong in the comparison? | [Benchmark inventory](BENCHMARKS.md) with native rules, proposed adjustments, shared-opportunity accounting and overlap analysis |
| What would make a result convincing? | [Study protocol](STUDY.md) with source requirements, dates, metrics, nine primary comparisons and statistical safeguards |
| What could break the experiment? | [60 acceptance cases](VERIFICATION.md) with specific expected results for a future implementation |

## Decisions to review before building

- The lab proposes a two-candle base followed by a departure and a separation candle. A close through a known level is stricter than a wick. The drawings do not uniquely determine this formula.
- A and B require room for at least 2R, as does C. D requires 3R. R measures the gross price distance from the proposed fill to the initial stop. All four hold for the chosen opposing zone or the stop, with a final study liquidation rule. No added positions, partial exits, trailing, deliberate news trades or discretionary overrides in this first comparison.
- The initial account is simulated EURUSD in USD. Allow at most 0.25% planned stop risk, one commitment and a 1% daily entry pause. Costs, gaps and financing can push losses beyond an estimate. These are provisional research controls, not broker facts.
- Four candidates and twelve controls under two costs and two chronological partitions yield **64 primary cells**. The three ComLucro and ten longer-horizon comparisons are contingent extensions. Current charts alone cannot establish their joint performance. The 120-week history requirement for D materially lengthens the coverage needed before the first scored trade.

## Status and limits

This package contains public-source research, proposed rules, invented examples and future acceptance criteria. No strategy implementation, trading connection, price-file inspection or lab backtest was performed. Public text and indexed descriptions leave some chart choices unresolved. The review does not cover private coaching or verify a complete broker history. **No after-cost edge for any of the four has been established.**

The next stage after review would begin with synthetic cases, source qualification and parity checks before any eligible historical comparison. Existing [project instructions](../../AGENTS.md), [context](../CONTEXT.md), [plan](../PLAN.md), prior trial budgets, date exclusions and account protections stay in force.
