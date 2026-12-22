# Phase 4 · Sprint 30 · Synthetic release

[Program](../README.md) · [G4 decision](G4.md) · [Protocol](PROTOCOL.md) · [Reproduction](REHEARSAL.md) · [Acceptance manifest](S30.sha256) · [Decision index](G4.sha256)

**22 December 2026 · Phase 4 complete.** Two fresh executions of the committed S29 software and the full offline verification histories passed. Both reproduced every canonical file and the independent calculations at zero tolerance. All 23 strategy assessments remain inconclusive. No historical trial was spent.

## What this establishes

| Check | Evidence |
| --- | --- |
| Clean reproduction | Two separate Git clones, each with 30 passing verifier exits, 40 S30 tests, six new replay workers and four journal recoveries. The second execution received no feedback from the first |
| Dispatch | 42 core policies × two costs × two invented partitions = 168 cells. Each checkout executed all 168 twice. Canonical account records, event, money, status and report digests agree |
| Complete panel | 126 idle cells, 42 trading cells, 40 explicitly withheld slots. The [ten references](../s26/coverage.csv) remain withheld in both partitions at both costs |
| [Accounting](money.py) | 42 closed positions, 20 financing charges, 6,062 open-position valuations and 252 daily changes per checkout. The review joins each balance to the correct day of the statistical series |
| [Statistical review](INDEPENDENT.md) | All 57 questions at three block lengths, 300,000 sampled indices, 171 results, 46 candidate screens and 22 additional screens recovered independently |
| [Failure injection](FAULTS.md) | All eight required fault scenarios covered. The eight deliberate mutations in scenario 8 produced the expected specific detection. An interrupted worker has no publishable result |
| [Boundaries](BOUNDARY.md) | Unauthorized histories, resubmission, exposure, changed evidence, carried funding, future features and post-validation search failed. Passing a numerical screen granted no trading capability |

**Interpretation.** The two short common paths activated only controls. No candidate or matched policy traded on those paths. All 23 differences against losing C00 were positive in adverse validation for the same reason. The other 34 differences were constant. Neither a mechanical rejection nor a successful replay demonstrates profitability. Separate active and crash examples do not enter the common panel.

## Final case reconciliation

| Source | S30 identifiers | Variants | Evidence |
| --- | --- | ---: | --- |
| ComLucro | V05, V07 | 9 | [Prior access, feature timing and validation seal](BOUNDARY.md), [normalized ledger and every split-position receipt](REHEARSAL.md#active-witnesses-and-recovery) |
| JeaFx | V05, V08 | 9 | Coverage, M10, common clocks, post-seal changes, [candidate order, future M15 change and one shifted receipt](../../../tests/program23/test_s30_repeat.py) |
| Inter Equity | V06 | 3 | [Excluded warmup and opening-state reset](../../../tests/program23/test_s30_boundary.py) |
| Trader Mayne | V04 | 3 | [Protected preload, funding carried across partitions and fresh start](BOUNDARY.md) |
| ICT | V06, V11, V12 | 9 | [Archive-independent exposure, window and sign search, evidence consumption and release review](BOUNDARY.md) |

The [final mapping](coverage.csv) adds nine cases and 33 variants to [S29](../s29/README.md). The [S04 inventory](../s04/README.md) now accounts for **356 cases and 1,062 variants**. Its 166 entry, 60 chart, 85 execution and 45 study cases retain their original identifiers. One test can verify several obligations. The two executions, source views and repeated checks add no new strategy, market trial or independent observation.

## Reproduce

Use the reviewed Linux environment, the full Git history on local `main`, CPython 3.12.3, SQLite 3.45.1 and the [pinned civil files](../s06/CONTRACT.md). Run from the repository root.

```sh
sha256sum --strict --check docs/strategy-program/s30/G4.sha256
sha256sum --strict --check docs/strategy-program/s30/S30.sha256
python3 -I -B docs/strategy-program/s30/verify.py
```

The last command checks prerequisites, the acceptance index, permitted dependencies, all 40 S30 tests and the cumulative mapping. Only the next command launches **both** complete clean suites, both full rehearsals and the independent review. Allow substantially more time than for a single partition.

```sh
python3 -I -B docs/strategy-program/s30/reproduce.py
```

The [launcher](reproduce.py) uses temporary, independent local clones. It prints progress and a final JSON record. Compare the identity and evidence fields to [G4](G4.md). Runtime measures and per-run log hashes vary. An exception retains the private attempt directories for review. Never turn a partially finished attempt into a pass. The local `reports/p23-s30/index.html`, `verification.json` and `jobs.json` summarize the recorded review. They are ignored by Git. The launcher does not overwrite them.

**Next is [Phase 5, S31](../ROADMAP.md#phase-5--qualify-the-study-then-examine-development-only).** Review authorization, exposure, eligibility, paired quality and custody at GD. [Historical study admission](../DATA.md) remains blocked. Keep [all earlier work parked](../PARKED.md).
