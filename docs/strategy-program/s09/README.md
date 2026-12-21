# P23-S09 · Durable checkpoints, crash recovery and replay equivalence

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-1--common-simulation-foundations) · [G1 decision](G1.md) · [Recovery contract and example](CONTRACT.md) · [Test map](coverage.csv) · [Release checker](verify.py)

**21 December 2026 · Sprint 09 complete · Phase 1 closed · G1 passed for invented simulation · 9 of 36 sprints**

The simulator can now resume from its last verified delivery after an abrupt process exit. Across **100 interrupted writers**, every recovery reproduced the correct prefix and the same subsequent event stream as the uninterrupted run. All **78 postings** in the [22 independent ledgers](../s04/WITNESSES.md) matched under all three replay schedules. The two intentional missing-close paths retained their positions and unknown equity. Neither received a completion seal.

The release permits [S10](../ROADMAP.md#phase-2--first-complete-comparison) to implement CASH and frozen C00 on invented inputs. The [S03 data block](../s03/README.md) still applies to all 168 core and 40 conditional cells. No market observations, history, validation, strategy ranking or trading were involved. [Earlier work](../PARKED.md), including Tori and unfinished Sprint 247, remains parked.

## What changed

The new [controller](../../../src/forex_demo_lab/program23/checkpoint.py) wraps the existing [S08 simulator](../s08/CONTRACT.md). A [private SQLite transaction](../../../src/forex_demo_lab/program23/journal.py) records each delivery, its result and the [exact state fingerprints](../../../src/forex_demo_lab/program23/evidence.py) together. Before continuing, a fresh writer reconstructs the prefix from trusted invented inputs and checks every stored byte. This preserves an in-flight order, a spent signal, a partially closed position and its stop, a pending charge or a loss pause.

The [G1 record](G1.md) identifies the reviewer, environment, failure probes and corrections. It includes a seven-delivery example from reservation to liquidation and final chart proof. The test reproduces its sealed digest at every split. A separate receipt is necessary to detect replacement of the entire journal by a valid older copy. The tests cover process interruption on Linux. Power-loss behavior, large-scale throughput, parallel execution and long-term storage remain unqualified.

## Phase 1 closeout

| Sprint | Evidence carried into G1 |
| --- | --- |
| [S04](../s04/README.md) | 50 independent scenarios, 142 expected steps and a traceable register for all 356 original cases |
| [S05](../s05/README.md) | Immutable inputs, identity, sequence, watermarks, deterministic fingerprints and denied run modes |
| [S06](../s06/README.md) | Causal sessions, multiple bar grids, pivot availability and peer timing |
| [S07](../s07/README.md) | Exact balances, risk sizing, margin, fees, reservations, rollover, drawdown and daily pauses |
| [S08](../s08/README.md) | Simulated market and limit execution, immediate protection, partials and forced settlement |
| [S09](G1.md) | Durable recovery, exact replay and refusal of damaged or incomplete evidence |

The [S04 shared register](../s04/shared.csv) assigns 86 source cases and 324 variants to S05–S09. This sprint covers the following 17 cases and 93 variants. A single test can prove several labels. Full policy, comparison and study checks remain assigned to later sprints.

| Source | Cases | Variants |
| --- | --- | ---: |
| [ComLucro](../../comlucro/VERIFICATION.md) | E08, E11–E13 | 25 |
| [JeaFx](../../jeafx/VERIFICATION.md) | X12, X14, X15 | 21 |
| [Inter Equity](../../inter-equity/VERIFICATION.md) | X11, X13, X16, X17 | 18 |
| [Trader Mayne](../../trader-mayne/VERIFICATION.md) | X15, X18 | 12 |
| [ICT](../../ict/VERIFICATION.md) | X17–X20 | 17 |

## Verify the release

From the repository root in the reviewed WSL Ubuntu environment, use the following commands. The tests require local Git objects for the frozen documentation. The checkpoint tests create private temporary directories and terminate only their own test children.

```bash
sha256sum docs/strategy-program/s09/S09.sha256
sha256sum --check docs/strategy-program/s09/S09.sha256
python3 -I -B docs/strategy-program/s09/verify.py
```

The [13-file manifest](S09.sha256) has SHA-256 `81a2d60aae44471a1a3d24d4ef0209da7be058df895a6abecdcd65ab873cb4f4`. It extends the reviewed S08 baseline `4b5d14d17566bb2717fd4687cc4d947fe65e64bd`. The checker verifies pinned dependencies, imports, scenario counts and named test bindings. **260 tests passed, 44 new, zero skipped.** Counts exclude deliberate internal mutations and individual crash probes as separate test methods. No generated journals belong in Git.
