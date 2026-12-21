# P23-S04 · Synthetic scenarios, expected ledgers and traceability

[Program](../README.md) · [Phase 1](../ROADMAP.md#phase-1--common-simulation-foundations) · [G0 definitions](../s02/README.md) · [Phase 0 closeout](../s03/README.md) · [Gate criteria](../GATES.md)

**21 December 2026 · Sprint 04 complete · 4 of 36 sprints · G1 pending**

We now have an independent answer key for the first simulator tests. **50 synthetic scenarios** contain 142 expected steps. All **356 original cases** have a source fingerprint, an owner scope, named checks and a future test or audit assignment. The deliberate one-cent error failed at the correct event and field. No simulator or strategy has passed acceptance. The [historical block](../s03/ELIGIBILITY.md) and [parking decision](../PARKED.md) remain in effect.

## Start with a concrete example

Two invented ComLucro tapes have the same open, high, low and close on both quote sides. The high comes before the buy fills on the first tape. It comes after the fill on the second tape, allowing half the position to exit at the first target. Starting from USD 10,000, the expected ending balances are **9,976.90** and **10,008.80**. A simulator that produces identical results for these two tapes has lost the ordering information.

| Evidence | Contents |
| --- | --- |
| [Worked ledger and scenario guide](WITNESSES.md) | Exact event sequence, volume, fees, marks, pause and remaining liabilities |
| [Timing tapes](../../../tests/program23/timing.py) | 28 scenarios and 64 ordered steps covering identity, clocks, cutoff ties, priority, pivots and the ICT peer |
| [Accounting tapes](../../../tests/program23/ledgers.py) | 22 paths and 78 hand-posted rows across all five collections, including base and adverse costs |
| [Independent checks](../../../tests/program23/harness.py) | Reconstruct cash and liquidation value from supplied fills. Compare every action and field and identify the first disagreement |
| [Entry index](entries.csv) and [shared index](shared.csv) | 166 policy-specific cases and 190 shared chart, execution and study cases |
| [Source join](../../../tests/program23/catalogue.py) | Recover exact source paths and lines from the S01 inventory and pinned Phase 0 snapshot |
| [Scenario tests](../../../tests/program23/test_witnesses.py) and [catalogue tests](../../../tests/program23/test_catalogue.py) | Independent calculations, native and common study sizes, boundary checks and deliberate faults |

## Traceability

| Collection | Chart and clock | Entry | Execution | Study | Cases | Named checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [ComLucro](../../comlucro/VERIFICATION.md) | 12 | 12 | 13 | 7 | 44 | 181 |
| [JeaFx](../../jeafx/VERIFICATION.md) | 12 | 24 | 16 | 8 | 60 | 236 |
| [Inter Equity](../../inter-equity/VERIFICATION.md) | 12 | 26 | 18 | 8 | 64 | 167 |
| [Trader Mayne](../../trader-mayne/VERIFICATION.md) | 12 | 40 | 18 | 10 | 80 | 210 |
| [ICT](../../ict/VERIFICATION.md) | 12 | 64 | 20 | 12 | 108 | 268 |
| **Total** | **60** | **166** | **85** | **45** | **356** | **1,062** |

The 339 test assignments and 17 audit assignments are **planned work**. The scenario links concern fragments of 55 source cases. Additional sizing, pause, rollover and study examples bring the total with some illustrative evidence to 68. All 356 remain open for acceptance. Several labels require multiple assertions, mirrored sides or more than one account. The smaller surrounding examples, walkthroughs, unnumbered prose and [additional integration checks](../STRATEGIES.md) remain binding.

### How to follow a case

1. Use the collection and local ID together. `CL/E01` is an execution case. `TM/E01` and `ICT/E01` belong to different entry policies. Each `sha256` covers the exact UTF-8 source row without its line ending. The complete verification files also match the [S01 pins](../s01/sources.sha256) at [d6d4bf0](https://github.com/lx-singw/forex-trading-lab/tree/d6d4bf079d09c5cd5fb6b92ff8a28d1b13123a87).
2. `kind` distinguishes entry, chart, execution and study. For entries, `scope` identifies the primary policy. `topic` is the family. Other affected policies and matched controls remain explicit in the named variants or [control register](../s01/controls.csv). Shared rows use a pipe-separated scope or a collection wildcard covering applicable rules and controls. For example, `ICT/X19` concerns overnight comparators. An ICT candidate cannot inherit that permission.
3. Shared checks use 43 topics, 38 spanning more than one collection. Keep the original case IDs when reusing machinery. Similar labels can have different prices or deadlines. `CL/S04` first exercises newest-gap selection in S14 and needs the M5 branch in S21 as well.
4. `sprint` assigns the first test or audit. Use the [roadmap](../ROADMAP.md) to identify its lead. For this revision, number each `variants` item from 01 in listed order. For example, `CL/E05/03` is the reversed order of observations with identical OHLC. Preserve this reference when linking a future result to its input, expected output, observed trace, first difference and reviewer. Version any change to an expectation.
5. Keep each applicable account, cost, direction and clock branch visible. The [H08 decision](../s02/H08.md) separates an injected occupied slot, parity with identical state and reachable two-day divergence. The injected branch cannot count toward returns. The original standalone plans retain 60, 64, 64, 76 and 96 primary cells respectively. The common budget stays 168 core, 40 conditional and 57 directed questions.

## Reproduce the checks

Run from the repository root with Python 3.11 or later and local Git history. Only the two named test modules are loaded by the [verifier](verify.py). No installation, market files, network, terminal or legacy engine is required.

```sh
python3 -I -B docs/strategy-program/s04/verify.py
python3 -I -B docs/strategy-program/s04/verify.py --case CL/E05
python3 -I -B docs/strategy-program/s04/verify.py --case ICT/H08
```

The [manifest](S04.sha256) pins the two registers, worked guide, runner and seven test files. SHA-256 of the manifest is `675c10e0d5db61bff277b59e7582297f458c49b3da3043b84819caa7a9347ef4`. Use the introducing commit as the receipt revision. A mismatch requires review before replacing any expectation.

**Result on Python 3.12.3** — 21 tests passed, none skipped. Altering final cash in `both-capped` by one cent was rejected by the ordered comparison and by the separate arithmetic reconstruction.

```text
Deliberate error rejected: both-capped step 3 cash: expected 10058.63, got 10058.64
```

Other failures include a changed intermediate fee with an unchanged final balance, missing protection, reversed exit-side evidence, lost financing, an incorrect daily reference, a cleared pause, premature pivot confirmation, missing or duplicated events, changed source identity, an invalid assignment and a removed variant. A source count alone cannot pass the join.

## Review and handoff

- **Q · Codex verification lead** authored the expected accounting records and comparison harness. Separate Codex reviewers prepared the entry and shared mappings, cross-checked each other's work and authored the timing witnesses. An independent calculation using rational arithmetic reconciled the 78 postings. Review widened the spread in the Mayne jump to test the intended condition and included CL-C in the gap-selection scope. The numerical answers and G0 definitions were unchanged.
- **Scope** is the new S04 folder, isolated test package, program links and handoffs. The 14 modified and six untracked paths inherited from earlier work are excluded. The starting aggregate SHA-256 was `5a721aed07bc6743125d594d1157306262ad9c55e0e9b9f617e4f4a6c362f683`. Verify the same protected bytes and remote revision after the scoped push.
- **S05 is next.** Implement the offline input boundary, event identities, sequencer, watermarks, fingerprints and run modes. Start with the cursor and readiness fixtures. Reject unauthorized routes before any payload access. Keep the oracle outside production imports and never regenerate expected balances from the simulator.
- **Capacity review.** Keep S05 as one input increment. S06 and S07 can then address clocks and funding separately. The 1,062 labels are a lower bound on assertion work. No engine throughput exists yet. Reassess at S11 after the first synthetic comparison. G1 still requires S09 recovery and replay evidence. No data qualification, empirical comparison or trading work was initiated.
