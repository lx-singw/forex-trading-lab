# Backtest design and interpretation

[Guide](README.md) · [Comparison inventory](BENCHMARKS.md) · [Evidence and counterarguments](EVIDENCE.md) · [Fill and cost policy](EXECUTION.md)

**Review draft, no run authorized by this document.** The research question is whether any of three fixed rules earns more after costs than both staying flat and running the lab's original SMA20/50 signal, on the same future observations. A second question is how each fares against every comparable existing strategy. A conclusion about the best *account outcome* cannot identify the effect of one chart pattern.

## 1. Study population and comparison order

| Panel | Participants | Planned reporting |
| --- | --- | --- |
| Primary EURUSD | CL-A, CL-B, CL-C, C00–C08, UNANIMOUS, AGREE2, CASH | 15 accounts × base/adverse × development/validation = **60 cells**. Compare each CL model to all 12 controls and show all three CL-to-CL differences. |
| Daily, wave and line comparisons | T12_D, MR20_D, MIX50_D, EWPB_D124, the full Elliott model and five Tori variants | Include the three CL models, cash and C00 on each compatible common history. Declare matched subsets and versions before inspection. If all ten additional rows work on the original calendar, 40 additional cells give 100 in total. Otherwise rerun the relevant references on the exact extension calendar and keep it separate. |
| Other pairs | GBPUSD, USDJPY, GBPJPY as well as the EURUSD reference | Require symbol-specific support and common observation periods. Do not pool independent USD 10,000 accounts or presume the EURUSD controls are portable. An unavailable comparison gets a reason. |
| Diagnostic follow-ups | Alternative entry, no-sweep and exit tests in the evidence review | Outside the primary budget. Register separately as exploratory development studies. |

Use a new study identity. Leave the [original baseline](../BASELINE.md), [008 candidate ledger](../../config/research-candidates-008.json), [020 runner](../WALK-FORWARD-020-RESULTS.md), [093 challenger budget](../../config/challenger-chronology-093.json) and other frozen studies intact. A/B share context but are independent accounts. C is a separate experiment. Do not retrospectively combine the three equity curves, route to the winner or sum their risk. A future single account choosing among them would need a priority rule, collision tests and a new trial.

**Why EURUSD first?** The implemented baseline is specific to EURUSD and USD accounting. The other pairs remain part of the research objective. An honest expansion needs live-at-the-time exchange conversion, spread, precision, pip value, size steps, fees, margin, financing and independent calendar audits. For GBPJPY a positive JPY outcome converted to USD buys USD at USDJPY ask, while covering a negative JPY balance sells USD at bid. Bind the conversion quote at each event, including risk sizing and open marks. No hindsight end-of-period conversion. A simultaneous portfolio needs correlated USD and JPY exposure limits and a common risk pool.

## 2. What data would support which statement?

| Evidence available | Defensible use | Unresolved |
| --- | --- | --- |
| Invented bars or quotes | Test geometry, path order and accounting exactly | Every empirical return claim |
| Broker H1 OHLC with a spread field | H1 geometry and some H4 reconstruction under a documented clock | No M15/M5 reconstruction, entry side, instantaneous spread or intrabar sequence |
| Complete lower bars with documented sessions | Provisional formation counts if the exercise is separately defined and labelled | Stop and limit sequence, confirmation latency, initial quote and simultaneous sides |
| Ordered historical pairs with source labels but assumed availability | A separately declared development sensitivity under explicit receipt assumptions | Actual availability and execution quality. It cannot establish prospective validation under this design. |
| Qualified quote history with receipt order, contract and timing evidence | Matched after-cost simulation to the precision supported by that evidence | Queue position, actual fills, real operational performance and future profitability |

