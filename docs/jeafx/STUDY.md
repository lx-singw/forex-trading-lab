# A fair historical comparison of the four JeaFx proposals

[Research guide](README.md) · [Benchmarks](BENCHMARKS.md) · [Execution assumptions](EXECUTION.md) · [Acceptance catalogue](VERIFICATION.md)

**Proposed protocol for review.** This chapter declares questions and a preferred design. It does not admit a feed, assign dates, consume a holdout, approve an implementation or report a return. The four experiments share market observations and many ingredients. An independent account is a bookkeeping device. It does not create independent evidence.

## 1. Hypotheses and failure conditions

| ID | What would be interesting | What would weaken the explanation |
| --- | --- | --- |
| JEA-A | The first return to the base associated with a trend break has favorable net outcomes at an executable price. | Apparent bounces happen on bid-only touches while the real fills are adverse, or the advantage disappears after costs. |
| JEA-B | Waiting for an M15 turn and a new base improves the whole account despite later execution. | Losers fall among filled trades but foregone A winners more than erase the improvement. |
| JEA-C | Slow progress, consolidation, a sweep and a later break identify a continuation of the H1 direction. | The main movement is over before the entry or the result depends on very tight spreads, one trading hour or a handful of news events. |
| JEA-D | Weekly direction and a daily location justify a selective entry that can survive carrying costs and gaps. | The chosen location rarely occurs, the trade has too little reward left after confirmation, or several nominal signals are effectively one weekly bet. |

For each account ask whether net performance beats staying flat **and** the adapted C00 baseline. B minus A additionally tests the whole confirmation policy. It changes waiting time, entry price and protection. It cannot by itself identify the value of the informational signal. Preserve direction, side, timeframe and reference names on every result.

## 2. Comparison budget

Start with EURUSD in USD because the [baseline](../BASELINE.md) and [primary costs](../../config/tick-pilot-003.json) have that contract. The [benchmark inventory](BENCHMARKS.md) identifies every comparator, its original behavior and the required adaptation.

| Group | Accounts per partition and cost | Cells over two partitions and two costs |
| --- | ---: | ---: |
| JEA-A through JEA-D | 4 | 16 |
| C00 through C08 | 9 | 36 |
| UNANIMOUS and AGREE2 | 2 | 8 |
| CASH, no interest | 1 | 4 |
| **Primary** | **16** | **64** |
| Three ComLucro proposals, contingent on implementation and qualification | 3 | 12 |
| Ten daily, Elliott and Tori strategies, contingent on compatible adapters | 10 | 40 |
| **Maximum on the same declared observations if all extensions qualify** | **29** | **116** |

For each cost and partition publish 48 JeaFx versus control differences plus the six pairwise differences among the four. Compute them from the same 16 account paths. Do not rerun a strategy per comparison. A missing adapter leaves its own row unavailable. If the shared tape or boundary fails, the common comparison fails. If an extension needs a new calendar, re-evaluate its references on that calendar under a new declaration. Never compare a three-month return with a separately funded three-year equity path.

A JeaFx/ComLucro hybrid, combined account, best-of-four switch, alternative target or intraday filter is outside these budgets. The [ComLucro proposal](../comlucro/STUDY.md) already has a distinct 60-cell plan. If both use a common untouched period, declare selections and the combined family of claims before either review. If the only claim is the nine JeaFx contrasts below, extensions are descriptive. Expanding the claim after the results requires fresh evidence.

## 3. Data requirements and what is available

| Input | What it could answer | Where it fails |
| --- | --- | --- |
| H1 bid candles with per-bar spread | Some H4 and higher-chart geometry under a declared alignment | Cannot reconstruct M10 and M15, prove first executable visit, order a stop against a target, or locate exact publication |
| Complete, independently checked M5 bid candles | Potential H1, H4, M10 and M15 geometry from common children, with verified session boundaries | Cannot prove whether opposing quote conditions coexisted or map intrabar trigger order |
| Historical ordered bid/ask without receipt evidence | Separate development sensitivity under declared timing assumptions | Cannot establish actual quote availability, latency or filling |
| Qualified ordered pairs, calendar, receipt order, timing bounds and contract evidence | Candidate for a matched causal historical replay | Queue, rejection and actual brokerage performance remain uncertain |
| Invented data | Verify every decision, rejection, cash flow and restart boundary | Supplies no market profitability evidence |

