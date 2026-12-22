# S28 · Building a study from invented ledgers

[Sprint receipt](README.md) · [Evaluation protocol](../EVALUATION.md) · [Study](../../../src/forex_demo_lab/program23/study.py) · [Report generator](../../../src/forex_demo_lab/program23/reporting.py) · [Example](../../../src/forex_demo_lab/program23/illustration.py)

## Inputs and trust boundary

The S28 reference runs offline. It consumes immutable, already priced examples and returns immutable results. It never calls a strategy, account service or market reader. The labels `development` and `validation` distinguish arithmetic roles in an invented exercise. Both consume zero historical cells. No claims can be released by this program.

1. Declare exactly one partition and a `Calendar`. Use UTC day numbers since 1970-01-01. Supported days must be nonempty, unique and increasing. Declare weekday gaps explicitly as closures. Unlisted interior weekends are closed. An included weekend needs a mark. A year counts as full only when the declared envelope covers January 1 through December 31. Include endpoint closures explicitly when those dates are closed. Declaring coverage does not establish its quality.
2. Supply a tuple of [ledgers](OUTCOMES.md) keyed by policy and cost. Different partition labels, duplicate keys, unknown costs and policies outside [S27](../s27/accounts.csv) fail the batch. Every present ledger must reconcile on the exact same dates. A malformed account produces a reason and no usable amounts. No shorter intersection, forward fill or inferred idle day repairs a gap.
3. `build` materializes base and adverse panels, cost changes, question statuses, three inference runs for the invented validation exercise, and 23 policy screens. The [ten S26 decisions](../s26/coverage.csv) remain withheld. A supplied conditional ledger fails the batch. Missing core adapters remain unavailable. No base or development row replaces a missing adverse observation.
4. Pass the returned `Report` to `machine` for UTF-8 JSON or `html` for offline HTML. Both functions are pure. The HTML contains the SHA-256 of the exact JSON. The local [preview command](preview.py) can write only the built-in example to a new ignored directory. No historical mode or arbitrary input path exists.

The reference relies on declared opportunities, timestamps, fees, price effects, marks and outages. Parent records need both initial gross R and planned cash risk. Account reconciliation checks what can be inferred from those records. It cannot discover omitted events, establish the quality of chart evidence, reconstruct a strategy's choices or qualify a market calendar. S29 owns the end-to-end connection to two artificial partitions.

## Account and pair inventory

All comparisons use the same 42 core IDs, ten withheld labels and two cost profiles. [Signed rows](CONTRASTS.md) store the earlier member of the [dispatch order](../../../src/forex_demo_lab/program23/panel.py) on the left. Candidates precede matches, followed by incumbents and the withheld labels. S27's written registry lists incumbents before matches. The verifier checks the order within each role. This makes the descriptive matrix independent of the order in which the ledgers arrive. The opposite cell exchanges the operands and negates the signed difference. It contributes no additional trial.

| Unordered slots per cost | Count | Interpretation |
| --- | ---: | --- |
| Candidate with candidate | 253 | 34 same-family and 219 cross-family. The educator view splits the same 253 into 50 and 203 |
| Candidate with incumbent | 276 | CASH, adapted C00, eight alternatives and two voting controls |
| Candidate with matched variant | 161 | All seven matches for all 23 candidates, regardless of named test |
| Other core pairs | 171 | Remaining combinations of 19 matched and incumbent rows |
| Candidate with withheld label | 230 | Reserved for traceability |
| Other withheld pairs | 235 | 190 with noncandidate core rows and 45 within the ten |
| **All unique slots** | **1,326** | 861 core plus 465 withheld, including all 529 requested core pairs |

A pair is complete only when both accounts are valid. Status display gives priority to withheld, then invalid, then unavailable. Both cell records remain visible. Each group contains the actual member IDs, range and median of complete net amounts, positive count, drawdown count and count meeting trade floors. The overlap summaries distinguish planned, available and defined denominators, medians, unique shared origins and campaign IDs. An across-group pair touches two groups. Count it only once in the global inventory. Singletons have no within-group median.