[Sprint 247's source plan](../trendline/SOURCE-247-PLAN.md) allows a specific bar-opening assumption for a Tori development count. It supplies no blanket clearance for a ComLucro market return. The preceding [source evidence review](../trendline/RESULTS-242.md) and [clock review](../trendline/RESULTS-246.md) explain the distinction. The [MT5 Python documentation](https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py) describes UTC handling. Check historical mapping and dated exceptions on the actual feed. Do not transfer a time offset from a different symbol, terminal or year.

**Admission file for a future study.** Before performance, identify permitted use and retention, exact feed and instrument, source revision, immutable input hashes, schema, timezone mapping by date, DST history, full open/close calendar, holidays, truncations and maintenance. Record quote type, clock error bounds, maximum acceptable receipt age and interquote gaps by session, publication finality, latency, duplicate policy, correction log and coverage at each timeframe. Justify these limits from provider evidence before looking at results. If unknown, mark the claim unavailable. Bind instrument economics, cost schedule and conversion sources. Validate every interval and seam independently. Require same-feed parent aggregation and account arithmetic cross-checks. Do not fill outages, interpolate spreads, blend sources or move a failing window to recover performance.

**Real-tick check.** An eventual [MetaTrader tester](https://www.mql5.com/en/docs/runtime/testing) comparison would require an independently reviewed implementation, recorded tester settings, real-versus-generated coverage and reconciliation to the ordered replay. The label alone cannot rule out minute-level substitutions. No tester or terminal interaction forms part of this research.

## 3. Chronology before outcomes

The earlier five-to-ten-year suggestion is a **coverage target**. The available evidence does not establish that duration on any pair. The proposed primary design seeks at least three full contiguous development years followed by at least two untouched validation years, with neutral warm-up and full trading calendar coverage. Longer history is useful if predeclared. These are lab design choices. Duration alone cannot guarantee statistical precision.

| Dates or records | Treatment for this proposal |
| --- | --- |
| Historical public examples and studies through 2026 | Log instruments, dates and what was seen. See [research exposure](EVIDENCE.md#search-scope-and-evidence-limitations). An unknown or exposed interval cannot simply be called untouched. |
| 2018–2019 proposal | Already fails the lab's prior exposure review. |
| 2020–2023 | Existing archives have unresolved source issues. A candidate for development only if separately qualified. |
| 2024 | Previously viewed examples and experiments are development only. Keep the old October quarantine. |
| 2025 | Consumed holdout. Exclude from tuning and new validation. |
| October 2026, November–December 2026 | Keep the first quarantined and the latter reserved, including warm-up and incidental inspection. |
| Later or other dates | Unassigned. Audit all prior work, exposure, coverage and rights before claiming freshness. Neither waiting until a calendar date nor changing feed resets exposure. |

Do not infer that a matching five-year continuous study is available now. A prospective design could begin warm-up on a clean future interval, fund development at the next declared boundary after sufficient history, and reserve the subsequent years before analysis. If development and validation are separated by unavailable years, identify a **separate** forward study with fresh warm-up and a recorded gap. It cannot be marketed as a continuous historical run.

### Freeze and release sequence

1. **Review the documents.** Decide which interpretations survive. Record every version, including any abandoned version and why. Resolve material data and execution choices in a future signed-off specification before market evaluation.
2. **Software first.** Use invented cases, independent calculations and existing control parity. Require [acceptance evidence](VERIFICATION.md). Pin versions, environment, source code, rules, seeds, quote policy, aggregation, risk, reporting and trial count before opening development observations.
3. **Preflight.** Declare exact half-open UTC bounds for warm-up, funding, no-new-entry cutoff, in-window liquidation and end. Warm-up may use earlier eligible history only. No scored signal precedes the common warm-up. Funding, pending limits, open positions, loss state and keys start afresh in each partition. Carry no positions across a boundary. Reserve validation separately, with no reads of its prices, thresholds, feature distributions or outcomes during research.
4. **Development.** Run every declared cell on the same eligible tape. Break down by chronological year and quarter without refunding annually. Reconcile every missed trade and inspect failure modes. A failed method stays in the ledger. Do not search cutoffs or select a preferred session. Any redesign creates a different family. Compare it only with a declared new budget and protected future data.
5. **Validation.** After all decisions are fixed, run all three unchanged and all feasible controls once on the sealed later interval. Prevent outcome inspection while any cell can still be changed. A fault after inspection consumes the affected evidence. Keep it and label reruns as corrections on seen data. Independent validation then needs a new interval.
6. **Report.** Publish rows, uncertainties, exclusions, exposure and failures together. Conclusions about the trades and the software are separate. An inconclusive result is a valid outcome. This protocol never enables deployment.

## 4. What to measure

Use paired calendar observations because different strategies take different trades. Let `E(d)` be net executable USD equity at the last eligible mark of each scheduled trading day after fees and booked financing. Use the same UTC day index for all accounts. The first reference is funded equity. Fold closed-day financing and gaps into the next observable day. Retain valid zero-trade days. Missing required marks are an integrity failure, not zeros.

**Primary outcome.** Per-day change in equity divided by the same opening capital of $10,000, expressed in basis points by multiplying by 10,000. Equivalently a $1 net change equals one basis point of initial capital in this experiment. Differences sum to the difference in terminal simple returns on identically funded paths. This avoids comparing incompatible trade counts or averaging percentage returns on different changing denominators. Account sizing still evolves with equity. Also publish ordinary daily returns on prior equity, terminal USD and percentage net return.

| Level | Mandatory report |
| --- | --- |
| Inputs | Calendar, start/end, warm-up, expected and observed intervals, quote ages, coverage and unresolved faults |
| Signal funnel | Parent confirmations, eligible trends, zones, first contacts, J excursions and reclaims, timely CHoCH, gap present/absent, stale gaps, valid blocks, activation and rejection reasons |
| Execution | Intents, capacity blocks, activated limits, exact touches, through fills, missed fills, expiry and cancellation, time waiting, spread and slippage at events, partials, unresolved liabilities |
| Trade | One row per filled parent trade including all legs and fees, gross and net USD, planned loss, realized net R, holding time, maximum adverse and favorable executable movement before exit, overshoot and reason |
| Account | Net return, peak-to-trough drawdown and duration, time under water, exposure by elapsed open-market time, turnover, margin, daily pauses, worst trade/day/week, net profit factor and cost breakdown |
| Robustness | Year, quarter, side, weekday, time of day, spread bucket and profile. Disclose share from best trade, best day and largest quarter, and the simple removal of each contribution without recomputing sizing. |

Compute peak drawdown over the full fill-corrected event sequence as the maximum of `1 − equity / greatest equity so far`, including initial funding. Profit factor divides summed positive net trade P&L by absolute summed negative net P&L. Report denominator-zero cases explicitly. Win rate is the proportion of completed trades with positive **net** P&L, with break-even trades counted separately. Trade-level net R uses filled quantity times gross stop distance times contract size as denominator. Also report net divided by estimated dollar loss including costs. Never describe those two units as interchangeable.

Report net per confirmed parent impulse including blocked and nonfilled setups as zero contributions when the outcomes are known. Count each key once. Also show net per eligible entry and per filled trade, the fill fraction and time in market. A common H4 opportunity ledger must classify A, B or neither before account constraints. Compare on that denominator as well. A/C and B/C have different parents, so compare their accounts by calendar. Cash has zero return and drawdown and undefined trade statistics. Keep unavailable, unfilled, no-trade and losing results distinct.

## 5. Uncertainty and claims

A proposed conservative validation rule follows. Its thresholds are research choices for review. No historical result selected them.

- The primary family contains **six one-sided comparisons under adverse costs**. For each CL model ask whether its mean daily net contribution exceeds zero and exceeds adapted C00. The other hourly opponents, CL pairs and extensions are descriptive. Retain all six slots including unavailable comparisons. The base-cost result is a consistency check. Report a strategy that beats a losing baseline yet loses to cash as a loss.
- Estimate uncertainty on aligned daily differences with a [stationary bootstrap](https://www.tandfonline.com/doi/abs/10.1080/01621459.1994.10476870). In the future analysis use 50,000 joint draws, seed 20261221, a pinned PCG64 generator and shared indices across the family. Start at a uniformly chosen day. At each following index restart uniformly with probability 1/20, otherwise take the next original day with circular wrap, until the original length is reached. Never mix partitions. Resample the **recorded daily contributions**, never fabricate candle sequences or recompute signal history on shuffled data.
- For each comparison center the daily differences by their observed mean. Use `(1 + count of resampled centered means ≥ observed mean) / 50001` as the one-sided null tail estimate. Report ordinary paired 95% percentile intervals from uncentered draws and explicitly label them marginal. Apply [Holm's procedure](https://support.sas.com/documentation/cdl/en/statug/63033/HTML/default/statug_multtest_sect014.htm) across six at 5%. Sort ascending, compare rank k to `0.05 / (7 − k)` and stop at the first failure. Treat untestable comparisons as p = 1 for multiplicity bookkeeping and show them as unavailable. A zero-variance, too-short or corrupt series supplies no evidence.
- Require two full validation years, at least 100 completed candidate trades in each cost profile across those years and at least 20 in each full year, at least 20 expected 20-day blocks, and positive net results in both profiles before describing a result as promising. Also require positive adverse differences against both primary references that survive Holm, a positive adverse total after removing the largest single winner, and maximum drawdown no greater than 10% in both profiles. Publish every failed condition. These screens do not prove sufficient power or safe risk.
- Show block-length sensitivities at 5 and 60 days for all comparisons, with no selection among lengths. Report differences in sign or whether the conclusion depends on block length. Strong nonstationarity, concentration, dependent trades, few blocks or a large regime change can invalidate the bootstrap approximation. A result fragile to these checks remains inconclusive. No corrections here compensate for hidden prior experiments, missing feeds or external strategy selection.

The 60 cells are related paths, not a sample size. Run history must record every variation actually examined. If the intended claim changes to “best of all strategies” or includes multiple pairs, define a broader family and a fresh confirmation plan **before** observing those comparisons. This design grants no win-rate, income or live-readiness claim.

## 6. Reporting package for a future run

Keep generated reports outside tracked research according to the [ignore rules](../../.gitignore). Preserve a dated manifest, immutable input and rule references, the status of each planned cell, machine-readable event and trade ledgers, rejection counters, paired daily equity, cost reconciliation, statistical draws or reproducible indices, independent review and all limitations. Use an anonymous study ID without account or terminal identifiers.

| Example status | Interpretation |
| --- | --- |
| Unavailable | A required input, calendar, authority, adapter or price sequence is missing |
| Invalid | A check failed, with the original failure and affected scope retained |
| Complete, no trades | Full valid path with no fills. Zero trading P&L, undefined trade averages |
| Complete, inconclusive | Returns exist but the evidence or robustness conditions are inadequate |
| Complete, negative | The trading result or paired difference is adverse. State which one |
| Promising under assumptions | All declared screens passed for this sample and claim. Requires independent scrutiny |

**Current status for every proposed ComLucro performance cell is unavailable.** No ComLucro strategy has been implemented, no comparison input admitted and no return estimated in this research step.
