# Proposed historical study of Inter Equity decisions

[Guide](README.md) · [Evidence limits](EVIDENCE.md) · [Comparators](BENCHMARKS.md) · [Verification catalogue](VERIFICATION.md)

**Status on 21 December 2026.** This is a design for review. No strategy, feed, date range, funding, trading permission, performance calculation or reserved validation sample has been activated. All choices here are proposals. Earlier studies keep their own contracts. The first question for implementation would be whether the decisions can be reproduced, even with prices invented specifically to expose mistakes.

## 1. Decide what could be learned

| Question | Primary comparison | Why a good-looking chart might fail |
| --- | --- | --- |
| Does the proposed Da Vinci sequence contribute beyond a sweep? | [A](strategies/A.md) minus S | The break through K could be irrelevant, or could delay the signal until little room remains |
| Does the extra visible defense help? | [B](strategies/B.md) minus A | A stronger defense might forecast a real breakout or exclude rare large winners |
| Is refinement worth waiting for? | [C](strategies/C.md) minus A | Many highs or lows never return. The tighter risk distance can amplify gap exposure |
| Is any policy economically interesting at all? | Each of A, B and C versus CASH and versus adapted C00 | A filtered strategy might beat a losing comparator by spending more time flat while still losing money |

These are comparisons of policies with account limits. They are not experiments on whether institutions deliberately attracted traders. S and A share the same H4 assumptions. C changes block eligibility and trigger timing together. The [parent-by-parent accounting](BENCHMARKS.md) explains which narrower questions remain open.

## 2. Allocation of research effort

EURUSD with simulated USD funding is the first proposed instrument. It permits a direct comparison with [the original EURUSD baseline](../BASELINE.md) and does not require a second FX series for currency conversion. It still requires executable evidence.

| Group | Accounts per cost and period | Two costs × two periods |
| --- | ---: | ---: |
| A, B, C | 3 | 12 |
| S, sweep without a K break requirement | 1 | 4 |
| C00–C08 | 9 | 36 |
| UNANIMOUS, AGREE2 | 2 | 8 |
| CASH | 1 | 4 |
| **Total** | **16** | **64** |

A cell is one independently funded account definition under one profile in one partition. These 64 cells reuse market observations. They are neither 64 independent samples nor 64 optimization attempts. Cash is repeated for alignment. Cost scenarios compare assumed frictions on the same sequence. Every revision, threshold search, data-dependent choice and abandoned variant still belongs in the research history.

If all four JeaFx and three ComLucro proposals become compatible, seven rows add 28 cells, making **92**. The ten daily, Elliott and trendline accounts could add 40 more, making **132**. These totals assume one identical calendar, cost policy and partition structure. If joint coverage is shorter or history requirements differ, reopen the design before any prices, re-budget the comparisons and include fresh reference rows on each common calendar. A shortened period cannot replace the primary validation. These extensions remain descriptive and unimplemented here.

## 3. Evidence before a single historical calculation

### What different records could answer

| Evidence | Maximum defensible use for this proposal |
| --- | --- |
| Screenshots, public lessons or transcripts | Explain references and contradictions. No executable price or frequency inference |
| OHLC bid bars with a single spread field | Screen some formations in authorized development work. U and W arrival order, reclaims, exact fills and cost timing generally remain unresolved |
| Ordered historical bid/ask with source timestamps only | Explore an explicitly assumed-delay scenario on eligible development data. Do not call a source label the user's receipt time |
| Permitted, complete, ordered two-sided history with supported availability, clock errors, sessions and contract evidence | Potential input to a matched historical comparison after independent qualification. Actual depth, rejection and future fills still uncertain |
| Synthetic quotes | Confirm logical decisions, settlement and recovery. No market claims |

Before future admission save a nonpersonal manifest covering the vendor and permissible uses, pair and quote conventions, contract revisions, archive fingerprints, clock origin, UTC conversion, timing uncertainty, sequence rules and completeness. Declare maximum supported quote age, calendar gaps and publication tolerances from feed documentation before examining outcomes. Resolve daylight changes, holiday schedules, duplicate messages, revisions, halts, partial days and minimum distances. Include selection history and reasons for rejecting other feeds. Never combine bid and ask from different sources.

Build M15, H1 and H4 from common observations and independently reconcile boundaries, highs, lows and closes. Confirm source time and availability around each boundary. A quote entering a new bucket cannot finalize an old trigger retroactively. Spot-check seams and both sides against permitted same-feed evidence. Verify unit conventions, margin, costs and stop-out treatment. A missing material interval or unsupported clock prevents a qualified result. Do not silently drop difficult days, news or closures.

