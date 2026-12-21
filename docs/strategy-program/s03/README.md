# P23-S03 · Data review and Phase 0 closeout

[Program](../README.md) · [Roadmap](../ROADMAP.md) · [Gates](../GATES.md) · [Parked work](../PARKED.md)

**21 December 2026 · Phase 0 complete · 3 of 36 sprints · Historical comparison blocked**

The lab can proceed to simulator work with invented records. The written evidence establishes neither an eligible EURUSD history nor synchronized GBPUSD coverage for ICT-H. No feed, development dates, validation dates or market reads were approved. S03 satisfies the [desk review requirement](../ROADMAP.md#phase-0--scope-and-specifications). Data admission remains a separate decision at S31.

## Evidence and decisions

| Question | Finding | Evidence |
| --- | --- | --- |
| Which sources qualify? | **None established.** Reviewed 40 documented routes and two unassigned alternatives for each instrument. Missing rights, revision, clock or coverage evidence differs by route. Some products lack the necessary observations even as described. | [Availability review](SOURCES.md) · [84 source records](sources.csv) |
| Which periods can we use? | **None assigned.** All 34 instrument intervals are closed for context, development, validation and settlement. All four earlier calendar proposals fall short of this program's minimum development period. | [Chronology](ELIGIBILITY.md#chronology-and-minimum-history) · [Window register](windows.csv) |
| What may already be known? | **58 publication groups**, 35 with date ranges and 23 without reliable bounds. The review distinguishes prior lab observations, direct teaching examples, pooled results and possible overlaps. | [Five collections](PUBLICATIONS.md) · [Publication register](publications.csv) · [Lab exposure](ELIGIBILITY.md#prior-access-and-publication-overlap) |
| Which comparisons can run? | **Zero.** All 42 core accounts × two cost profiles × two partitions are blocked. Ten conditional accounts add 40 withheld cells. No activity counts, returns or rankings can be inferred. | [Account requirements](ELIGIBILITY.md#account-and-peer-requirements) · [52 policies](coverage.csv) |
| Is the minimum horizon sufficient? | **Unproven.** Even an ideal two-year calendar allows at most 104 adjacent weekly opportunities for TM-A before filters. Five lost openings put it below the 100-trade floor. Review horizon feasibility before observations. | [Weekly bound](ELIGIBILITY.md#why-two-validation-years-could-still-be-inconclusive) · [Evaluation rules](../EVALUATION.md) |

## Phase exit

| Sprint | Accepted work | Scope still closed |
| --- | --- | --- |
| [S01](../s01/README.md) | Frozen sources, 23 strategies in eight families, 12 references, seven matched controls, ten conditional controls, 356 source cases and 57 directed questions | No case execution or market access |
| [S02](../s02/README.md) | All three specification issues resolved. **G0 passed for P23-G0.1 definitions only** | No simulator, data or performance approval |
| S03 | Source, exposure and account matrices, prior calendar decisions and invented exclusion tests | No new trial, count, capture, observation, backtest or order capability |

All other gates remain pending. No new decision changes a rule, hypothesis, budget or prior exclusion. Keep Tori, local Sprint 247, previous experiments, collectors and pilot work parked. The 14 modified and six untracked paths inherited from the parked work are outside this delivery. Their starting aggregate SHA-256 was `5a721aed07bc6743125d594d1157306262ad9c55e0e9b9f617e4f4a6c362f683`.

## Review and reproducibility

**D · Codex data steward** owned the desk review, with separate Codex reviews of availability and publications. **Q · Codex S03 Verifier** independently reconciled the records, checked the evidence locators, repeated the demonstration and verified the final nine files on 21 December 2026. The desk review passed. The version of one insufficient EURUSD product (INFINITECH 1.0.1) is preserved without inferring an available GBPUSD revision.

Source paths and publication line numbers refer to [the S02 snapshot](https://github.com/lx-singw/forex-trading-lab/tree/4d29b44171d281dac3d1266d31a1219faa32d571). The [manifest](S03.sha256) binds the four registers, three reviews and two Python files. Its SHA-256 is `a56eccd62106f128d559616faa32ef0884eda60ee556a0c4d152a988b9c9ac41`. The commit introducing this receipt identifies the S03 revision. Recheck the scoped commit, remote main and protected files after push.

Run from a checkout containing the pinned history with Python 3.10 or later.

```sh
python3 -I -B docs/strategy-program/s01/verify.py
python3 -I -B docs/strategy-program/s02/verify.py
python3 -I -B docs/strategy-program/s03/verify.py
```

The [S03 check](verify.py) reconciles 52 committed document references, source decisions, account IDs and all dated publication intersections. Q independently counted 54 named and 118 possible intersections. A single publication can intersect several intervals. Q also checked 87 additional name, purpose and boundary cases and 1,024 five-week calendar combinations.

The [demonstration](screen.py) uses invented identities and ranges only. Renaming `holdout-2025.csv` to `unused-2032.csv` leaves the disposition `CONSUMED`. An overlapping chunk, a one-second warmup overlap, a UTC offset and a settlement tail also trigger the applicable restriction. Unknown identities and clocks fail closed. Four invented calendars yield 104, 99, 102 and unknown. These checks demonstrate policy behavior. An enforceable reader, custody separation and trusted source identity still require implementation and independent testing.

## Handoff

- **S04 is next and has not started.** Q can author independent invented tapes and expected ledgers, map all 356 obligations and demonstrate detection of an incorrect total. Keep native and common expectations separate.
- **S26 and S30** retain the ten conditional decisions and the access-control tests for later review. Neither inherits an admission.
- **S31 after G4** requires [new supporting evidence and scope](ELIGIBILITY.md#what-would-change-the-decision) before development qualification. Keep validation sealed. S03 authorizes no acquisition or retry.
