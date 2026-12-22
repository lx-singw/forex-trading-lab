# S29 · The combined and source study matrices

[Population](../EVALUATION.md#1-lock-a-comparison-panel) · [CL study](../../comlucro/STUDY.md) · [JEA study](../../jeafx/STUDY.md) · [Inventory](../../../src/forex_demo_lab/program23/matrix.py) · [Tests](../../../tests/program23/test_s29_matrix.py)

## One replay, three views

The [S04 assignments](../s04/shared.csv) preserve the original study budgets. `inventory(development, validation)` receives two immutable [S28 reports](../s28/CONTRACT.md) built from artificial data. It projects three views of the same accounts. ComLucro and JeaFx reuse the combined ledger rows, controls, costs and dates. The two source views consume **zero additional trials**. All original projects remain [parked](../PARKED.md). The only statistical family is the combined [57-slot registration](../s01/questions.csv).

A cell means one policy at one profile in one partition. Each policy has four slots. In the following table the first three columns give policy counts. The last three give cell counts across all four panels.

| View | Core policies | Other candidate extensions | Withheld policies | Core cells | Extension cells | Maximum cells |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Combined | 42 | 0 | 10 | 168 | 40 | 208 |
| ComLucro | 15 | 0 | 10 | 60 | 40 | 100 |
| JeaFx | 16 | 3 | 10 | 64 | 52 | 116 |

All three designs use CASH, C00 through C08, UNANIMOUS and AGREE2. The combined core adds 23 candidates and seven matched variants. The original ComLucro design adds CL-A through CL-C. The JeaFx core adds JEA-A through JEA-D and its original optional design also asks about the three CL candidates. Those three accounts are already in the combined core. The [ten S26 exclusions](../s26/coverage.csv) keep explicit rows and reasons in each view. Their 40 cells describe planned coverage only.

## Comparison arithmetic

The first three numeric columns count requested differences **per partition and cost**. Each pair uses the same funded dates and the same two ledger rows as that panel. No strategy reruns for a pair.

| View | Within candidates | Candidate vs twelve controls | Candidate vs extensions | Requested per panel | Across four panels |
| --- | ---: | ---: | ---: | ---: | ---: |
| Combined | 253 | 276 | 230 | 759 | 3,036 |
| ComLucro | 3 | 36 | 30 | 69 | 276 |
| JeaFx | 6 | 48 | 52 | 106 | 424 |

The inventory validates all 1,326 unordered S28 pairs in every panel before selecting these subsets. The full grid retains the matched variants and control comparisons. Group names here are `internal`, `control` and `extension`. Net difference is left minus right in USD. Mean is the signed average per eligible date in basis points of initial capital. The JeaFx extension places JeaFx first in comparisons with ComLucro, reversing the combined CL-first sign. The two-day check of JEA-A versus CL-A gives +6 USD and +3 bp per day. The combined CL-A versus JEA-A row gives −6 USD and −3 bp per day.

## Evidence checks

1. Require development first, validation later. Reject intersecting calendar envelopes including explicit closures. Each report must bind the frozen rules, release, profile order and all policy IDs. Every valid outcome must agree on partition, cost, policy, exact date list and settlement. Every measurable pair must agree on both members, dates, daily signs, total and mean.
2. Recompute the S28 input digest for each partition from both cost grids, their statuses, reasons and available ledger digests, the calendar and the frozen register. Every cell in the same partition carries this common receipt. A valid cell also retains its own ledger fingerprint. Even the four flat CASH ledgers have distinct bindings. The upstream replay checks the master tape and account window. An S28 input receipt by itself cannot establish source coverage.
3. Keep invalid, unavailable and withheld rows. They have no quantitative result. Retain eligible flat accounts and actual losses. For every blocked pair keep both account records and apply S28 status precedence. No base estimate, development observation, replacement control or shortened calendar can fill a missing slot.
4. The [CL/V03](../../comlucro/VERIFICATION.md) and [JEA/V06](../../jeafx/VERIFICATION.md) tests use **separate negative fixtures**. Development at adverse cost includes a CL-A loss, a spread skip for CL-B, an outage for CL-C, an idle C00 and no C03 adapter. C03 has results in the other three panels. Its four adverse development JeaFx pairs remain unavailable. Further checks reject swapped dates, foreign input digests, missing or repeated rows, wrong pair classifications and a false net difference.

The inventory checks reconciled, in-process evidence. Trust in the strategy implementation, input authorization and execution clock comes from the corresponding upstream checks. These artificial views support software verification only.