The [source timing review](../trendline/RESULTS-231.md), [date and access review](../trendline/RESULTS-242.md) and [clock discontinuities](../trendline/RESULTS-246.md) document issues in earlier work. An H1 opening allowance for the [separate development count](../trendline/SOURCE-247-PLAN.md) cannot establish two-second execution here. The [MT5 tester](https://www.mql5.com/en/docs/runtime/testing) is useful for later parity checks only with a record of real versus generated ticks, spreads, timestamps and event differences.

### Preserve unseen evidence

- Read [project context](../CONTEXT.md), [milestones](../PLAN.md) and [the existing exposure audit](../RESEARCH-091-POLICY.md) before proposing dates. Keep every previous failed admission, consumed holdout and study restriction, including the blocked legacy 2020–2023 reviews and reused 2024 development. The previously seen October 2018 display prevents calling the 2018–2019 proposal pristine. Preserve the October 2024 exclusion.
- The 2025 holdout is consumed. October 2026 stays quarantined. November and December 2026 remain reserved. Do not access those protected periods, including incidental history for indicator warmup. Later or unmentioned dates are unassigned.
- Combine [the Inter Equity register](SOURCES.md#prior-exposure-register), [casebook](CASEBOOK.md), [literature exposure](EVIDENCE.md#review-scope-and-exposure), [JeaFx sources](../jeafx/SOURCES.md) and [ComLucro sources](../comlucro/SOURCES.md) with project-wide exposure. Flag Euro in early 2025, the public EURUSD breakdown, the September 2026 EURUSD post and examples without secure dates. A video posting date cannot clear the bars. Overlapping examples across feeds remain previously seen.
- No current date proposal is certified. If the reviewed public material leaves overlap unresolved, select demonstrably separate evidence or leave the claim unevaluated. Switching broker, terminal or strategy name does not make a studied event new.

## 4. Chronology and stopping rules

1. **Review.** Resolve the [interpretation choices](REVIEW.md) and freeze hypotheses, priorities, costs, instrument and eligible source policy. Record all researcher access and every interpretation considered. Separate direct instruction from working assumptions.
2. **Synthetic verification.** Satisfy [the proposed catalogue](VERIFICATION.md), independent accounting and native-control parity. Reconcile all intentional differences. This precedes historical results.
3. **Development.** Seek at least three full chronological development years of qualified prices plus warmup. Count the drop from H4 parents through K, L, I, F, U, W and actual decision eligibility. Publish zero and scarce stages with their reasons. Do not tune thresholds to make the population look convincing. Treat any revision as another trial under a new specification.
4. **Freeze before validation.** Require at least two full later validation years on untouched qualified evidence, with start, end, entry cutoff and final settlement window declared in advance. Set the sample length before returns are opened. A longer horizon for rare decisions must be chosen prospectively. No repeated looks for a favorable stopping point.
5. **Partition boundaries.** Use contiguous eligible intervals within each partition. Allow trailing clean development bars to warm validation only in chronological order, without transferring funds, open positions, tracked parents or pending decisions. If a forbidden or unqualified interval intervenes, require a new clean warmup on the far side. Apply the longest common history to all funded rows. The primary minimum is 120 full H4 and 201 H1 bars plus their M15 and quote evidence. [JeaFx D](../jeafx/strategies/D.md) would extend this to 120 completed weeks.
6. **Evaluation.** One frozen run across eligible rows. Do not release individual results until all rows, failures and exclusions have been recorded. No use of later prices for an earlier exit. A defect revealed by opening the results consumes that evidence. Retain corrections as corrections. Use genuinely new evidence for any revised claim.

The above horizons are design choices, not promises of adequate power. In particular the combination of a first-pair rule, defense bar, short clock and deeper block can leave very little information. An impractical sample is a legitimate finding. Never collapse the partitions, carry fictitious balances across them or relax one model's requirements because a comparison is inconvenient.

## 5. What to report

Start every independent account at USD 10,000. Use the final contemporaneously available executable equity on each common scheduled UTC trading day. Include daily changes in open liquidation value, fees and due financing. A planned closure contributes its charges at the next available mark. Record true no-trade days as zeros when flat. A missing required observation remains missing.

Primary daily contribution in basis points of initial funding is `10000 × (today's equity − previous equity) / starting equity`. Funding supplies the first previous value. For this account one USD of change equals one such basis point. These additive contributions reconcile to the final simple return after all exits. Pair by date, including days with one side or both flat.

| Layer | Report in full |
| --- | --- |
| Origins | All inspected intervals, eligible and rejected, first failed condition, direction, ages of E and T, distance to T, child timing, number of parents live |
| Signal | K/L availability, early breaches, wick versus close, F depth, block width, intervening contacts, U and W timings, distance to Y and timing ambiguity |
| Execution | Trigger and decision spread, processing misses, grid and margin rejects, busy time, pauses, market prices, signed slippage, volume, adjusted stop and objective, stop gaps |
| Parent outcome | Closed gross and net cash, fees and carry, net divided by initial gross price risk in dollars, net divided by estimated loss including costs, adverse and favorable excursion from fill on executable sides |
| Account | Total net return, worst day and week, peak-to-trough drawdown and duration, exposure, turnover, margin utilization, weekend risk, count and duration of pauses, final liability |
| Concentration | Largest trade, day, quarter and shared parent clusters. Show arithmetic removal contributions with no fictional reinvestment. Split by direction, calendar year, quarter and trigger hour. Report base/adverse differences and their first causes |

A win requires a strictly positive net settled parent. Report losses and exact scratches separately. Include scratches in the main settled-trade denominator, with no-trade rates and net per original parent alongside it. Profit factor divides positive net dollars by absolute negative net dollars. With no losses report it undefined. Drawdown is the maximum of one minus current executable equity divided by the running peak, starting at funding and respecting [settlement ordering](EXECUTION.md). Do not hide a loss inside a day-end balance or count a favorable overshoot past a capped limit.

## 6. Nine proposed primary comparisons

Apply the following only to the untouched validation partition. The [stationary bootstrap](https://users.ssc.wisc.edu/~bhansen/718/Politis%20Romano.pdf#page=1) and [Holm adjustment](https://stat.ethz.ch/R-manual/R-devel/RHOME/library/stats/html/p.adjust.html) provide methods. The settings and thresholds below are lab choices, aligned with the [JeaFx study](../jeafx/STUDY.md).

1. Use **adverse costs** for A, B and C each minus CASH and C00, plus A minus S, B minus A and C minus A. That makes nine one-sided tests of positive mean paired daily contribution. All other rows, base cases and conditional summaries are descriptive. If a future combined search selects winners across educator families, freeze a wider multiplicity policy or reserve fresh validation. Separate within-family adjustments do not protect a search across families.
2. Keep each daily difference vector intact. Use the same resampled day indices for all columns. For 50,000 draws with version-pinned PCG64 seed 20261221, start at a uniform date, then restart at a new uniform date with probability 1/20 or move to the next date wrapping at the end. Stop at the observed sample length. No shuffling fills or rerunning account decisions on scrambled bars.
3. Subtract each observed mean for its zero-null distribution. The upper-tail estimate is one plus the number of resampled centered means at least as high as the original mean, divided by 50,001. Report individual 95% percentile intervals from uncentered draws, clearly labelled marginal. Compare ordered p values at rank k with 0.05 / (10 − k) and stop at the first failure. Keep absent or degenerate comparisons in the family as 1 for bookkeeping and explicitly untestable. Repeat the dependence diagnostic at mean block lengths 5 and 60 days without selecting a preferred outcome.
4. A positive research finding would require at least 400 shared daily marks, two full validation years and at least 100 completed candidate trades per cost profile with at least 20 in each full year. Require positive net return and maximum drawdown at most 10% in both scenarios, positive adverse net after removing the largest winner, and adjusted evidence versus CASH and C00. A claim of added value from a particular ingredient additionally needs its stated incremental comparison. Require adequate trade counts for the active comparator in any ingredient claim.
5. Report insufficient precision, unstable dependence, missing evidence, concentrated gains and failure of any screen explicitly. A calendar bootstrap assumes adequate stability. It cannot fix an invalid feed, unobserved trades, hidden model selection or a regime break. A favorable outcome supplies no permission to trade.

## 7. Outside the first comparison

A closer stop, an earlier pending limit, a rejection close, a repeated sweep of the identical level, a distinct exit at nearby liquidity, an event-news wait or a later weekly objective would each change the policy. USDJPY would need currency conversion on the appropriate side. Gold, index contracts and NQ/YM futures would need contract units, roll handling, expiry, fees, sessions and exchange execution evidence. Use separate studies. No summation of independently funded accounts into a claimed portfolio.

Keep future generated artifacts under the existing [ignore rules](../../.gitignore). A report must distinguish complete, incomplete, no-trade, blocked and never-run cells. **Every market result described by this plan is currently unmeasured.**
