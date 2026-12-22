# A06 · One-use reservation rehearsal

[S31 counterexample](../s31/CUSTODY.md) · [Data gate](../s31/GD.md) · [Synthetic check](custody.py)

**22 December 2026 · Local restart defect reproduced and addressed in an isolated fixture. A06 remains blocked for actual custody.** S31 demonstrated that recreating an in-memory trial forgets an earlier use. This separate exercise preserves a reservation across process exits while the same SQLite file remains intact. It changes no existing trial, reader, strategy or gate.

## Reproduce

From the project root on the reviewed Linux CPython 3.12.3 stack, run the following command.

```sh
python3 -I -B docs/strategy-program/gd/custody.py
```

The command accepts no arguments. It returns the same metrics as calling `check()` from a module loaded by `runpy.run_path`. Each call uses two independent temporary directories and five isolated worker processes. The only slot is `invented-only/P23-GD/v1`. The parent sends a single start byte over each private pipe. There is no market file, payload, account, network request or validation access.

| Check | Expected and observed |
| --- | --- |
| Scope | Five invalid inputs leave the initial row ready. Different labels cannot issue another slot |
| Race | Two workers open the same database before either receives the start signal. Exactly one completes the simulated use and the competing worker is denied |
| Fresh process | A third interpreter rejects the spent slot |
| Interrupted reservation | In the second fixture, the worker exits abruptly after committing the reservation. A new interpreter denies a retry. The row remains reserved |

Only the test harness creates a new database. Workers open an existing ledger in read/write mode. A single `BEGIN IMMEDIATE` transaction moves the fixed row from ready to reserved under `synchronous=FULL`. The winner proceeds only after a successful commit. A fresh connection marks the simulated use spent. Both reserved and spent states deny further claims. The interruption probe calls `os._exit` before completion. There is no timeout that frees the slot.

## Limits

Durability here covers a process exit on one host. Both temporary ledgers are intentionally discarded at the end of the check. A new check is a new synthetic experiment. A principal able to delete, replace, edit or restore the database from an older snapshot could bypass this model. No independent authority, backup rollback detection, power failure guarantee, durable denial history, credential separation or controlled reader has been established.

Real custody still requires an independent issuer and exclusive access path, a scope bound to the authorized study and its evidence, an externally protected record detecting rollback and deletion, fail-closed recovery and reconciliation of all attempts. Uncertain access remains quarantined. No release or retry follows from a successful rehearsal.
