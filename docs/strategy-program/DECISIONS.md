# Decisions, trade-offs and risks

[Program](README.md) · [Gates](GATES.md) · [Change record](RECORDS.md) · [Joint experiment](EVALUATION.md)

## Direction and proposed defaults

The owner requested all 23 proposals, eight entry families, comparison against existing strategies and a pause on all earlier work. The [parking decision](PARKED.md) applies now. The engineering and research choices below are recommendations for review before the affected work. A planning document cannot establish an experimental result or grant data access.

| ID | Proposed choice | Rationale and cost |
| --- | --- | --- |
| D01 | One release plan with eight family sections and 23 separately accepted modules | Shared evidence, simple audits and fewer duplicated engines. A shared defect has wider impact, so require independent small reference calculations |
| D02 | Build the common foundation and JEA-A, CASH and C00 first | Exposes a complete return-to-zone, execution, accounting and baseline comparison before branching. Gives no preference in performance analysis |
| D03 | EURUSD only for funded risk. GBPUSD is a synchronized input only for ICT-H | Preserves the study definitions. Lack of a peer can prevent a complete study |
| D04 | Preserve native signal, geometry and management policy. Introduce a versioned common account for comparisons | Fair gross-to-net attribution requires new runs. Preserve source versions and isolate the first difference from native behavior |
| D05 | Use a pre-financing UTC risk-day reference for all common accounts, documented as an ICT change | Financing reduces available daily room. Earlier proposals disagree. Test both reference conventions before releasing this adaptation |
| D06 | Retain 12 core controls, seven matches and an explicit decision on ten optional parked accounts | Tests incremental choices while preserving the intended baseline. No dependency on restarting legacy work |
| D07 | Preserve five earlier study counts as synthetic contracts, then test 57 jointly on one validation panel | Controls cross-educator selection within the declared questions. Some meaningful but sparse differences may stay inconclusive |
| D08 | Keep one independently funded account per cell, separate raw opportunities and no combined portfolio | Measures opportunity cost and overlapping risk without assuming simultaneous trades share capital. A deployable allocation is a different experiment |
| D09 | Test software on invented observations before any historical work | Delays feedback on empirical frequency. Prevents hindsight from settling ambiguous rules and leaves a useful verified simulator if data are unavailable |

## Interpretations to resolve explicitly at G0

**Daily reference.** [ComLucro](../comlucro/EXECUTION.md), [JeaFx](../jeafx/EXECUTION.md), [Inter Equity](../inter-equity/EXECUTION.md) and [Mayne](../trader-mayne/EXECUTION.md) reference equity before financing. [ICT](../ict/EXECUTION.md) uses the post-financing mark. With a USD 10,000 prior mark and a USD 10 charge, a later USD 9,895 mark breaches 99% of 10,000 but stays above 99% of 9,990. Check the two latch states, the cancellation of unfilled risk and restart. Use an invented overnight comparator. ICT's ordinary time exit should usually leave it flat. Tag the harmonized rule separately. Never overwrite historical returns.

**Tie fixture.** An old parent becomes invalid on the same incoming quote that could activate a waiting attempt. First expire time cutoffs and honor an already resting executable obligation under every version. Then compare the priority of a newly published parent invalidation with an attempt that has yet to activate. Use the publication order in [engineering](ENGINEERING.md). Check a previously active fill survives, a CL/JEA pending activation sees its newly invalid parent, and an IE/TM/ICT existing attempt uses only previously available context before new bar publication. Test only collisions reachable for each rule. A newly learned confirmation always waits for fresh evidence. A slot released on a quote cannot be reused on it. Escalate any contrary chapter-specific rule before coding.

**Shared vocabulary.** A gap confirmed before the break and one awaiting the next candle require different reference times. A minimum reward multiple, a partial target and an exit are different instructions. A depth test at a sweep does not set the order price. Do not normalize the ComLucro buy spread, IE inner-break test, Mayne opening exception or ICT peer deadline away. Require a counterexample for every claimed equivalence.