The existing [247 plan](../trendline/SOURCE-247-PLAN.md) concerns an H1 bar assumption for a Tori development count. It does not supply the JeaFx comparison. [Sprint 231](../trendline/RESULTS-231.md) found smaller-bar gaps inside published hours. [Sprint 242](../trendline/RESULTS-242.md) and [Sprint 246](../trendline/RESULTS-246.md) explain exposure and clock limitations. The [MT5 tick API](https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py) specifies UTC for requests. A platform convention does not certify the actual mapping of each historical feed.

### Admission manifest required later

1. Identify the approved source and permitted research use, session and quote type, revision, exact pair and contract, timestamps, time zone and any dated changes. No credentials, personal identifiers or account numbers.
2. Bind calendar version, holiday notices, maintenance, closures, trading restrictions, shortened intervals, precision, commission, swap schedule, conversion, volume and margin. Preserve original files and declare hashes and lineage for each transformation.
3. Specify quote age and clock uncertainty, publication model, completeness signal, sequence ties, duplicate and late revision handling, scheduled silence, acceptable maximum gaps and independent quality checks. Choose limits from evidence before analyzing returns. No convenient retrospective alignment.
4. Reconcile every input seam, boundary and timeframe. Aggregate M10 and M15 independently. Verify true NY-close daily bars across both DST transitions. Compare weekly highs, lows and close with the actual scheduled children. Preserve the first failing interval. Do not patch gaps with other feeds.
5. Report compatibility by model before opening performance. A geometry-only report, fresh quote replay, assumed clock simulation and MT5 tester reproduction have different evidence standards. Keep them separate. Any eventual [tester comparison](https://www.mql5.com/en/docs/runtime/testing) would also need a real versus generated tick coverage audit and event-level reconciliation.

### Periods and exposure

- **Earlier histories** need a full exposure log. The prior October 2018 EURUSD exposure prevents treating the 2018–2019 proposal as pristine. The [primary source register](SOURCES.md#performance-claims-and-exposure-register), [casebook](CASEBOOK.md) and [literature review](EVIDENCE.md#search-boundary-and-prior-exposure) add known and approximate educational chart dates. Record previous strategy studies, unpublished trials and what reviewers have seen.
- **2020–2023** legacy inputs have unresolved admission issues. Public 2023 examples are already known. Treat these dates as potential development only, subject to qualification. **2024** includes previously studied windows and the sale that motivated C. Preserve October's existing exclusion. Never score those examples as independent discoveries.
- **2025** is a consumed holdout. **October 2026** remains quarantined. **November–December 2026** remain reserved and untouched. No incidental reading or warming through a protected period. Earlier [lab policy](../RESEARCH-091-POLICY.md) and any separate study restrictions remain in effect.
- **Other or later periods** are unassigned. Request neither archive contents nor reserved dates in this research phase. An old chart shown under a new feed or candidate name is still an exposure concern. Review false starts and correction attempts alongside successful experiments.

## 4. Chronological design and feasibility

Seek at least three full development years and two full later validation years on qualified, contiguous observations in each partition. Each needs the [common history](RULES.md) before the first funded decision. With 120 weekly bars, a continuous five-year source by itself is too short for a five-year score. Allow roughly another 2.3 years of prior history plus calendar and completeness margins. With a clean continuous history it may be possible to warm validation on trailing eligible development information. Keep validation one-way and preserve an independent, flat account start.

If there is an intervening quarantine or unqualified period, use a fully separate warm-up contiguous with the validation period. Do not bridge the gap with carried holdings, unfinished features or future prices. Label a separated historical and forward study honestly. An immediate start after December 2026 would require looking back through exclusions. No date arithmetic alone confers eligibility.

| Stage | Conditions before progressing |
| --- | --- |
| Research review | Resolve the lab choices in the four cards. Record the source, reason, date and what has been seen for every amendment. |
| Future software checks | Use invented tapes first. Require [acceptance evidence](VERIFICATION.md), an independent cash reconstruction and control parity where original rules coincide. |
| Freeze development | Pin code, input, candidate, cost and calendar versions, exact half-open boundaries, warm-up, funding, cutoff, liquidation and report methods. Declare all attempts. |
| Formation feasibility | On eligible development only, count attrition from original parents through filled orders. Review whether D's scarcity or C's nesting renders a meaningful study impractical. A tiny population is information. |
| Development analysis | Run all fixed rows on the same calendar, reporting every zero, rejection and loss. Show rolling chronological years and quarters without resetting capital at arbitrary favorable dates. No tuning on validation. |
| Lock and validate | Protect later data until rules, claim family and diagnostics are frozen. Run the complete eligible family once, with results withheld until all rows are sealed. A defect found after inspection consumes that evidence. |
| Reconcile and publish | Preserve the original failed outputs and reason. A corrected run on seen data remains a correction. New validation requires a genuinely untouched interval. |

Any change prompted by opportunity counts, such as loosening C's nesting or widening D's selection, is a new development trial. Record the predecessor and report it as written. Do not represent a redesigned rule as the original source strategy.

## 5. Measurements and denominators

**Primary measure.** Use the last executable account equity on every common scheduled UTC trading day. Include booked financing, unpaid liquidation costs for open exposure and final settlement. Start at USD 10,000. Define a day's contribution in basis points of starting capital as `10000 × (equity today − equity yesterday) / starting capital`. Here one USD equals one such basis point. Sum contributions to reconcile to the terminal simple return. Include zero trading days and assign closed-day financing to the next observable mark. Missing evidence never becomes a zero.

Compare accounts by the difference between their aligned daily contributions. Do not match only dates on which both traded. For A and B also use the **common original H4 key** and preserve both, A-only, B-only and neither outcomes. Use the [paired example and overlap definitions](BENCHMARKS.md) to distinguish signal similarity from portfolio similarity.

| Output | Required fields or calculation |
| --- | --- |
| Opportunity funnel | Parent count, unique origin, direction, reachable level, target eligibility, contact, confirmation, activation, fill and terminal reason. Show percentages relative to the immediate stage and the original count. |
| A | Original zone age, imbalance width, first visit, chart-only touch, ask/bid discrepancy, same-visit fill, immediate gap and return before activation |
| B | Same H4 key as A, k confirmation time, early and failed breaks, child overlap, missed limit, delay and change in stop distance |
| C | H1 breaks, nested bases, approach change E/F, shelf width, proximity to equal levels, excursions, reclaims, two-sided failures, qualifying body, post-confirmation movement |
| D | Weekly reviews, unique daily origins, repeated watches, H4 turn, missed first H1 retest, room at market, nights held, weekends, financing, forced exits |
| Trades | Executable side, size, gross and net USD, fees, attributable spread and slippage, initial price R, planned dollar loss, realized net R, maximum adverse/favorable excursion and time in market |
| Account | Net return, drawdown, duration underwater, time exposed, worst day, week, trade and gap, margin usage, spread rejection, capacity and pause time |
| Robustness | Per cost, year, quarter, weekday, direction, decision hour, spread and volatility groups declared before replay. Report largest winner, best day and strongest quarter as contributions, including the simple arithmetic effect of removing each. |

A win is a completed parent trade with net P&L strictly above zero. Exact zero is a scratch and stays in the denominator of the main win rate. Report an excluding-scratches percentage only alongside its counts. Net profit factor is positive net trade dollars divided by the magnitude of negative net trade dollars. With no losses report the missing denominator. Define 1R in dollars as filled units times the initial stop distance in price. Also report net divided by estimated stop loss including costs under a distinct heading. Maximum drawdown is the largest `1 − equity / highest prior or current equity` over the fill-corrected event path starting at initial funding. A net loss can still beat a worse control.

## 6. Testing the claims

Apply these nine comparisons, trade and day counts, drawdown screens and economic requirements to **validation alone**. Never resample across partitions or add development observations to reach a minimum. Development statistics are descriptive. These proposed research screens have no authority to promote a strategy or authorize execution.

1. Use adverse costs for **nine one-sided primary comparisons**. Each of four candidates versus CASH and C00 gives eight. B minus A is the ninth. A positive B–A result means the whole waiting policy did better on the funded paths. All other combinations, cost sensitivities and subgroup findings are descriptive.
2. Keep complete paired daily observations. Estimate uncertainty with a [stationary bootstrap](https://www.tandfonline.com/doi/abs/10.1080/01621459.1994.10476870) of **daily differences**, using 50,000 joint draws from a pinned PCG64 generator with seed 20261221. Start at a uniformly selected day. With probability 1/20 choose a fresh uniform day, otherwise advance to the next, wrapping at the boundary. Stop each draw at the original sample length. Reuse indices across all columns. Do not resample individual fills or feed shuffled bars into an account.
3. For a zero-mean null subtract the observed mean before resampling. Use `(1 + count of centered draw means at least as large as the observed mean) / 50001` for the one-sided tail estimate. Report marginal 95% percentile intervals using uncentered resamples. Apply [Holm adjustment](https://stat.ethz.ch/R-manual/R-devel/RHOME/library/stats/html/p.adjust.html) across the nine, sorting p values and comparing rank k with `0.05 / (10 − k)` until the first failure. Preserve unavailable comparisons in the family as p = 1 for bookkeeping only. Report degenerate or inadequate samples as untestable.
4. Before describing any candidate as promising require at least two full validation years, at least 100 completed candidate trades per profile overall with at least 20 in each full year, at least 400 common daily marks, positive net returns under both profiles and drawdown no greater than 10% under both. Require positive adverse P&L after subtracting the largest winning trade and both primary comparisons against CASH and C00 to pass adjustment. B also needs the separate ninth contrast to support a claim of superiority over A.
5. Repeat the block diagnostic with expected lengths of 5 and 60 days without selection. Quote the range and flag sign, significance and concentration changes. If scarce trades, regime shifts, serial dependence across longer spans or concentration make the result fragile, classify it inconclusive. A fixed trade count cannot guarantee power. A rare swing system may require a longer clean interval selected prospectively.

These limits are lab choices, not universal standards. The bootstrap assumes sufficient stability and cannot correct hidden tuning, missing observations, poor execution models or data reuse. Insufficient precision is a reason to withhold a claim. It is not evidence that a strategy works or that its true effect is exactly zero.

## 7. Further experiments must earn their own evidence

The first study cannot isolate every ingredient. A rigorous subsequent design would register a matched subset and outcome before observing it. Examples include direct versus later visits of equal age, the same entry location with and without a structure filter, a sweep continuation control on the identical C excursions, and weekly trend alone without D's lower-chart refinement. Include the opportunities lost by each restriction. Keep position constraints and costs fixed where feasible. See the [evidence review](EVIDENCE.md) for competing explanations.

GBPUSD, USDJPY and GBPJPY require separate symbol specifications and date audits. Convert realized and unrealized JPY amounts using contemporaneous correct-side USDJPY quotes, including margin and risk checks. No cross-pair sum of separately funded cells is a portfolio. A watchlist needs a collision policy and limits on shared currency exposure. A macro extension would need unrevised release vintages, publication times and a predeclared decision rule. The current four have none of those extensions.

Keep generated manifests, raw evidence, quote-level ledgers, daily equity, control comparisons, diagnostics and review outputs under the existing [ignore policy](../../.gitignore). A future report must show complete, no-trade, invalid and unavailable statuses separately. **All proposed market results are currently unavailable.** Neither this plan nor a favorable historical result authorizes orders.
