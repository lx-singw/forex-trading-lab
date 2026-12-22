# Archive inventory and study boundaries

[Sprint 26](README.md) · [Machine inventory](archive.csv) · [Decision ledger](coverage.csv) · [Original dispositions](../s01/exclusions.csv) · [Parked work](../PARKED.md)

## What was inventoried

The archive is a register of declared policies, repeated uses, exclusions and existing evidence restrictions. No price archive was opened, listed or sampled. A file name in the register identifies a committed definition or a prior decision. It grants no right to read market data.

The [67 records](archive.csv) join the [23 candidates](../s01/participants.csv), [29 other policies](../s01/controls.csv) and 15 decisions below. The original definitions for archive paths are bound by [S01](../s01/sources.sha256) at [77e7d6a](https://github.com/lx-singw/forex-trading-lab/tree/77e7d6a7fde1f77d762700aa872e0bbdb05fd335). The [S26 bindings](sources.sha256) refer to [343f1a0](https://github.com/lx-singw/forex-trading-lab/tree/343f1a0ba6d7b2fafca901af1c6067751e9ae99a). All 19 primary conditional sources and the model definition match S01 byte for byte. The 27 additional bindings cover supporting definitions and metadata. The [test harness](../../../tests/program23/conditional_reference.py) reads those Git objects by exact path and hash. It projects named calculations without importing parked packages or invoking their study runners.

Each policy record lists its ID, family or parent where relevant, alternate labels, evidence sprint, historical status, slot count and source paths. An S26 receipt means a compatibility decision only. The 15 records with `ARC-` IDs carry zero slots. Their IDs are stable locators for the rows of the frozen exclusion register. The source paths identify the evidence for the original decision.

| Class | IDs | Historical slots | Evidence |
| --- | ---: | ---: | --- |
| Candidates | 23 | 92 blocked | [Eight families and 166 entry cases](../s24/README.md#phase-3-coverage) |
| Incumbents | 12 | 48 blocked | [CASH and C00](../s10/README.md), [C01–C08 and two voting accounts](../s25/README.md) |
| Matched variants | 7 | 28 blocked | IE-S, TM-B50, TM-E0, ICT-A0, ICT-B50-ICT, ICT-C+1h and ICT-G-return |
| Conditional | 10 | 40 withheld | [Ten decisions](REVIEW.md) |
| Repeated, excluded, parked or alias records | 15 | 0 | [Frozen exclusion evidence](../s01/exclusions.csv) |

The 29 controls and matches have 51 distinct names including their IDs. All names resolve uniquely. Including the candidates gives 74 accepted labels for 52 identities. Alias membership has no effect on support counts, capital, exposure, the 356 case obligations or the [57 directed questions](../s01/questions.csv).

## Prior decisions retained

| ID | Treatment | Reason |
| --- | --- | --- |
| ARC-01 | Duplicate | Baseline 001, tick audit and observer 018 use C00. Different reporting or fill methods add no signal |
| ARC-02 | Duplicate | 008, 028, 030 and adapter 114 reuse C00–C08. Keep the exit variants C07 and C08 individually because they can release capacity |
| ARC-03 | Excluded | 009, 020 and 093 evaluate selections over existing rules. No adaptive funded selector is registered |
| ARC-04 | Duplicate | 116 stress paths reuse the frozen 115 votes |
| ARC-05 | Excluded | 090 and 091 cover source feasibility and readiness. The 098 reference-rate integrity check also defines no trading rule |
| ARC-06 | Duplicate | Count CASH and each daily and wave rule once across 115, 117, 126, 145, 149 and trendline experiment A |
| ARC-07 | Alias | B50 maps to TM-B50. B50-ICT and ICT-B50 map to ICT-B50-ICT. Sweep depth and retracement price remain distinct |
| ARC-08 | Duplicate | The five standalone collections share baselines and budget history. A repeated comparison adds no identity |
| ARC-09 | Parked | TRL_BRK3_DLY is disabled and outside the five trendline profiles |
| ARC-10 | Parked | Trendline B pairs counterfactual exits. C is a deferred portfolio. Neither supplies a standalone account |
| ARC-11 | Parked | Weekly, monthly and connected-line context alternatives are outside the registered daily variant |
| ARC-12 | Parked | Delayed H1 counts, source review and unfinished Sprint 247 have no transferable permissions or execution evidence |
| ARC-13 | Excluded | Dhesi's discretionary futures and options proposals have no fixed EURUSD account |
| ARC-14 | Excluded | Currency ranking, carry and fundamental value require inputs beyond the single price stream. No proxies |
| ARC-15 | Parked | The AI milestone has no frozen decision rule for this panel |

## Repeated budgets

The [declaration checks](../../../tests/program23/test_s26_boundaries.py) recover the following memberships independently from the frozen constants and configs. Historical trial allowances remain attached to the original studies. No allowance, approval, expense or prior result transfers to the new panel.

| Original scope | Policy membership | Original planning unit |
| --- | --- | --- |
| 117 daily | T12_D, MR20_D, MIX50_D and CASH | 16 cells, including CASH |
| 124 and 126 | EWPB_D124 plus the four daily-panel identities | Four additional planned cells. The comparison reuses the five identities |
| Full Elliott controls and 145 / 149 | EW_FULL_V1, EWPB_D124, T12_D and CASH | 16 per declared 145 track. Separate qualified and hypothetical tracks |
| Trendline experiment A | Five registered line profiles, T12_D and CASH | 28 per track. The separately planned paired analysis stays parked |

These overlapping sets contain **11 distinct identities** including CASH. Only the other ten are conditional. In P23 each policy has two costs and two chronological partitions. There are 253 candidate pairs and 276 candidate-to-incumbent pairs per panel. The 230 additional candidate-to-conditional comparisons per panel remain unavailable, a total of 920 across the four panels. No placeholder return, extra test or replacement comparator enters the registered analysis.

## Access inventory

The [S03 review](../s03/README.md) remains the source of record. The verifier checks its manifest and reconciles every route, window and publication record. No source was requested or requalified in S26.

| [Source records](../s03/sources.csv) | Blocked | Insufficient | Parked | Admitted |
| --- | ---: | ---: | ---: | ---: |
| EURUSD | 21 | 13 | 8 | 0 |
| GBPUSD | 34 | 0 | 8 | 0 |

The 84 records cover 42 routes for each of two instruments. The route count is unrelated to the 42 core accounts. All [34 interval records](../s03/windows.csv) remain closed for warmup, development, validation and settlement. The [58 publication groups](../s03/publications.csv) include 23 without bounded market dates. Retain the [earlier exclusions and failed calendars](../s03/ELIGIBILITY.md) for alternate providers, renamed inputs and peer context. No assignment of a new calendar or shortening of the primary interval follows from this inventory.
