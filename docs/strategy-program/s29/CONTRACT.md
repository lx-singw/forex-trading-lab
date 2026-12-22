# S29 · Two artificial partitions end to end

[Sprint record](README.md) · [Scope and input generator](../../../src/forex_demo_lab/program23/rehearsal.py) · [S27 integration](../s27/CONTRACT.md) · [S28 study](../s28/CONTRACT.md) · [Release requirements](../GATES.md)

## Scope

The comparison uses the 23 candidates, seven matched policies and twelve reference accounts from [G3](../s27/G3.md). The [ten conditional labels](../s26/coverage.csv) remain withheld. All 42 core accounts start flat with USD 10,000 for each of two costs in each of two artificial partitions. Every policy runs its chart and private funded simulator, including the separate observation stream used by ICT-H. No state, balances, open positions or claims transfer across partitions, layouts, accounts or profiles.

The words development and validation are **roles in a synthetic software test**. Neither role authorizes access to a file or an external account. No installed terminal, credentials, historical input, candidate selection or performance reporting on market observations is involved. This exercise spends zero historical trials. The [S03 restrictions](../s03/README.md) remain in force.

## Dates, construction and warmup

| Property | Development | Validation |
| --- | --- | --- |
| Artificial New York sessions | 23 ending February 4, 2000 | 23 ending March 10, 2000 |
| Funded UTC start | February 4 at 20:00 | March 9 at 23:00 |
| Exclusive UTC cutoff | February 4 at 22:00 | March 10 at 22:00 |
| Last commitment and start of liquidation | 1 second before cutoff | 1 second before cutoff |
| Scored UTC dates | 10991 | 11025 and 11026 |
| EURUSD deliveries on the full tape | 3,965 | 4,082 |
| EURUSD deliveries in the funded suffix | 31 | 304 |
| Separate GBPUSD deliveries per H account | 605 | 626 |
| S09 path digest | `c2ce995ef181e6f9c80c7dd922c73dd3e050b629ed386d756fb3abc4672de494` | `79fbb08829b4e5145621cf044795a7f3c39288d9e7f7dfd0ae318e67d0d0ecdb` |

Development reproduces the [G3 fixture](../../../tests/program23/g3_common.py) exactly. Both ordered 42-result digests must match the prior acceptance record. Validation uses a later independent calendar and a different price tail. Both use an invented H1 pattern with 20 closes one point below 111000 followed by one close 40 points above it. The first funded bid is 111068 and the spread is ten points. The first path jumps 400 points higher. The second stays at the opening level until UTC midnight, then moves down 30 points and stays there. The last eligible quote is at liquidation. The final watermark supplies coverage proof only.

| View | Policies per profile | Development sessions / deliveries | Validation sessions / deliveries |
| --- | ---: | ---: | ---: |
| Full | 6 | 23 / 3,965 | 23 / 4,082 |
| Whole venue weeks | 2 | 20 / 3,677 | 20 / 3,794 |
| Hourly and shorter | 22 | 9 / 2,621 | 10 / 2,834 |
| ICT | 12 | 2 / 605 | 2 / 626 |
| Primary account deliveries per cost | 42 | 96,066 | 101,940 |

Each view is an unbroken suffix. Only sequence and order are renumbered locally. Add the cell's offset to recover its master ordinal. All accounts see every funded EURUSD observation in identical order. The H peer path uses its own clock and never funds a second position.

### First failure and correction

The initial validation attempt extended the hourly incumbents' history but left CL-C and JEA-C on nine sessions. Their detector checks require 201 closed H1 bars at funding. A 23-hour funded suffix left only 193. The serial worker failed. Isolated diagnostics reproduced `insufficient-cl-history` and `insufficient-slow-history`. The other five initial workers were stopped. That batch yielded no accepted panel or report.

The corrected input gives the entire 22-policy view ten sessions with M5 coverage. A declared synthetic early close at 09:00 New York on February 28 removes eight pre-funding hours. This leaves **209 complete H1 bars** and keeps the master below the 4,096-delivery ceiling. The funded window, required history floor, cost rules and strategy implementations stay fixed. All workers start fresh. The [window check](../../../tests/program23/test_s29_rehearsal.py) verifies both the 193-bar counterexample and the corrected 209-bar view. The output records the revised master receipt.

This uses the prior bounded warmup convention. It exercises actual detector histories without implementing a continuous 120-week study or establishing historical eligibility. The early close is an invented calendar event. S27's separate [history checks](../../../src/forex_demo_lab/program23/history.py) still govern the longer prerequisites.

## Deterministic execution

The [supervisor](dispatch.py) schedules six isolated processes. For each partition one process executes all 84 cells serially in S27 dispatch order, base followed by adverse. Two other processes execute disjoint subsets of those 84 keys. One takes even zero-based positions and the other odd positions. Both reverse their assigned order. The experiment compares **independent serial and parallel executions**. It never shards a policy's history, splits a position between workers or advances one policy from another's state.

