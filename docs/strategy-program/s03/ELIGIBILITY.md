# Which histories could support the comparison?

[Sprint 03](README.md) · [Admission requirements](../DATA.md) · [Access handoff](../s01/ACCESS.md) · [Evaluation](../EVALUATION.md)

**21 December 2026 · Decision by D, checked by Q.** No documented source and interval combination establishes eligibility. The first failure occurs before requesting any observation. There is no verified, permitted EURUSD revision covering the required chronology, and no proven GBPUSD match. Actual coverage, first missing instant, sample sizes and results remain unknown. No exposure or access permission changed in S03.

## Read the four registers together

| Question | Key and decision |
| --- | --- |
| Can we obtain the required evidence? | [Sources](sources.csv) has one record per route, known revision or explicit unknown, and instrument. Every use is desk review, every requested interval unassigned. [Review and missing proofs](SOURCES.md) |
| Which dates are protected? | [Windows](windows.csv) has 17 contiguous civil-label intervals per instrument. Each of the four purpose columns is a separate closed decision. They apply to **every** route, including a new vendor. The data steward D owns each decision. Q checks it. |
| What might influence selection? | [Publications](publications.csv) separates release dates from market ranges. The [review](PUBLICATIONS.md) distinguishes direct examples, aggregate information, other markets and undated material. It supplements the lab history below. |
| Who depends on it? | [Coverage](coverage.csv) joins by canonical policy ID to [G0](../s02/adaptations.csv). Look up the primary instrument and any direct peer. Intersect their requirements and those of the common calendar with every affected source, purpose and date. Any missing proof blocks that scope. |

A decision on a particular request would need one row per source revision, instrument, contiguous interval and purpose. **There are zero such requests.** The tables above store the common restrictions once. For example, selecting a replacement archive for EURUSD development would still intersect the 2025 exclusion if a stored chunk included any of that year. GBPUSD context for ICT-H would also fail if it touched November 2026. An unassigned interval supplies no authority.

## Prior access and publication overlap

Read ranges as `[start, until)`. Empty outer bounds mean open-ended. Labels are from earlier records. Source-local midnight, bar labels and UTC can differ. Widen the exclusion for all plausible offsets, margins and portions of affected sessions or keep the span blocked if the conversion is unresolved. The invented UTC inputs in [screen.py](screen.py) illustrate the overlap test only.

- [Earlier inventory and trial history](../../trendline/RESULTS-202.md) records the user's 18 November 2026 report of no known exposure for the 2018–19 candidate. The lab's [30 November update](../../trendline/RESULTS-242.md) discloses incidental EURUSD daily examples labelled 1–5 and 8 October 2018. The later evidence disqualifies that proposal. No copying of the prices into rules was reported. Links and headers for other 2015–19 dates establish neither inspection nor independence. The undated displays in reviews 161 and 165 may overlap. Their count and dates remain unresolved.
- The lab previously processed 2020–23 HistData labels and separately examined March and July 2023 Exness labels. Keep all legacy reviews blocked. The parked [H1 count plan](../../trendline/SOURCE-247-PLAN.md) distinguished broker labels `[2019-12-31, 2023-01-01)` from target UTC `[2020-01-01, 2023-01-01)`. This records its proposed retrieval margin only. It establishes no execution, clock assumption or entitlement here.
- The earlier [comparison](../../COMPARISON-008-PLAN.md) and [lab history](../../CONTEXT.md) document 2024 H1 exposure and reuse including January, April and July. October failed its clock review and stays excluded. Other 2024 material remains development-only under separate authorization. Preserve [the prior policy](../../RESEARCH-091-POLICY.md), the consumed 2025 holdout, October 2026 quarantine and November–December 2026 reservation. These restrictions include warmup and final exits. Every other unallocated date remains closed.
- The GBPUSD policy column carries the **paired study restriction** where EURUSD is barred. For example, `DISPLAYED_LABELS` on the GBPUSD row identifies the EURUSD conflict. There is no inference that someone saw GBPUSD on that date. Independently screen GBPUSD knowledge, including the 2022 and 2024–26 published summaries.
- Each window lists `named` and `possible` publication IDs with intersecting market ranges. A named instrument can occur in an aggregate. Possible matches include proxies, baskets or unspecified markets. A hit is a review flag, never proof of daily inspection. Outside-market context remains separately listed. Keep all 23 unbounded groups in review even if the overlap columns are empty. A release date cannot supply missing market dates.

D and the research lead must reconcile any candidate with Q, including the affected hypotheses, prior trial choices, user and reviewer knowledge, who saw outcomes and when, and any previously unrecorded use. Preserve stricter decisions and superseded proposals. A new filename, timeframe, symbol suffix or broker cannot erase an exposed episode. Unresolved exposure prevents certification.

## Chronology and minimum history

