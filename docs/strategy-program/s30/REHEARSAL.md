# S30 · Reproduction and recovery contract

[Pre-run rules](PROTOCOL.md) · [Clean launcher](reproduce.py) · [Audit reader](review.py) · [Statistical review](INDEPENDENT.md) · [Fault scenarios](FAULTS.md) · [Boundary checks](BOUNDARY.md)

## Scope and sequence

The candidate is the S29 execution tree and an additive S30 verification layer. No changes to the S29 simulator, detectors, control paths, statistical engine, caps or two calendars are permitted. The synthetic terms development and validation retain the [S29 limits](../s29/CONTRACT.md). No credentials, trading terminal, exclusions archive or historical observations are needed.

1. Use two local Git clones with independent object files, no checkout of a moving branch, no remote after preparation, and no untracked or ignored inputs. Verify both the commit and the Git tree before starting. Run under isolated Linux CPython 3.12.3 with the inherited SQLite and civil checks. Each root has its own HOME and TMPDIR, a minimal supplied environment and a private output directory. Older tests that explicitly use `/tmp` still create distinct private directories. The two runs share a host, libraries, CPU and system clock.
2. Launch a full S01–S29 verifier sequence and the six-worker S29 replay in each clone. Use the fixed [worker seal](../s29/ACCESS.md). Withhold cross-run comparisons until both close. In particular, do not use an earlier answer to adjust the second calendar, orders, resampling, worker layout or acceptance checks. An unexpected exit cannot be filled from the other clone.
3. Check all earlier exits, transcript hashes, the six worker exits, replay command receipt and checkout status. Add only the reviewed S30 files and release index by exclusive creation in each tree. Run the S30 verifier in each. Recheck the actual added files, statuses and transcripts. Each case must have the original label, every registered subcase and a named test. The S04 verifier binds the source snapshot. The S29 verifier checks the earlier assignments and the S30 verifier joins [the final nine](coverage.csv). A name match alone cannot replace any sprint's passing verifier.
4. Verify both destinations, completion markers, sizes, links, ownership, modes and exact canonical inventories. Bind the score sheets to the [frozen S29 file index](../s29/expected.sha256). Recalculate from the observations and ledgers in each directory independently. Compare the 13 repeatable files byte for byte and the independently derived records exactly. Measure both diagnostic records separately. A second read detects changes during the review.
5. Record the decision, all limitations, corrections and the specific follow-on scope. Passing the scripts supplies evidence only. It cannot take a gate decision or start a data reader.

The normal [reproduction command](reproduce.py) prepares private disposable clones and prints a final JSON summary. The G4 run used the same steps in stages. A local supervisor prepared both clones and started the pinned S01–S29 verifiers and replay jobs while the independent acceptance checks were being written. The final S30 launcher checked the original transcripts and exit records, added the verification layer, ran both checks and compared the fresh outputs. No saved S29 report from the developer workspace supplies either execution. The previously published example was available during development of the independent checkers. The blind repeat addresses cross-run feedback. It provides no evidence of holdout secrecy or independent market-data custody.

## Independent calculations

The [money review](money.py) accepts the known H1 signal schedule on these two drawings as a premise. It verifies the resulting execution economics without calling the simulator or reading signals from the account results. It does not independently discover every strategy setup. The strategy fixtures, including the [G3 policy checks](../s27/G3.md), remain mandatory.

- The ten long signals occur 100 ms after funding. Validation C03 is the single additional seller, at two hours plus 100 ms after funding. Search the EURUSD stream for the first eligible quote strictly more than 2,000 ms after each signal. Use ask plus two or five points for a purchase and bid less two or five for a sale. Stop distances are 100 and 94 points. A step is 0.01 lot. One point per step is ten mills. Per-side commission is 35 or 50 mills per step. Divide 25,000 mills by stop risk, adverse exit slip and round-trip commission per step and take the integer floor. Check the resulting volume, immediate protection, margin and entry.
- Development rises through twice the risk distance. Cap proceeds at the target. Validation remains short of the objective and exits on the last executable quote at liquidation. Verify no earlier stop on the held path. Mark using the executable close side, exit slip and unpaid commission. At the single Thursday rollover apply 30 or 60 mills per held long step once. Check every supplied valuation, intermediate posting, midnight reference, day mark, peak, maximum drawdown, final balance, fee and carry. Idle accounts must also reconcile.
- Re-encode the exact typed ledger and the S28 numerical result tuples, then check their SHA-256 receipts. Check the panel, execution, account, money, disposition and observation bindings. Reconcile both signs in all three [comparison inventories](../s29/MATRIX.md). The [separate statistical implementation](independent.py) regenerates the sampled dates and inference. Candidate and account order come from the S27 table grouped by candidate, matched and incumbent role. That dispatch order differs from the table's physical group order.

## Active witnesses and recovery

[CL/V07 and JEA/V08](../../../tests/program23/test_s30_repeat.py) supplement the common S29 panels with separate active examples. They never enter the 168-cell comparison.

**CL-A.** Replay the S14 split purchase. A child process commits the first exit, sends the observed journal tip to its parent and exits without unwinding the open SQLite context. Require the specific death code, eleven remaining steps and the unchanged stop. Reject a foreign tip before reopening the correct journal. Redeliver the last quote, require one empty duplicate receipt and close the remaining eleven steps at the stop. Match the independently published S14 seal, the full direct result and every ordered receipt byte after removing only the empty duplicate. Convert the two streams separately and compare exact normalized ledger hashes.

The [worked trace](witness.py) checks every delivery including the empty warmup book. Volumes below count 0.01 lots. All money is in thousandths of a dollar. The floating amounts include unpaid exit fees and two adverse points.

| Time relative to confirmation | Action | Held | Gross change | Commission | Floating | Cash |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| +2,101 ms | Reserve 22 steps | 0 | 0 | 0 | 0 | 10,000,000 |
| +3,000 ms | Buy at 111095 with stop 110999 | 22 | 0 | 770 | −3,630 | 9,999,230 |
| +4,000 ms | Sell 11 at 111287 | 11 | 21,120 | 385 | 20,515 | 10,019,965 |
| +5,000 ms | Sell 11 at 110997 | 0 | −10,780 | 385 | 0 | 10,008,800 |

Deleting protection on the remainder must fail at the first partial even when final cash is unchanged. The [S09 tests](../s09/G1.md) also interrupt commits and recovery at internal steps. A separate [publication test](../../../tests/program23/test_s30_publication.py) times out a real worker, which cannot return an accepted result. Recovery of the S29 batch requires a fresh artificial execution. A journal for one policy cannot resume a multi-process study.

**JEA-B.** Run and reopen the S13 confirmation example under its registered seal. Separately raise a later quote by 50 points while preserving spread, timing and identity. The earlier receipt sequence must stay identical and the affected M15 high must rise exactly 50 points at its original publication time. In another run shift only one later receipt by 1 ms. Even a two-delivery journal prefix must reject the changed full source. Reverse just the four JeaFx candidates in an otherwise complete mandate and require rejection before observation construction.

## Review limits

The protocol tests reproducibility under the reviewed software and host assumptions. Trusted launch, the interpreter and separate code review remain necessary. SHA-256 evidence is reproducible and unkeyed. No externally signed custody, hostile-code sandbox or historical feasibility is claimed. Timing includes concurrent load. The earlier CPU, memory and publication limits apply to each S29 replay independently. No synthetic result can qualify a strategy or change the [data restrictions](../DATA.md).
