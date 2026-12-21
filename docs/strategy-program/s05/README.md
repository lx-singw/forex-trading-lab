# P23-S05 · Immutable inputs and event sequencing

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-1--common-simulation-foundations) · [Input contract](CONTRACT.md) · [S04 witnesses](../s04/README.md) · [Gate register](../GATES.md)

**21 December 2026 · Sprint 05 complete · 5 of 36 sprints · G1 pending**

A replay can now establish the exact order of invented observations and the evidence available after each delivery. **41 isolated S05 tests passed.** The two assigned source cases, JeaFx X03 and ICT X16, matched their independent cursor expectations. Their later strategy integration and the common simulator gate remain open.

## What ran

The [built-in paired example](CONTRACT.md#paired-example) delivered ten messages. The sequencer retained nine distinct events and ignored one exact replay. At 3,000 ms the scheduler deadline was due, but only GBPUSD had proved completeness to that boundary. EURUSD's proof arrived at 3,002 ms. Only then could the pair certify receipt of every update with source time strictly earlier than 3,000 ms.

| Component | What to inspect |
| --- | --- |
| [Input records](../../../src/forex_demo_lab/program23/events.py) | Frozen quotes, clocks, watermarks, event identities, exact integer fields, side updates and bounded readiness |
| [Sequencer](../../../src/forex_demo_lab/program23/sequence.py) | Contiguous per-stream and local cursors, due instants, accepted prefix, feed-specific and joint finality, terminal faults |
| [Fingerprints](../../../src/forex_demo_lab/program23/fingerprints.py) | Canonical, versioned encoding for observation content and delivered inputs |
| [Run controller](../../../src/forex_demo_lab/program23/runs.py) | Six named modes. Only the built-in invented run can load its fixture. Paths and arbitrary input providers have no admission route |
| [Command](../../../src/forex_demo_lab/program23/__main__.py) | A separate, receipt-only demonstration. Existing lab commands and settings are unchanged |

## Reproduce the checks

From the repository root in Ubuntu with Python 3.11 or later, run the following. The [verifier](verify.py) checks the reviewed files and imports only the named tests and supporting modules. The second command prints one JSON receipt.

```sh
python3 -I -B docs/strategy-program/s05/verify.py
PYTHONPATH=src python3 -B -m forex_demo_lab.program23 invented
```

The [S05 manifest](S05.sha256) binds six runtime files, five test files, the contract and verifier. Its SHA-256 is `1a7c119b30fe27a74e729a74a07e88bce5743431ac53f9662cac7fd5a6c62ba7`. The verifier checks the inherited package initializer, the S04 manifest, shared assignments and independent witness modules before importing them. The [demonstration test](../../../tests/program23/test_s05_demo.py) contains the separately verified configuration, input, prefix and receipt digests. The expected run fingerprint is `ebd83c9b5b846a274cd696d02dd0557c37b00de909b79c56d7d8ece7c5bbe7b3`.

## Source acceptance and failure evidence

[JeaFx X03](../../jeafx/VERIFICATION.md) and [ICT X16](../../ict/VERIFICATION.md) use the [S04 shared index](../s04/shared.csv). The [cursor adapter](../../../tests/program23/test_s05_cursor.py) translates the input fields only. It compares the observed event outcomes with [the independent S04 traces](../../../tests/program23/timing.py). Keep all six named checks for G3 and G4 integration.

| S04 check | Invented input | S05 observation |
| --- | --- | --- |
| JEA/X03/01 and ICT/X16/02 | Two distinct updates in the same millisecond | Both retained in the supplied order, even for identical price pairs |
| JEA/X03/02 and ICT/X16/01 | Exact replay in a tape or across chunks | No event, clock advancement, capacity use or fingerprint change |
| JEA/X03/03 | Reuse an identity with a changed price, receipt or tradeability | Conflicting identity halted the cursor at the last accepted prefix |
| JEA/X03/04 | Reverse receipt time or same-stream source order | Halted before accepting the reversal. A later valid update cannot revive the cursor |

Other reviewed failures and invariants include the following.

- [Input tests](../../../tests/program23/test_s05_inputs.py) reject invalid sides, mismatched flags, invalid scalar types, unsupported corrections, revision or clock segment changes, ambiguous deadlines and over-budget messages. Clock-only advances generate no prices.
- [Watermark tests](../../../tests/program23/test_s05_watermarks.py) cover equal and regressing proofs, missing peer coverage, delayed peer updates, uncertainty at the boundary and an update that contradicts already established completeness.
- [Admission tests](../../../tests/program23/test_s05_boundary.py) block every disabled mode, malformed request, unknown key, path alias, injected hook, source substitution and incorrect digest before invoking the loader. Altered, reordered, truncated, extended and mutable tapes fail before sequencing. File, network and process entry points were trapped during these tests.
- [Replay tests](../../../tests/program23/test_s05_demo.py) compare every prefix and split point. A missing final proof cannot become a completed receipt. All 20 possible orderings of two three-message streams produced distinct fingerprints. For each ordering, replaying any of 64 subsets in reverse delivery order left the accepted prefix unchanged.

## Review, scope and handoff

**E · Codex simulation engineering** implemented the isolated package and replay checks. Separate Codex reviewers wrote cursor, watermark and admission tests. Independent verification reconstructed the four receipt digests from the declared fixture, checked deadline positions and reviewed order, fault handling and finality. The 41 S05 tests ran on Python 3.12.3 with no skips. The starting revision was [e6f42ad](https://github.com/lx-singw/forex-trading-lab/tree/e6f42ad9ae07d839f1005d148f9aed77a9330add). The commit introducing this receipt identifies the reviewed S05 release.

**Boundaries.** This is an in-memory, single-writer synthetic implementation. The command accepts one reviewed tape. The lower-level cursor has a 4,096-event ceiling and no external reader. Durable checkpoint recovery, operational isolation, trading and historical replay are outside this release. No market observations, performance outputs or account integrations were used. Preserve the [S03 data decision](../s03/README.md) and [all parked work](../PARKED.md). The inherited 14 modified and six untracked paths had starting aggregate SHA-256 `5a721aed07bc6743125d594d1157306262ad9c55e0e9b9f617e4f4a6c362f683`. Verify their bytes and the remote revision after the scoped push.

**Next is S06.** Build causal calendars, bars and pivots. Require calendar end, source evidence and finality. Preserve point-in-time peer availability, handle daylight changes and reject uncertain bucket membership. S07 can independently begin funding from the same S05 contract. Neither sprint started here. G0 remains the only passed gate.