**Historical comparison.** Earlier native assumptions can differ on clock, margin, cost floors, valuation and settlement. The common results get new strategy-version IDs. Freeze which features must be identical, which are adapted, and which discrepancies disqualify the row. Score simultaneous references on the new tape. A statement about the original run needs the original study's evidence.

## Unresolved decisions with deadlines

| By | Owner | Required decision or evidence | If missing |
| --- | --- | --- | --- |
| Start of S01 | Research lead | Commission implementation and assign owners, capacity and a reviewer | Leave at plan |
| G0 | Research lead and verifier | Sign off source precedence, treatment of ties, exact thresholds, unit conventions, common account, original contrasts and versions | Block implementation of affected logic until resolved |
| G1 | Engineering and verifier | Fix checkpoint, exact arithmetic, deadlines, deterministic serialization and test environment | No family integration |
| S26 | Comparator owner | Admit provisionally or exclude each optional control on metadata and synthetic parity | Show pending or unavailable without reviving earlier projects |
| G4 | Analyst and verifier | Pin statistical environment, minimum evidence, descriptive buckets, reporting precision, simulation budgets and access tests | Stay synthetic |
| Before first permissible development observation | Data steward and research lead | Prove rights and independent clock evidence. Freeze paired instruments, coverage tolerances, exposure audit, exact partitions, settlement, longer history if needed, cost assumptions and protocol | No historical reads. Use the [data route](DATA.md) only within authorized scope |
| GC | Research lead | Decide whether the fixed development exercise can answer useful questions despite sparse opportunities | Keep full roster, document low power or close as infeasible |
| GV | Owner, reviewer and custodian | Verify untouched holdout custody, one-use release, metadata, resources, disclosure and retention permissions | Do not open validation |
| After GF | Owner | Consider whether any independent replication deserves a separate plan | Archive results. No operational transition |

## Risk register

| Risk and early warning | Prevention and containment | Responsible role |
| --- | --- | --- |
| Prior work restarts through a dependency or imported local edit | Pin definitions, verify path-scoped diffs and reject a mutable reference. Preserve all parked files in place | Research lead |
| One subtly incorrect bar or pivot affects many rules | Prefix tests, independent reconstruction, isolate the earliest changed fact and invalidate every dependent trace | Engineering |
| A surviving entry uses late or missing evidence | Reject unsupported source/receipt order and gap coverage. Quarantine dependent states rather than imputing prices | Data steward |
| Controls look unfairly weak after adaptation | Compare native and adapted traces at first divergence. Exclude unresolvable rows and withhold affected claims | Verifier |
| Sparse weekly or peer opportunities make a test unstable | Assess precision prospectively. Retain unavailable slots. Do not extend after seeing results | Analyst |
| Many trials create a convincing accidental leader | Predeclare the joint family, all variants, failure history and holdout access. A new claim requires fresh evidence | Research lead |
| Insufficient compute, journal corruption or duplicate execution | Stress rehearsal and fail-safe stop. No ad hoc rerun of exposed validation | Engineering |
| A chart or report exposes a restricted date or identifier | Restrict reads before decoding, quarantine output, record exposure and notify the responsible custodian. Reclassify affected evidence | Data steward |
| New costs or restrictions undermine an apparent advantage | Reconcile assumptions against the qualified source and report what fails. Unknown support limits the claim | Analyst |

## Change control

Record affected rules, clocks, test IDs, old and proposed behavior, earliest differing event, impacted participants and prior exposure. A pure presentation correction needs a checked no-change reconciliation. A changed rule, admission, cost, source, horizon, hypothesis or estimator needs a new version, an explicit trial-budget decision and renewed affected gates before access. No silent exclusions. A shared-engine change invalidates downstream acceptance until equivalence is shown. Retain superseded results and the reason for every correction.

If a study stops, record what is still valid, what is spent and the smallest next permitted step. Never reinterpret a negative, blocked or incomplete result as evidence of an edge.