1. [Admission](../../../src/forex_demo_lab/program23/rehearsal.py) verifies a frozen request including its version, prerequisite, mode, purpose, partition, clock, source digest, layout, cell order and output class. Reject unknown or changed fields before constructing the tape. Verify exact source identity, bounds, completeness and peer inventory before replay.
2. The [sealed worker](worker.py) invokes the frozen S27 lane. Each paid or idle account must have a complete replay, a flat finish, no incident and exact settlement. An independent [event ledger](../../../tests/program23/g3_ledger.py) checks the ordered receipts, exposure and balances. [Conversion](SETTLED.md) reconstructs S28 marks and parents from execution events.
3. [Transfer](../../../src/forex_demo_lab/program23/shards.py) uses typed JSON values for the ledger. Only the enumerated immutable ledger types are decoded. Verify the worker request, record count, order, digest, unique keys, master tape, local offsets and fingerprints. Reconstruct the original typed S27 closing result and check its digest. Reconcile every indexed entry, stop, change in size, fee, charge and final balance. A missing or rejected worker stops release.
4. [Reduction](../../../src/forex_demo_lab/program23/batch.py) collects shards in odd-then-even order and restores the frozen register order. Each layout independently rebuilds a report. Require byte-identical ordered account evidence, result digests, machine reports and HTML. Compare the actual bootstrap index digests as part of those reports. All causal, monetary and deterministic report comparisons use exact equality.
5. Build the [three design views](MATRIX.md). Require full core coverage, explicitly retained conditional slots, and unchanged directed hypotheses. Generate the [audit package](export.py) only after both partitions close. The [publication guard](ACCESS.md) writes a completion record only after checking every file.

### Clocks and evidence

S28's stand-alone examples use whole UTC dates. S29 supplies known funded start and cutoff times. The report recomputes pair exposure on exactly two hours or 23 hours, clips any unresolved underwater interval to the cutoff and uses the original account's event-level drawdown duration. The denominator for daily inference remains the ordered UTC date list. Partial dates stay visible. Neither an overnight position nor two partial exits creates an additional independent trade.

The [paired reference](../s28/INFERENCE.md) applies only to the validation role under adverse costs. The full set of 57 questions stays in Holm at 5%. Common resampling uses 50,000 vectors each at mean lengths 20, 5 and 60. A complete account with no trades remains distinct from missing evidence. A constant difference remains untestable. Two scored dates cannot support an economic or stability conclusion.

## Local audit package

All paths below are relative to `reports/p23-s29/`. Generated output is ignored by Git. The [expected file index](expected.sha256) binds only the thirteen repeatable payloads. Runtime diagnostics and the final marker are separate.

| File | Purpose |
| --- | --- |
| `index.html` | Offline overview, both reports and audit links |
| `manifest.json` | Scope, input windows, controls, names, source and outcome bindings, shared bootstrap receipts and limits |
| `development.html` and `validation.html` | Independent account, risk, pair and screen tables. Each links to the corresponding JSON |
| `development.json` and `validation.json` | Exact S28 reports with S29 funded intervals |
| `development-observations.json` and `validation-observations.json` | Complete tagged S09 encoding of the invented path, including session schedule and peer stream |
| `development-accounts.jsonl` and `validation-accounts.jsonl` | One row per policy and cost in canonical order. Includes the full transferred ledger and compact posting index |
| `cells.csv` | 208 rows joining each policy, profile and partition to status, ledger, account result and source fingerprints |
| `daily.csv` | 252 rows with prior equity, daily change, final equity and ledger fingerprint for each core cell and scored date |
| `matrix.json` | Combined, ComLucro and JeaFx views including every requested pair |
| `resources.json` | Runtime, CPU, per-worker memory peaks, size measurements and independent checkpoint probes |
| `COMPLETE.sha256` | Sorted digests of all fourteen payloads, including the variable diagnostics |

The compact event index highlights funding changes, decisions, vetoes, protection, accounting boundaries and executions. It does not preserve every chart abstention. To examine every original receipt on a single path, use [retrace.py](retrace.py). For example, this prints the invented validation C00 base account as JSON Lines.

```sh
python3 -I -B docs/strategy-program/s29/retrace.py validation C00 base
```

The first line should match its row in `validation-accounts.jsonl`. Subsequent lines contain the full local S27 receipts in order. To recover an event, join its local sequence plus offset to the primary tape, or use the supplied master order on the posting index. The full result digest also covers strategy-specific evidence such as native control reconciliation or the H peer outcome. A different account cannot supply missing evidence.

A worker interruption invalidates the batch. Restart the synthetic rehearsal from the beginning. There is no import of partial files, automatic retry, continuation into the other partition or reuse of an incomplete report. The [capacity probes](CAPACITY.md) separately verify durable S09 recovery. They do not checkpoint the complete multi-worker batch. The [S30 gate](../GATES.md) still requires an independent clean rebuild and blind recovery exercise.
