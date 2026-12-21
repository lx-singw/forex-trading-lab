# Durable recovery for invented simulations

[Sprint 09](README.md) · [Gate G1](G1.md) · [Execution rules](../s08/CONTRACT.md) · [Funding rules](../s07/CONTRACT.md) · [Input boundary](../s05/CONTRACT.md)

## What survives an interruption

The [checkpoint controller](../../../src/forex_demo_lab/program23/checkpoint.py) gives one S08 simulator a private [SQLite journal](../../../src/forex_demo_lab/program23/journal.py). Each committed delivery is a checkpoint. Recovery rebuilds the exact state by replaying only that committed prefix into a new simulator. The caller retains the original trusted plan, ordered invented inputs and, when available, a separate receipt. Recovery never constructs Python objects from stored bytes.

| Point of failure | What the next writer must see |
| --- | --- |
| During a quote, including after a fill or between two exits | The prior committed state. Reapply the whole delivery with its original identity, price and clock |
| After writing a row or moving the head, before database commit | SQLite rolls back the unfinished transaction. Neither half can advance the cursor alone |
| After commit, before the caller sees a result | The full new delivery. Start with the next instruction. Exact redelivery has no financial effect |
| During an invalid delivery | A reproducible failure at the next instruction, or its already committed fault. Keep the last reconciled account and stop |
| At a missed liquidation deadline | The open quantity, stop, margin, charges, incident and unknown equity remain visible. Later prices cannot settle that partition |
| During or after sealing | Either an unsealed, fully delivered prefix eligible for the same checks, or the verified seal. Sealing again has no effect |

A journal receipt identifies the committed history. A caller reporting externally would have to keep a separate publication cursor. The offline harness has no such side effect. Reading `results` after recovery returns the **whole** accepted history.

## Reproduce a recovery

From the repository root in the reviewed Ubuntu environment, the following example uses the [seven-delivery fixture](../../../tests/program23/test_s09_integrity.py). It uses a private, disposable directory and calls no external service.

```bash
python3 -I -B - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path[:0] = ["src", "tests"]
from forex_demo_lab.program23.checkpoint import Checkpoint
from program23.test_s09_integrity import settled

plan, tape = settled()
with TemporaryDirectory(dir="/tmp") as root:
    args = (Path(root), plan, tape)
    with Checkpoint.create(*args) as run:
        run.advance(3)
        assert (run.state.held, run.state.stop) == (22, 110979)
        tip = run.digest
    with Checkpoint.resume(*args, expected_tip=tip) as run:
        assert run.cursor == 3
        run.advance(4)
        run.seal()
        print(run.sealed, run.state.cash, run.digest)
PY
```

The exact cash fraction is `501221/50` USD. The [G1 receipt](G1.md) gives the independently reproduced digest.

## Binding and replay

1. **Fix the cell.** A typed `Plan` binds policy, base or adverse costs, calendar and its knowledge time, grid frames, holidays, coverage rule and partition cutoffs. The header binds `P23-S09/invented/v1`, the G0 and S08 release manifests, the plan, delivery count, ordered input digest and initial state. The release verifier checks S04–S08 and the parent package before running the suite.
2. **Separate storage from observation.** A `Delivery` includes the exact quote, clock or watermark, ordered signal tuple, two vetoes, available funds and coverage. Copy and validate before use. The full tape digest detects a changed source, including a changed suffix. Only one instruction reaches S08 at a time. The simulator and S05 prefix digest never see the storage digest or future prices. Different suffixes can change journal identities while the same observable prefix stays identical.
3. **Check the transition.** Require chart and book agreement, one occupied slot at most, exact quantity and cash conservation, commissions, boundary debits and gross proceeds. Match public actions and fills to posted quantities. Require protection immediately after entry, even on a same-quote loss, and keep the residual stop. Detect changes in the previous state before permitting another delivery.
4. **Write and acknowledge.** Encode the ordinal, prior record digest, instruction, ordered result and before/after state digests. Commit the new row and matching head together. Advance the public cursor only after commit returns. A duplicate instruction consumes one tape position and returns `None`. The original simulation cursor, marks, bookings and deadlines stay unchanged.
5. **Reopen under lock.** Verify the schema, physical length, integrity, head, contiguous ordinals and optional independent receipt. Regenerate each record from the trusted inputs and compare its complete bytes before accepting the next one. Reject the first mismatch. Never skip a damaged row, truncate to the last apparently good balance or silently create another account.
6. **Seal separately.** Require all instructions delivered, proven chart completion, no open slot or incident, and a successful S08 terminal check. Recheck the persisted prefix against the accepted digests inside the sealing transaction. An early request cannot skip the suffix. An exhausted tape without finality cannot become a completed simulation.

The [encoder](../../../src/forex_demo_lab/program23/evidence.py) uses compact ASCII JSON, explicit types, sorted maps and sets, integer points, integer times and exact fractional numerators and denominators. SHA-256 covers the canonical bytes. State includes both event cursors and their seen keys, watermark and deadline positions, calendar definition, forming and published histories, quotes used for delayed touches, spent origins, active ticket and visit status, protection, size, fees, margin, cash components, carry cursor, reference, latch, drawdown and liabilities. Separate strategy detectors do not yet exist. Future stateful consumers must join the same recovery proof before release.

## Storage and failure limits

- The lower-level fixture harness accepts at most 4,096 deliveries, including repeats. A record is limited to 8 MiB and the SQLite database to 128 MiB. Allow additional scratch space for SQLite rollback. An exhausted budget halts the handle. The default S05 command and its nine-unique-event demonstration have no new options.
- Use a dedicated, private, user-owned directory under `/tmp` on the reviewed Linux filesystem. The harness holds a nonblocking directory lock, checks process and file identity and rejects unreviewed files, symlinks, shared permissions and changed writer versions. SQLite uses a rollback journal, explicit immediate transactions and `synchronous=EXTRA`. Keep the same directory after a process failure. Only the test harness disposes of its own temporary fixtures after inspection.
- On an uncertain write acknowledgement discard the handle and resume. If the last commit might have succeeded, its new digest may differ from the last acknowledged tip. `expected_tip` requires exact equality. Use a separately retained **current** receipt to detect replacement by an older internally valid journal. Without that independent reference the chain proves internal consistency only.
- Do not edit damaged evidence. Preserve it privately for diagnosis and reject the result. A schema or rule change requires a reviewed new revision. There is no migration, automatic fallback or historical reader.
- The tests exercise abrupt process death, failed writes, a real database page limit and corruption. Power loss, malicious same-user changes, reboot retention of temporary storage, concurrent worker equivalence and large historical runs are outside this proof. Rebuilding the prefix and hashing growing histories favors small reproducible fixtures. Cost can grow quadratically with tape length. Reserve capacity and qualify performance before any larger use.
