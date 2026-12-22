# Gate GD · Account coverage decisions

[Program](../README.md) · [Data requirements](../DATA.md) · [208 decisions](cells.csv) · [Reconciliation](accounts.py) · [Tests](../../../tests/program23/test_s31_accounts.py)

**22 December 2026 · No account admitted.** Each [policy](../s02/adaptations.csv) has four separate decisions. The numbers below count protocol slots. No historical interval, bar, trade, daily return or validation event was counted. The [G4 reproduction](../s30/G4.md) establishes behavior on invented paths only.

| Review | Candidates blocked | Incumbents blocked | Matches blocked | Conditional withheld | Admitted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development · base | 23 | 12 | 7 | 10 | 0 |
| Development · adverse | 23 | 12 | 7 | 10 | 0 |
| Validation metadata · base | 23 | 12 | 7 | 10 | 0 |
| Validation metadata · adverse | 23 | 12 | 7 | 10 | 0 |
| Total | 92 | 48 | 28 | 40 | 0 |

## Reading the decision

Every row joins by policy ID to [S03](../s03/coverage.csv) for instrument, direct grids, local setup conditions, first permitted trigger, expiry and exit. The [S27 register](../s27/accounts.csv) binds core role, matched parent, rule and execution version. The [S26 decisions](../s26/coverage.csv) supply conditional versions, revised dependencies, witnesses, limitations and required remedies. The `blocker` column names the first unmet prerequisite. Other dependencies remain open even if that prerequisite is later resolved.

| Decision and scope | Earliest affected point | Responsibility and next permissible step |
| --- | --- | --- |
| `BLOCKED / NO_SCOPE` · 84 development cells | Before any request, including the earliest warmup or conversion margin. No approved P23 source and dated development scope | Data steward D must document authority, source version, contract, dates, prior exposure, controls and bounded access. After authorization D and independent verifier Q must reconcile permitted development coverage and quality before any count release |
| `BLOCKED / NO_SEAL` · 84 validation cells | Before assigning a protected interval. No qualified untouched window with separate custody and access boundaries | D and Q may reconcile permitted metadata and separation only. Preserve the lock. Owner, custodian and independent reviewer must satisfy GV before any sealed run. Price-dependent checks belong to GR |
| `WITHHELD / COMPONENT_ONLY` · 40 conditional cells | Before whole-account inclusion. Prior examples cover isolated components. Both partition restrictions above also apply | Research lead P retains each exclusion. Inclusion would require a newly reviewed scope, independent parity including history and execution, and the applicable D and Q checks. No parked study is activated |

The review reconciled the existing specifications and exclusion decisions. No dated source evidence resolved the blocks. The first affected **market instant is unknown**. No observed gap, failed price test, eligible inactivity, zero return or performance result can be inferred. An unsupported start, mark or exit makes dependent comparisons unavailable. Preserve all 57 questions and the original denominators.

## History before funding

All policies share the EURUSD study calendar. The [partition contract](../DATA.md#partition-contract) calls for at least three contiguous full development years and two later untouched full validation years. Reserve at least **120 earlier eligible weeks** and extend backward for every longer requirement, publication dependency and uninterrupted prior visit. Use a fixed common start. Rebuild features causally. Start each funded book flat with no inherited orders, active setups or capital. A barred gap requires fresh qualifying history.

The `history` keys below expand the [S27 numeric floors](../../../src/forex_demo_lab/program23/history.py). They supplement the row's direct chart and the [S03 timing rules](../s03/ELIGIBILITY.md#account-and-peer-requirements). A count alone cannot establish finality or continuity.

| Key | Additional minimum and evidence |
| --- | --- |
| CL | 120 each H4, M15 and M5 plus 201 H1. Preserve first contact and publication order |
| JEA | 120 each W1, D1, H4, M15 and M10 plus 201 H1. Rebuild M10 separately and split at New York 17:00 from underlying observations |
| IE | 120 H4 each with all 16 M15 children plus 201 H1. A total child count can hide a missing interval |
| TM | 120 full W1 and 120 H4 plus 201 H1 and 240 each M15 and M5. Check the Sunday opening and Friday boundary in New York |
| TM_LONDON | All TM requirements plus 20 regular London weekdays and 28 overnight M15 intervals. Check UK and US time changes independently |
| ICT | Prior regular New York day and evening, required bodies and row-specific M5, M15 or H1 windows. Preserve the earlier gap, opening update, reference cutoff and complete triples where applicable |
| HOURLY | 201 completed H1 and the next contiguous bucket for C00–C08 and both voting rules |
| CASH | No indicator bars. The common prefix, funded interval, UTC day boundaries and endpoint still define the dated comparison. Without those dates even a constant balance cannot supply aligned daily changes |

### Paired observations

Only the four ICT-H cells directly require GBPUSD. For each [ICT-A raid](../DATA.md#the-peer-is-a-separate-dependency) align the two M5 schedules in UTC. Establish each market's own S extreme and every complete interval after S through N by A's publication. Preserve receipt order and the unchanged EURUSD instruction. A timely tie can decline, proven lateness can miss, and missing coverage or uncertain ordering remains unknown. No peer trade, nearest observation or waiting for later evidence is allowed.

The full panel needs H. The other 164 core cells lack a direct peer requirement but share the EURUSD block. Even with qualified EURUSD, 41 policies × two development costs would be at most 82 potential slots before any other exclusions. **No subset was registered or approved.** Every `reduced` value is `NO`. A narrower study requires its own prospective scope, permission, calendar and gate. It cannot release a full comparison or validation claim.

## Risk, marks and settlement

`basis` describes setup construction. Each trading path also needs ordered, valid executable sides, cost support and complete coverage through [settlement](../s08/CONTRACT.md). Both profiles need independent sizing, fees, spread counted once, slippage, financing, protection and gap treatment. Preserve [UTC risk days](../s07/CONTRACT.md#utc-risk-day-and-drawdown), reservation and pause state through closures. Record a common UTC mark on every required day including flat days. `flat` means CASH has no order or position exposure.

Predeclare last entry, liquidation start and exclusive end. Apply the earlier restriction to ICT's 16:00–16:15 New York and TM-E/E0's 16:00–16:15 London exits. Maintain protection on each ComLucro remainder. Full exits also require terminal coverage. Never extend a window to repair an unresolved liability.

### Conditional dependencies

`native+UTC` requires reconciling native paths against common risk and marks. The [component review](../s26/REVIEW.md) remains binding. Preserve 253 venue sessions for the daily rows and active swing history for EWPB_D124. EW_FULL_V1 needs 253 per frame, all parent and count histories and its 72-hour exit. All five line profiles need H1 midpoint construction, H4 history and ordered Level Q evidence. TRL_FXR_M also needs D1 targets and the angle and level histories. TRL_BRK3_E1_D1 needs independent daily line context. The register retains the longer per-row histories, including up to 600 bars. Neither a bid chart nor synthetic parity qualifies those sources.
