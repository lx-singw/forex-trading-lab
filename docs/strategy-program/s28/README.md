# Phase 4 · Sprint 28 · Statistical reference and reports

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-4--controls-comparison-and-independent-acceptance) · [G3](../s27/G3.md) · [Evaluation protocol](../EVALUATION.md) · [Release requirements](../GATES.md)

**22 December 2026 · S28 complete on invented ledgers.** All 57 registered questions stay in one Holm family. A missing comparison keeps its place even if all 56 others reject. The example illustrates the calculation only. All 23 candidate assessments remain inconclusive. No historical performance, ranking or trading eligibility has been established.

## What ran

| Component | Evidence |
| --- | --- |
| [Account outcomes](OUTCOMES.md) | Exact marks, costs, overnight charges, partial exits, pauses, drawdown, zero trades, scratches, missing proof and arithmetic concentration |
| [Pair comparisons](CONTRASTS.md) | Common calendars, signed daily differences, campaign dependence, shared opportunities, exposure, losses and undefined correlations |
| [Statistical reference](INFERENCE.md) | Pinned PCG64, 50,000 paired draws per block length, centered upper tails, uncentered marginal intervals, exact Holm boundaries, ties and first failure |
| [Study and reports](CONTRACT.md) | 42 core policies, ten withheld labels, two costs, eight families, five educators and 1,326 unique pair slots per panel |
| [Traceability](coverage.csv) | 11 [S04 study cases](../s04/shared.csv) with 43 variants. The [verifier](verify.py) checks the cumulative assignments, frozen [question IDs](../s01/questions.csv), account order and 44 S28 tests |

Through S28, **344 of 356 cases and 1,018 of 1,062 variants** have reached their assigned sprint. Three cases with eleven variants belong to S29. Nine cases with 33 variants belong to S30. G3 remains the latest completed gate.

## Worked report

The [built-in example](../../../src/forex_demo_lab/program23/illustration.py) uses ten invented weekday marks on January 3–14, 2000. The dates are labels. The daily amounts were chosen to exercise arithmetic branches. The example supplies 82 of 84 core ledgers. One supplied ledger declares an outage, so 81 cells reconcile. All ten conditional rows stay withheld under both costs.

| Inventory | Base | Adverse |
| --- | ---: | ---: |
| Complete core cells | 42 | 39 |
| Complete core pairs | 861 | 741 |
| Invalid pairs | 0 | 41 |
| Unavailable pairs | 0 | 79 |
| Withheld pairs | 465 | 465 |
| Total pair slots | 1,326 | 1,326 |

Of the 57 adverse questions, **46 vary, eight are constant and three lack evidence**.

- CL-A minus CASH is +1 bp on every date. JEA-B minus JEA-A is zero on every date. Both have an observable mean and zero variance. Neither supports inference. CL-C minus CASH has a single +4 bp date and a mean of +0.4 bp per day across all ten marks.
- IE-A versus IE-S is invalid because IE-S has unobserved prices. TM-B versus TM-B50 and ICT-C versus ICT-C+1h are unavailable because the adverse comparators are absent. All three base comparators exist. The [study tests](../../../tests/program23/test_s28_study.py) supply favorable development results separately and reject mixed partitions.
- A separate shared-control test deletes or reorders marks in adverse C00. All 23 dependent questions and 41 core pairs become unmeasurable. The base panel, index digests and raw results of the other 34 questions stay unchanged. Holm still processes 57 slots.
- Every untestable slot keeps probability one for Holm bookkeeping. Its status and reason remain visible. In a separate two-day stress, varying positive gaps produce 56 corrected rejections. The omitted ICT-C+1h comparison remains untestable at rank 57. No family or educator gains a smaller denominator.

| Mean block length | Draws | Corrected rejections | Changed decisions from primary |
| --- | ---: | ---: | ---: |
| 20 days, primary | 50,000 | 1 | 0 |
| 5 days | 50,000 | 1 | 0 |
| 60 days | 50,000 | 11 | 10 |

The ten-date sample is deliberately short. Longer blocks can traverse this artificial calendar several times. The change in ten decisions demonstrates why sensitivity results stay visible and why selecting the most favorable block would be misleading. The sample fails the horizon and trade-count requirements. No screen in this example can qualify a strategy.

## Reproduce and inspect

Use the reviewed Linux environment with CPython 3.12.3, SQLite 3.45.1 and local Git objects for the inherited checks. No statistical installation is required. From the repository root run

```sh
sha256sum --strict --check docs/strategy-program/s28/S28.sha256
python3 -I -B docs/strategy-program/s28/verify.py
python3 -I -B docs/strategy-program/s28/preview.py
```

The final command computes both file hashes in memory. To create the local example once, run

```sh
python3 -I -B docs/strategy-program/s28/preview.py --write-example
```

Open `reports/p23-s28/index.html` locally. The page links to the adjacent `evidence.json`. A preexisting destination is never replaced. Both generated files remain ignored. The main tables and receipt work offline without JavaScript. Optional filters narrow the pair table by policy, profile and status. They cannot change any test or underlying record.

| Receipt | SHA-256 |
| --- | --- |
| [S28 manifest, 18 files](S28.sha256) | `4ec7fbfefdb64b660bd6056d1c2edf5ef4ee31caeef4993669ee9fd1a8633efc` |
| Example input | `844911b4eb91b73b0aa75ae1e2087447bb06187923b5500bebf25e585202d5c1` |
| Exact JSON | `f34ef9bcfccb9e77f2ae2c1779a7482c44b69a44e54a9f4d5b3356d4c9e6e729` |
| HTML | `4664473a3a3013edc6a224ce25d95f53819ec503a35285f9a36b6c41b7827d01` |

The [report tests](../../../tests/program23/test_s28_reporting.py) reverse the ledger order and require byte-identical results. The [numerical tests](../../../tests/program23/test_s28_inference.py) use independent date-frequency calculations. Additional local checks reconciled the ten-date example in a separate integer implementation across all 171 block and question combinations. All 795 filter combinations agreed with the JSON using a test DOM. The prior 27 sprint verifiers ran separately.

**Next is Phase 4, S29.** Rehearse both artificial partitions end to end, verify deterministic sharding, coverage and forbidden access, measure resource needs and produce audit exports. [G4](../GATES.md) awaits independent reproduction at S30. The [data restrictions](../DATA.md) remain in force. No historical trial, account access, deployment or order took place. [Earlier work](../PARKED.md), including Tori and Sprint 247, remains parked.
