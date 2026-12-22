# Existing strategies and matched controls

[Program index](README.md) · [Evaluation and evidence](EVALUATION.md) · [23-strategy comparison](../STRATEGY-COMPARISON-23.md)

**All previous projects are parked, including Tori.** This is a read-only inventory of the committed lab at `343f1a0ba`. Leave the unfinished [Sprint 247 work](PARKED.md) untouched in place. The proposed program can compare a fixed rule through a new, isolated adapter when its inputs, timing and economics can be verified. Do not run an older study, amend its budget, unlock a fixture-only runner, complete its backlog or wait for it to progress. If a comparison would require that work, show it as unavailable and explain why.

**21 December 2026 · [S10 verified CASH and frozen C00 on invented inputs](s10/README.md).** See the [native and adapted traces](s10/RECONCILIATION.md), including the three archived floating-point exceptions. [S11](s11/CONTRACT.md#c00-bridge-to-the-frozen-reference) reconciled both controls alongside JEA-A. [S12](s12/CONTRACT.md) verified the independently timed ICT-C+1h control against ICT-C. [S13](s13/CONTRACT.md) paired JEA-B with JEA-A on common H4 origins under both costs. [S14](s14/CONTRACT.md#three-keys-on-one-tape) verified that CL-A and CL-B classify each shared H4 key before admission. [S15](s15/CONTRACT.md#four-independent-fill-outcomes) verified B50-ICT against ICT-B on identical morning keys with independent price, risk and capacity. [S16](s16/CONTRACT.md#first-breach-and-defense) verified IE-S without the later break and paired IE-A, IE-B and IE-C on common origins. The [capacity example](s16/CONTRACT.md#capacity-after-a-skip) separates signal inclusion from fills. [S17](s17/CONTRACT.md#contact-and-recovery) verified G-return on ICT-G's first valid gap contact, with a separate delay and size after strict recovery. [S18](s18/CONTRACT.md#independent-fills) paired TM-E with E0 on the same London date, including both one-sided fill cases and dates when both accounts stayed flat. [S19](s19/CONTRACT.md#disagreement-with-tm-e) compares ICT-D and TM-E on shared funded quotes. This diagnostic adds no policy or formal hypothesis. [S20](s20/CONTRACT.md#orders-and-funding) checks raw H ⊆ A ⊆ A0, preserves shared order terms and withholds H minus A when peer evidence is unresolved. [S21](s21/CONTRACT.md#a-shared-raid-on-6-june-2000) compares ICT-F and ICT-A on the same morning and accounts for different fill times, prices and sizes. [S22](s22/CONTRACT.md#the-depth-filter-and-later-capacity) enforces raw TM-B inclusion in Mayne B50 and reconciles different fills when the broader account remains occupied. [S23](s23/CONTRACT.md#three-uses-of-the-far-edge) compares ICT-E, ICT-D and TM-E on identical funded quotes across distinct local clocks. The diagnostic adds no account or hypothesis. [S24](s24/CONTRACT.md#direction-and-opportunity-keys) joins TM-B, TM-C and TM-D by the original H4 identity while accounting for C in the opposite direction. These comparisons are descriptive. Historical eligibility is unchanged.

**22 December 2026 · [S25 completed the ten remaining incumbents](s25/README.md).** The [hourly contract](s25/CONTRACT.md) and [paired traces](s25/RECONCILIATION.md) cover C01–C08, UNANIMOUS and AGREE2. The [five archived boundary examples](s25/RECONCILIATION.md#discrete-boundary-differences) are separate from the matched fixtures. [S26](s26/README.md) records [all ten decisions](s26/coverage.csv) and the [archive inventory](s26/ARCHIVE.md).

## What the comparison should answer

- **CASH** asks whether participation adds anything after costs. **C00** asks whether the added decisions improve on the original simple signal. A loss can beat C00 and still lose to cash.
- **C01–C08 and the two votes** show how the new rules compare with slower trend, breakout, reversion, filtering, agreement and a change in exit management. A whole-account difference includes frequency, holding period and sizing. A timing explanation needs a matched opportunity.
- **Seven matched variants** isolate specific questions raised in the educator studies. The ten conditional comparators extend coverage to daily, Elliott and trendline approaches only where the same replay is supportable.

| Membership on one common calendar | New rows | Cumulative rows | Cumulative cells |
| --- | ---: | ---: | ---: |
| Five educator collections | 23 | 23 | 92 |
| Nine C-series rules, two votes and one cash account | 12 | 35 | 140 |
| Inter Equity, Mayne and ICT matched variants | 7 | **42** | **168** |
| Three daily, two Elliott, five trendline, conditional | 10 | **52** | **208** |

Each row has two cost profiles and two chronological partitions. These are budgeted slots with **zero results in this plan**. The [ICT study](../ict/STUDY.md) included only its own four matches alongside the 23 and 12. Restoring the other three explains the increase from 39 to 42 and from 49 to 52. A repeated baseline, T12_D or cash reference within another historical package adds no row. A changed calendar, policy, cost or execution version requires its own registration and budget.

For each cost and partition, publish **253** educator pairs, **276** educator versus incumbent comparisons (23 × 12), and up to **230** educator versus conditional comparisons (23 × 10). Include missing cells with reasons. Differences use the same scored dates, including days spent flat. Separate the matched questions below. This descriptive inventory does not enlarge the 57 planned tests in the [evaluation protocol](EVALUATION.md).

## Twelve incumbent accounts

Apply the [common comparison rules](s02/DEFINITIONS.md#hourly-grid-decisions) after checking native behavior. Preserve fractional native distances. Use whole-point stop distances and corresponding targets in the adapted accounts.

| ID | Frozen decision | Example acceptance case |
| --- | --- | --- |
| CASH | Zero interest, no exposure | On a valid calendar, unchanged USD 10,000 equity and no fills or fees. Leave trade-based ratios undefined |
| C00 | H1 SMA20 versus SMA50 cross | Prior equality permits a strict new cross. Current equality abstains |
| C01 | Same rule, SMA50 versus SMA200 | Require 201 closes to compare current and previous windows |
| C02 | First close outside the prior 20 highs or lows | Test the previous close against its own prior window. Exclude the signal candle from its threshold. Equality fails |
| C03 | Twenty-close population z-score returns to or inside ±2 from strictly outside | Use each close's own window. A return exactly to −2 buys. Either zero deviation abstains |
| C04 | Absolute 20-step displacement divided by total absolute path selects C02 at ≥0.35 or C03 at ≤0.20 | Test both boundaries, the neutral interval and the zero path |
| C05 | Only C04's high-efficiency breakout branch | Must match that branch on the same bars. Suppress every reversion |
| C06 | C02 with the sign of SMA50 minus SMA200 in agreement | Both averages include the completed signal bar. A tie vetoes |
| C07 | C05 with the one-time protective stop below | Exactly the C05 raw signal stream. A later trade may use newly freed capacity |
| C08 | C06 with the same stop change | Exactly the C06 raw signal stream. No same-quote benefit from an amendment |
| UNANIMOUS | C00, C05 and C06 all vote for the same nonzero side | Two buys and one abstention fail |
| AGREE2 | At least two matching nonzero votes, no opposition | Two buys and one abstention pass. Two buys and a sale fail |

**Decision sources.** Reconcile the [baseline](../BASELINE.md), [signal implementation](../../src/forex_demo_lab/model.py), [008 declaration](../../config/research-candidates-008.json) and [C00–C04 decisions](../../src/forex_demo_lab/strategies.py). Use [028](../../src/forex_demo_lab/strategy_experiment_028.py) for C05–C06, [030](../../src/forex_demo_lab/exit_experiment_030.py) for C07–C08, and [115](../../src/forex_demo_lab/strategy_combination_115.py) for cash and the votes. [114](../../src/forex_demo_lab/strategy_adapter_114.py) covers the three members individually. A vote receives the widest supporting stop and one risk allocation. The members supply no additional capital.

**Clock and exit contract.** Build completed EURUSD H1 **bid** bars. Require 201 observed hours for every active hourly comparator even when its signal needs fewer. Use twice the simple mean of 14 true ranges including prior-close gaps, target twice the initial distance from fill and settle the full position. Preserve overnight exposure and financing. Later signals leave the held trade alone. Use one attempt in the next contiguous hour only. An opening already occupied remains blocked even if the position exits on that opening. No weekend catch-up, second attempt after a rejected spread, educator session mask or imported intraday cutoff.

**C07/C08 audit.** Save the initial fill-to-stop distance × filled base units as gross dollar R. After fills on each quote, check the surviving position's executable net value including exit slippage, both fee halves and accrued financing. At the first value ≥0.5R, adjust protection once to estimated zero net. Keep the original target. The new stop can execute only on a later sequence. Test the exact threshold, a just-short case, a concurrent target exit, a jump through the revised level and another rollover. The adjustment can still lose money. [030 event order](../EXIT-EXPERIMENT-030-PROTOCOL.md)

## Seven matched variants

Preserve the original policy names in source references. Distinguish the two B50 labels. Mayne changes a location filter and ICT changes an order price. Each gets separate state, with a shared origin identifier where appropriate.

| Source control | Compare to | Intended difference and check |
| --- | --- | --- |
| [Inter Equity S](../inter-equity/BENCHMARKS.md) | IE-A | Omit the smaller K break. Every raw A event needs an S opportunity. Match U, protection and destination under equal conditions |
| [Mayne B50](../trader-mayne/BENCHMARKS.md) | TM-B | Remove the 61.8–78.6% sweep-depth restriction. Retain the proper half and the breaker price. B signals must be a subset |
| [Mayne E0](../trader-mayne/BENCHMARKS.md) | TM-E | Act after the first qualifying reclaim. Keep E's additional close independent of E0's fill or rejection |
| [ICT A0](../ict/BENCHMARKS.md) | ICT-A | Remove relative body size and closing quartile only. Keep the directional shift and gap. A signals must be a subset |
| [ICT B50-ICT](../ict/BENCHMARKS.md) | ICT-B | Replace the entire retracement price rule with the rounded midpoint. Check premature contact and remaining room at its own price |
| [ICT C+1h](../ict/BENCHMARKS.md) | ICT-C | Rebuild all triples one New York hour later. Keep the 16:00 exit. Count lost time and windows separately |
| [ICT G-return](../ict/BENCHMARKS.md) | ICT-G | Require the later strict recovery of J after valid contact. Check gap invalidation, processing delay and the original deadlines anew |

IE-B versus IE-A, IE-C versus IE-A and ICT-H versus ICT-A already use funded candidate rows. H and A require the identical paired EURUSD/GBPUSD calendar. Never fill a missing peer as an abstention. A subset assertion refers to raw events with the same valid information. Independent account capacity can reverse the apparent subset at the fill stage.

## Ten conditional accounts from parked research

**S26 disposition.** All ten accounts remain withheld. The [compatibility review](s26/REVIEW.md) identifies the native witnesses and unresolved requirements for each account.

The following rows are inventory and compatibility checks only. Preserve their native decision clocks. Require a common qualified calendar with enough prior state **before** exposure. A row that needs a new legacy feature, unsupported input conversion or different historical window remains unavailable in this panel. Do not shorten the primary comparison to admit it.

| ID | What must survive | Admission or blocking check |
| --- | --- | --- |
| T12_D | Sign of the change over 252 completed venue midpoint sessions | At least 253 sessions, exact availability. Flat change abstains |
| MR20_D | Daily ±2 population z-score re-entry | Same 253-session common start, previous and current windows offset by one |
| MIX50_D | Equal-weight signed T12_D and MR20_D score | One account. Absolute score multiplies risk. One abstention halves risk, opposing signs cancel |
| EWPB_D124 | Alternating confirmed daily close pivots, ≥1% impulse, 38.2–61.8% correction, breakout agreeing with 252-session direction | Preserve pivot confirmation delay, full state history, invalidation before breakout, ten subsequent trading bars, structural stop and 2R target |
| EW_FULL_V1 | D1/H4 context and H1 prospective wave 3 or 5, pivot radii 2/4/8 | At least 253 completed bars per frame plus active history. Preserve expiry, parent rechecks, structural stop, 2R target and elapsed 72-hour exit |
| TRL_BRK3_E1 | Completed H4 break with ≥3 touches | Current buffered safety line, favorable-only trailing and scheduled exit after a close beyond it |
| TRL_FXR_M | Filtered ≥3-touch break | Require 90-bar formation, 390-bar angle history, stop projected four bars and fixed target ≥2R from eligible H4 and D1 support or resistance evidence |
| TRL_BRK2_E1 | Exactly two touches | Disjoint from BRK3 on the same line. Keep E1 exits |
| TRL_BNC_E1 | Bounce after ≥2 prior contacts | Separate the completed contact from later pivot confirmation |
| TRL_BRK3_E1_D1 | BRK3 with completed daily context | Preserve D1 publication and full line history. No partial-day context |

- **Daily.** Compare the [117 declaration](../../config/research-candidates-117.json), [118 features](../../src/forex_demo_lab/daily_features_118.py) and [122 runner](../../src/forex_demo_lab/daily_runs_122.py). Preserve one opportunity per session, twice daily simple ATR14 protection and 2R target. The [123 checks](../ENGINE-READINESS-123-RESULTS.md) use invented paths.
- **Elliott.** Use the [124 detector](../../src/forex_demo_lab/elliott_waves_124.py), [125 execution](../../src/forex_demo_lab/elliott_execution_125.py), [126 comparison](../ELLIOTT-COMPARISON-126-PROTOCOL.md), [full configuration](../../config/elliott-full-v1.json), [147 decisions](../../src/forex_demo_lab/elliott_session_strategy_147.py) and [148 paper ledger](../../src/forex_demo_lab/elliott_session_paper_148.py). The [149 bridge](../ELLIOTT-SESSION-COMPARISON-149-RESULTS.md) accepts its legacy controls only on a restricted UTC-midnight, full-day, 2,000 ms finalization profile. Shifted or partial sessions and conversion loss can invalidate that bridge. Do not relabel dates, round prices or force a session to fit.
- **Tori.** The [protocol](../trendline/PROTOCOL.md), [configuration](../../config/trendline-study-v1.json), [count logic](../../src/forex_demo_lab/trendline/signal_count.py) and [invented Level Q replay](../../src/forex_demo_lab/trendline/quote_replay.py) distinguish candle diagnostics from ordered executable quotes. Require qualified Level Q observations and midpoint geometry, 253 completed bars per required frame plus all active history, including up to 600 bars for line lookback. Its original 60 entry-eligible development opportunities per profile are counted **before** capacity, sizing and loss pauses. Preserve the gate and every filter denominator, including the missing-safety-line share. [Unavailable counts](../trendline/RESULTS-234.md) cannot satisfy it. Leave these rows parked where evidence is absent.

## Proof required before comparing money

1. **Bind identity.** Record the committed source and configuration hashes, policy and adapter versions, input basis, calendar, warmup, decision lag, entry attempt rule, exit clock and permitted differences per row. Use a clean, read-only copy of the committed definitions. Never import from the parked working tree. A local edit must never become an undeclared control.
2. **Prove signal parity on invented paths.** Compare all available native events, including abstentions, eligible timestamps, sides, feature values, thresholds, distances and reasons. Include long and short mirrors, ties, sparse history, gaps, changed future suffixes and interrupted restarts. Require exact discrete decisions and independently checked numeric results under the frozen rounding policy. For legacy engines that suppress decisions while occupied, use their pure rule on the same prefix to inspect uncensored signals separately.
3. **Explain each common-account change.** Record the [native opening](../../src/forex_demo_lab/tick_simulation.py), actual publication and common delay, first causal quote and terminal attempt or expiry. Reconcile [019B fill equity](../../src/forex_demo_lab/execution_metrics.py) against the common executable liquidation mark including prospective exit costs. Check bid/ask side, stop overshoot, capped target fills, daily anchor before financing, remaining risk room, lot floors and boundary liquidation. Keep paired traces at the first difference. Any unexplained divergence blocks the row.
4. **Check costs by value.** The proposed [003 base](../../config/tick-pilot-003.json) and [003 adverse](../../config/tick-pilot-003-adverse.json) assumptions use 10:1 leverage and observed spread. [113](../../src/forex_demo_lab/shadow_engine_113.py) and [117](../../config/research-candidates-117.json) use 30:1, with a 1.2-pip adverse floor and different financing. Reconcile changed spread admission, margin, swaps and downstream capacity. Apply spread once. Label every adapted result and retain the original terms as metadata. No earlier return can populate a new cell.
5. **Reconcile counts.** For each row, side, cost and period, retain scheduled origins, observed origins, raw signals, eligible opportunities, account vetoes, attempts, expiries, fills, exits and remaining liabilities. Each terminal reason belongs to one opportunity at its own stage. Count a partial exit against its original trade. For shared origins show both, left only, right only and neither at each stage, with unknown coverage separate. Explain missed winners, avoided losses and subsequent capacity changes. For different clocks use common daily equity and signed exposure. Never invent a one-to-one trade pairing.
6. **Release a coverage table.** Publish each policy × cost × partition with its source version, parity status, counts, first discrepancy and evidence link. Distinguish valid inactivity, insufficient sample, unavailable inputs, failed reconciliation and a complete comparable result. A missing row invalidates its contrasts. A broken common input invalidates the affected panel. No substitution of cash or hidden reduction of the registered test family.

## Earlier findings and remaining inventory

| Earlier work | How it constrains this program |
| --- | --- |
| [001](../EXPERIMENT-001-RESULTS.md), [tick audit](../TICK-AUDIT-RESULTS.md), baseline observer | The OHLC run and observer are versions of the baseline. Keep C00 once. The audit and consumed holdout prevent importing that result |
| [008](../COMPARISON-008-RESULTS.md), [028](../STRATEGY-EXPERIMENT-028-RESULTS.md), [091 review](../RESEARCH-091-RESULTS.md) | Partial 2024 windows were reused development. C01 had three trades per cost and the eight positive challenger cells depended on their largest winner. Report participation and concentration for every rule |
| [030](../EXIT-EXPERIMENT-030-RESULTS.md) | Protection helped five of twelve matched cells and hurt seven. Twenty-four of 45 protected exits still lost. Replay the entire account to capture altered capacity |
| [009 selection](../../src/forex_demo_lab/selection.py), [020](../WALK-FORWARD-020-RESULTS.md), [093](../CHALLENGER-CHRONOLOGY-093-RESULTS.md), [116 stress](../COMBINATION-STRESS-116-RESULTS.md) | Fixed historical selection, chronology and stress procedures reuse existing rules. Keep their candidate sets and trial budgets intact. No additional adaptive account or selector |
| [Trendline alternatives](../trendline/PROTOCOL.md), [230](../trendline/RESULTS-230.md), [247 proposal](../trendline/SOURCE-247-PLAN.md) | Disabled TRL_BRK3_DLY, delayed H1 development timing, paired exit counterfactuals, deferred portfolio, optional context variants and unfinished source work remain parked outside the five rows |
| [Dhesi](../DHESI-TRADES-PLAYBOOK.md), [other economic hypotheses](../STRATEGY-EVIDENCE-117-REVIEW.md), [AI milestone](../PLAN.md#4-ai-comparison) | Discretionary futures/options setups, carry, currency ranking, fundamental value and a future AI comparison lack equivalent fixed EURUSD accounts here. No proxy strategies or extra votes |

Review the inventory against the bound revision before freezing the program. Any newly discovered policy receives an explicit disposition, rationale and impact on the budget before inspection. A comparison blocked by parked work stays visible in the final coverage report.