Apply the [common partition contract](../DATA.md#partition-contract) before considering the grid details. Require at least **120 eligible earlier weeks**, all longer local histories and uninterrupted state, **three full contiguous development years** and **two later full untouched validation years**. Reserve enough permitted time for finality and liquidation. A year of context supplies at most 53 weekly starts. Do not count interrupted weeks as complete, compress closures or move a common start after viewing data.

| Prior proposal from [review 242](../../trendline/RESULTS-242.md) | P23 decision in addition to its two-year development shortfall |
| --- | --- |
| Development 2016–17, validation 2018–19 | Reject the failed validation proposal. The old 2017 context alone is also too short. |
| Development 2021–22, context 2026, validation 2027–28 | Legacy block and protected months inside context. No bridging. |
| Development 2021–22, context 2027, validation 2028–29 | Legacy block. One fresh year after the protected span cannot supply 120 weeks. |
| Context 2027, development 2028–29, validation 2030–31 | Insufficient development warmup and duration. The old date check left future rights, coverage and independent custody unresolved. |

No dates roll forward automatically. Reconstruct indicators, pivots, publication status and prior visits from the authorized past. Retire spent levels even during warmup. Require a fresh complete prefix after any unsupported gap. Eligible trailing development can supply validation context only in the forward direction under the sealed protocol. Start each partition with fresh capital, flat and free of pending orders and inherited setups. Enforce each rule's first in-partition origin. Freeze last entry, expiry, required marks, settlement deadline and hard read limit before access. An unresolved mark or exit blocks the dependent path and comparisons.

## Account and peer requirements

The [52-row matrix](coverage.csv) summarizes [P23-G0.1](../s02/DEFINITIONS.md). `grids` describes direct inputs. `local_history` includes common collection minima. Apply both and the common prefix above, retaining the longer requirement. Timing shorthand uses each [source chapter](../s01/participants.csv) and [event order](../s02/PRIORITY.md). The exit column describes position handling or the local exit window. Every account also requires complete marking and terminal settlement under the frozen protocol.

| Scope | Required reconstruction and decisive checks |
| --- | --- |
| CL-A to C | UTC H4/M15 and H1/M5, ordered first visits, parent and child publications, partial exits and residual protection. |
| JEA-A to D | Venue weeks, 17:00 New York days, UTC intraday frames. Rebuild M10 separately, split H4 at the day boundary and account for shortened schedules. |
| IE-A to C and IE-S | All 16 UTC M15 children per H4. Preserve exact crossing order, new-level publication and the separate response deadlines. |
| TM-A to E, B50 and E0 | Full Sunday–Friday 17:00 New York weeks for A. Reconstruct intraday visits for B–D and the prior 20 regular London weekdays and 28 overnight M15 bars for E. Allow for UK and US clock changes on different dates. |
| ICT-A to H and four matches | Consecutive reference days, prior evening, timely pivots, individual windows and earlier H1 gaps where required. Preserve the New York exit and the separate H dependency below. |
| CASH, C00–C08, UNANIMOUS and AGREE2 | Same eligible dates and marks even for cash. Hourly controls require at least 201 completed H1, verified next contiguous bucket, overnight path and financing. |
| Ten [conditional references](../COMPARATORS.md#ten-conditional-accounts-from-parked-research) | Withhold pending S26 review. Verify venue midpoint sessions, 253-bar minima by frame and full active histories. Preserve Elliott pivot, expiry and restricted legacy bridge rules, trendline Level Q, angle and line lookbacks and original opportunity gates. Keep every legacy project parked. |

**ICT-H.** Retain [ICT-A's decision](../s02/H08.md) and [H's peer condition](../../ict/strategies/H.md). Match the same scheduled UTC M5 raid interval S and every complete interval after S through confirmation N. Use each pair's own S extreme. For a buy, EURUSD must stay strictly above its low and GBPUSD must extend strictly below its low. Mirror at the highs for a sale. Require proof of completion by A's publication, including equal-timestamp order.

A timely tie or non-extension on the peer declines H. A proven late publication is a miss even inside the processing allowance. Missing, stale or ambiguously ordered evidence is unresolved. Never fill gaps, pick the closest tick, wait for the answer or open a GBPUSD position. Compare A and H on the identical paired calendar, with independent account state. No peer means no complete 23-candidate comparison. A narrower EURUSD-only development panel would require separate registration and admission, including its controls. It could neither supply H later by splicing nor reduce the 57 planned test slots.

## Why two validation years could still be inconclusive

[TM-A](../../trader-mayne/strategies/A.md) requires a [testing week starting after funding or at funding](../../trader-mayne/RULES.md) and the immediately following regular opening. At most 105 weekly starts fit in two calendar years, hence at most **104 adjacent pairs** before any chart, fill or position constraint. A settlement tail cannot create a new entry. Losing five eligible openings leaves at most 99 opportunities. An interrupted week can affect both neighboring pairs. An unknown schedule leaves the count unknown.

This is an upper bound from the rules. The [evidence floors](../EVALUATION.md) include at least 400 common daily marks, 20 expected 20-day blocks, 100 completed candidate trades per cost profile and 20 per full year in each profile. The weekly ceiling leaves little room for ordinary exclusions. Decide any longer horizon prospectively before observing results. Preserve an inconclusive outcome if a floor fails. No historical counts or horizon choice were made.

## What would change the decision?

1. **D and research lead** obtain scoped authority and resolve the [specific missing proofs](sources.csv) for a proposed upstream, venue, product revision and symbol map, including permitted use, retention, reporting and expiry. Record each original and UTC bound, pinned zone rules, conversion uncertainty, session revisions and both feeds' clock evidence. No new request follows from this finding.
2. **Engineering and Q** require ordered bid and ask updates, receipt and event clocks at known recording points, comparable finality, control totals, correction history and measured gap evidence. Predeclare allowable error, quote age, opening lag, publication lag and outage limits. Verify contracts, lot and price grids, commissions, financing and slippage assumptions. Preserve spread once. Bar exports and assumed delivery cannot resolve those gaps.
3. **Custodian and Q** bind exact storage chunks and hashes, retrieval margins, approved readers, one-use state, hard bounds and incident handling. Block any path that could return barred rows before filtering, including previews, automatic history, cache, redirects and retries. Seal validation separately. Unexpected exposure requires a sanitized receipt, quarantine and review before further action.
4. **At S31 after G4** independently qualify only authorized development and context under [GD](../GATES.md). Reconcile first and last eligible events, missing spans and their earliest downstream effects before approving any account. Keep validation to metadata until the authorized S35 run after GV. Missing observations remain unknown. No permission to collect, count or trade is implied.
