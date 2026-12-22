# Phase 4 · Sprint 29 · Two artificial partitions

[Program](../README.md) · [Plan](../ROADMAP.md#phase-4--controls-comparison-and-independent-acceptance) · [Rehearsal contract](CONTRACT.md) · [Ledger conversion](SETTLED.md) · [Matrix](MATRIX.md) · [Access](ACCESS.md) · [Capacity](CAPACITY.md)

**22 December 2026 · S29 complete.** All 168 core cells settled. Serial replay and reversed shards produced identical account records, execution traces, balances, study results and offline reports. The two development panels also matched the frozen [G3 results](../s27/G3.md). **G4 remains open.** All inputs were invented. No historical trial, ranking, account access or trade authorization followed from this exercise.

## What the reports show

Open `reports/p23-s29/index.html` locally. The two labels describe software test roles. Each cell starts flat with USD 10,000. Costs apply to independent runs of each account. Every panel retains ten [withheld references](../s26/coverage.csv) in addition to its 42 settled core accounts.

| Partition | Cost | UTC marks | Settled | Traded | Idle | Closed trades | Paid financing |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | Base | 1 | 42 | 10 | 32 | 10 | 0 |
| Development | Adverse | 1 | 42 | 10 | 32 | 10 | 0 |
| Validation | Base | 2 | 42 | 11 | 31 | 11 | 10 |
| Validation | Adverse | 2 | 42 | 11 | 31 | 11 | 10 |

**No candidate traded on either path.** The seven matched policies and CASH also remained idle. Separate [S27 activation tests](../s27/PREFIX.md) exercise those educator policies on other inputs. Their results stay separate.

- On the development path the eight hourly controls other than C03, plus UNANIMOUS and AGREE2, bought once each. Each closed with +42.46 USD at base cost and +39.90 USD under adverse cost.
- On the later path the same ten controls bought before UTC midnight. For each, base changes of −4.62 and −7.26 USD sum to −11.88 USD, including 0.66 USD financing. Adverse changes of −6.30 and −7.56 USD sum to −13.86 USD, including 1.26 USD financing. The two marks describe one parent position. C03 sold after midnight and closed at −5.04 USD base and −6.60 USD adverse.
- The [57 questions](../s01/questions.csv) stay in one Holm family. Development is descriptive. On adverse validation, 34 differences were constant and untestable. The 23 candidate differences against C00 all passed the numerical rejection threshold at each block length because C00 lost money while every candidate was idle. **Every candidate assessment is inconclusive.** Two partial UTC dates and no candidate trades cannot establish an advantage.

The [combined inventory](MATRIX.md) retains 168 core and 40 withheld slots. Of 3,036 requested differences, 2,116 reconcile and 920 involve withheld references. Each wider panel has 861 complete and 465 withheld unordered pairs. The original ComLucro and JeaFx views preserve their 60 and 64 core slots using the same records.

## What changed during the run

The first validation attempt exposed a [warmup error](CONTRACT.md#first-failure-and-correction). CL-C and JEA-C had 193 closed hourly bars against a requirement of 201. The first batch stopped without accepted output. Extending that whole view from nine sessions to ten and specifying a synthetic early close gave 209 bars within the 4,096-delivery limit. The funded period, detector rules and costs stayed fixed. All six processes ran again from the beginning.

For diagnosis, the trusted supervisor launched the same six [capture calls](dispatch.py) concurrently and kept the worker responses temporarily in a private ignored directory. The four reversed subsets established a preliminary audit index. The two detail pages then gained explicit sprint and partition labels, navigation and a validation warning. A comparison confirmed that all eleven other file hashes were unchanged. The [final reducer](run.py) checked both layouts against each other and the [final index](expected.sha256) before publication. The temporary copies were verified and removed. Final review removed a trailing blank line from each of two Python files. Both compiled identically and the S29 verifier passed again. The standard command keeps responses in memory. A failed batch must be restarted from the beginning.

## Capacity under concurrent testing

The [replay workers](worker.py) ran concurrently with offline regressions. Serial describes the order inside one partition's reference process. The numbers do not measure the speedup of an isolated machine.

| Measurement | Observation |
| --- | ---: |
| Six workers, elapsed | 1,616.17 s |
| Two layouts reconciled and exports built | 80.81 s |
| Combined elapsed | 28 min 17 s |
| Same workload with 25% extra time | 35 min 21 s |
| Worker CPU, summed | 2,844.72 s |
| Primary deliveries per second during replay | 490 |
| Largest individual worker peak RSS | 151.17 MiB |
| Sum of worker peaks | 786.05 MiB |
| Thirteen repeatable files | 14,469,058 bytes |
| Complete publication including diagnostics and marker | 14,488,436 bytes |

Each layout processed 396,012 EURUSD and 2,462 separate H peer deliveries. The repeat brings these totals to 792,024 and 4,924. Each validation report used 50,000 shared draws at each of three block lengths. Both builds reproduced the same draw receipts. Summed memory peaks can occur at different times and include shared pages. They exclude the parent.

The rehearsal limits are 7,200 seconds for replay and reduction, 768 MiB of address space and 3,600 CPU seconds per worker, and 128 MiB for publication with 32 MiB reserved. The estimate with time headroom and the observed package fit. The clock excludes setup, diagnostic inspection, the separate recovery probes, final disk synchronization and the regression suite.

Four [checkpoint probes](CAPACITY.md) also recovered open positions, finished flat and agreed with direct replay. The repeat stored in `resources.json` gave the same tips and sealed sizes, 176,128 to 786,432 bytes. Midpoint recovery took 0.18 to 3.41 seconds on those paths. The four measured journal intervals took 69.14 seconds in total. Timings vary with load.

The full batch runs in memory. Reserving the S09 limit of 128 MiB per journal would allow up to 21 GiB of journal contents for 168 cells, or 42 GiB for two layouts, before rollback files, filesystem overhead and exports. Those amounts are ceilings for a hypothetical durable run. No full-batch recovery or historical capacity has been established. A historical estimate needs an admitted delivery envelope and measurements over that horizon.

## Verification and limitations

- All 41 S29 tests and the 28 prior sprint verifiers passed. The [assignment index](coverage.csv) covers CL/V03, JEA/V06 and ICT/V08 across 11 variants. The [cumulative check](verify.py) finds 347 of the 356 registered cases and 1,029 of 1,062 variants due through S29.
- Negative tests include changed dates and roles, aliases, attempted previews, prohibited file and network operations, synthetic secrets, unauthorized imports, duplicate and missing shards, interrupted workers, altered money or reports, storage failure, corrupted bytes and lost locks. Seven invalid command-line requests also failed without producing output on stdout. The [worker restrictions](ACCESS.md) assume a trusted interpreter, supervisor, operating system and reviewed code. They cannot guarantee isolation from hostile native code.
- A separate standard-library check read the published bytes without importing the implementation. It reconciled 168 account records to the tapes, posting totals, ledger digests and 252 daily changes, checked the three comparison views, repeated the 171 Holm decisions from the exported probabilities, and verified the page links and JSON hashes. A fresh trace for validation C00 base returned 2,834 event receipts. Its first line matched the exported account including the newline, with SHA-256 `118e1d84c015ec0f6d56b2799857b7b9376926c292882e88c7e11d4f3c8a4ccf`.
- The [audit package](CONTRACT.md#local-audit-package) stays in ignored local storage. The 13 canonical files exclude runtime diagnostics. `COMPLETE.sha256` covers all 14 payloads including `resources.json`. An existing destination blocks publication. The publisher checks the private destination, exclusive creation, synchronization, readback and marker. No signature or external custody is claimed.

## Reproduction

Use the reviewed Linux environment with CPython 3.12.3, SQLite 3.45.1 and the local Git objects for inherited checks. Run from the repository root.

```sh
sha256sum --strict --check docs/strategy-program/s29/S29.sha256
python3 -I -B docs/strategy-program/s29/verify.py
python3 -I -B docs/strategy-program/s29/run.py
```

The last command runs the checkpoint probes, six fresh replay workers and the full reduction in memory. To publish while reproducing, use `run.py --publish` in place of `run.py` in that command, with an existing owner-controlled `reports` parent and no `reports/p23-s29` destination. To check an existing publication and inspect one complete account, run

```sh
(cd reports/p23-s29 && sha256sum --strict --check COMPLETE.sha256 &&
 sha256sum --strict --check ../../docs/strategy-program/s29/expected.sha256)
python3 -I -B docs/strategy-program/s29/retrace.py validation C00 base
```

| Receipt | SHA-256 |
| --- | --- |
| [S29 manifest, 25 files](S29.sha256) | `20f7feb8f4e7cd5b4b58e298a4ebec523e4355239b1854cd21d7fc8bcf76f523` |
| [Index of 13 repeatable files](expected.sha256) | `c1b718788955e0adbcc4077757ff2898d19c6071678cf4064e220586433e1ae2` |
| Ordered names and content hashes, encoded as compact JSON | `12c60e4ad33becd8c634b4d8c20d5c7b902789bc9e1a64faf868827d91e3e64b` |

**Next is Phase 4, S30.** Nine study cases and 33 variants remain. Independent clean reproduction, a blind rerun, recovery and the [G4 decision](../GATES.md) are still required. Keep [earlier work parked](../PARKED.md) and [historical access closed](../DATA.md).