The [directed registration](../s01/questions.csv) is separate. For example, descriptive JEA-A minus JEA-B can be −2.5 bp per day when the test of JEA-B against JEA-A is +2.5. Align by question ID. The report lists questions in registration order, while each statistical run returns records sorted by ID. Only the rank field specifies the order used for Holm.

## Statistical and evidence decisions

[Inference](INFERENCE.md) works on the adverse exercise with the complete daily grid. Zero-trade accounts can enter a varying difference. Identical paths and different constant paths have zero variance of the difference. They retain the observable mean and lack an interval or tail count. Invalid and missing comparisons also lack a mean. They share the bookkeeping probability one with constant differences. No extra hypotheses, subgroup corrections or resampling of parents enter this family.

Use the 20-day block as primary. Compare 5 and 60 days with identical seed and date order. Report counts of dates active and nonzero, signed annual and quarterly contributions, agreement of corrected decisions and whether every block gives a positive, corrected rejection. Near-empty evidence, regime changes and dependence extending beyond the block design need human assessment. A passing mechanical check does not certify stability or power.

The [screens](../EVALUATION.md#6-decision-for-each-policy) keep common readiness, each candidate claim and each incremental claim distinct.

- Incomplete core evidence, a descriptive partition, fewer than two full years or fewer than 400 marks prevent a positive classification. Four hundred marks provide 20 expected primary blocks.
- For each cost require at least 100 closed parents and 20 per complete year, positive net and event drawdown at most 10%. On adverse results require positive net after removal of the top winning trade. Test both CASH and adapted C00, with positive adjusted decisions at all three block lengths as a conservative stability check.
- Keep the eleven additional claims separate. Check the directed result and both opponent samples. Differing opportunities and economic materiality always require review. No code infers a filter benefit from a favorable account difference.
- Mechanical outcomes are `inconclusive` or `requires-independent-review`. The example cannot reach a performance conclusion, rank a winner, select a deployment or unlock data.

## Reading the files

| Record | Contents |
| --- | --- |
| Root | Invented-only scope, zero historical cells, qualification flag, units, funding, family size, run digests and report |
| `report.calendar` | Partition, ordered day numbers and explicit closures. Time fields with the `_ms` suffix use UTC milliseconds or durations |
| `report.panels` | Profiles with cells, unordered pairs and groups. Valid cells contain their digest and reconciled outcome. A withheld cell has no outcome |
| `report.sensitivity` | First recorded cost divergence, adverse minus base in USD and a three-way sign-change check including zero |
| `report.questions` | Reason, activity, nonzero count, block agreement and signed contributions by year and quarter |
| `report.runs` | Seed, generator, block, length, draw count, index digest and all 57 effects, tails, marginal intervals and corrected results |
| `report.screens` | Failed candidate checks, extra opponent, incremental limitations and disposition |

Integer counts use JSON numbers. Exact fractions use integer strings or `n/d`. Some supplied exact cash fields may already be integers. Ratios are unit fractions. Correlations are decimal strings rounded to 12 places. Null means undefined or unavailable in the relevant context. Read the adjoining status or reason. The HTML rounds numeric displays, keeps the unrounded decisions and links to the full JSON. Its filter affects the pair table alone. No external scripts, remote fonts or network access are required.

The input receipt binds the version, rule revision, S27 manifest, calendar, ordered cell status, reason, valid ledger digest and question register. Two rejected payloads with the same reason share a status receipt. Rejected contents are excluded. Each run digest binds that input receipt to its complete statistical run. [The release manifest](S28.sha256) binds source, documentation, obligations and tests separately. The [report tests](../../../tests/program23/test_s28_reporting.py) pin both generated byte streams. A report object is a trusted in-process result. Structural checks and digests support reproducibility and cannot authenticate an arbitrary external payload.
