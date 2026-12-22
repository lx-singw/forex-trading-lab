# Phase 5 · Sprint 31 · Data admission

[Program](../README.md) · [Gate GD](GD.md) · [Roadmap](../ROADMAP.md#phase-5--qualify-the-study-then-examine-development-only) · [Review manifest](S31.sha256) · [Decision index](GD.sha256)

**22 December 2026 · Review complete, GD blocked.** No P23-specific authorization and eligible source revision with a dated window are on record. There is no approved smaller panel. Validation stayed metadata-only. Phase 5 remains open at GD. Sprint 32 counts cannot begin.

| Review | Decision and evidence |
| --- | --- |
| [Source eligibility](QUALITY.md) | [42 routes](routes.csv), two instruments each, zero admissions. The route count and the 42 core policies are separate inventories |
| [Exposure](EXPOSURE.md) | 17 civil bands per instrument, four purposes each. All 136 uses remain closed. Reconciled 58 publication groups, including 23 without reliable market dates |
| [Paired coverage and history](ACCOUNTS.md) | [208 cells](cells.csv) across two partitions and both costs. 168 blocked and 40 withheld. ICT-H needs its own timely GBPUSD coverage. No common history or settlement horizon qualifies |
| [Quality](proofs.csv) | 12 metadata requirements unresolved. No permitted development observations for seven additional checks. All seven deferred on validation. Actual market quality remains unknown |
| [Custody](CUSTODY.md) | No independently controlled access and durable one-use record established. A new synthetic trial instance demonstrates why the in-memory guard alone is insufficient |
| [Next decision](GD.md#consequences-and-reopening) | A new scoped submission and independent review could reopen GD. Maintain all 57 questions, prior consumption and [parking restrictions](../PARKED.md) |

## Reproduction

Run from the repository root on the same reviewed Linux x86-64 stack as [S30](../s30/README.md), CPython 3.12.3 and SQLite 3.45.1.

```sh
sha256sum --strict -c docs/strategy-program/s31/GD.sha256
sha256sum --strict -c docs/strategy-program/s31/S31.sha256
python3 -I -B docs/strategy-program/s31/verify.py
```

The [verifier](verify.py) takes no arguments. It checks fixed program metadata, the release chain and the 45 mandatory S31 tests. The [decision code](admission.py) has no admission or market reader mode. Standard error carries test diagnostics. Standard output is one deterministic sanitized JSON receipt. A zero exit means the **blocked decision** reproduced. Compare the digest with [GD](GD.md#evidence-bound-to-this-decision). Use a trusted checkout. These local integrity checks do not establish a secure environment for untrusted material.

| Suite | Mandatory tests | Main counterexamples |
| --- | ---: | --- |
| [Account decisions](../../../tests/program23/test_s31_accounts.py) | 12 | Wrong policy, cost, exclusion, history, peer or exit dependency |
| [Exposure](../../../tests/program23/test_s31_exposure.py) | 10 | Missing band, changed use, overlooked preload, end overlap, chronology or insufficient history |
| [Admission and custody](../../../tests/program23/test_s31_gate.py) | 11 | Permission invented or transferred, dropped evidence, release by subset, payload field, retry and reset |
| [Quality and peer clocks](../../../tests/program23/test_s31_quality.py) | 12 | Silent loss, unsupported sides or times, unresolved mark, sequence conflict and missing or late peer |

The separate regression run uses a clean detached copy of the G4 parent with no remote, only the pinned S01–30 verifier commands and their invented fixtures. It checks earlier software behavior. It has no historical qualification function. No funded P23 market path, validation observation, account or broker was accessed.
