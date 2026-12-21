# S05 input and sequencing contract

[Sprint receipt](README.md) · [Engineering design](../ENGINEERING.md) · [S02 event priority](../s02/PRIORITY.md) · [S04 witnesses](../s04/WITNESSES.md) · [Source package](../../../src/forex_demo_lab/program23/__init__.py)

## Two interfaces

**Run a reviewed fixture.** [Run admission](../../../src/forex_demo_lab/program23/runs.py) accepts exactly one typed manifest for `p23-invented-pair` revision 1. Its configuration binds the P23-G0.1 manifest digest, source, streams, clock segment, deadlines, units, counts, purpose, mode, empty participant and partition lists and receipt-only output. A request cannot nominate a path, supply a loader, choose costs, attach an order hook or add undocumented fields.

| Mode | S05 disposition |
| --- | --- |
| `invented` | Available for the one built-in demonstration |
| `metadata-review` | Disabled in this runtime. The completed S03 desk review remains separate |
| `development-count` | Disabled. No GD admission or count scope |
| `development-performance` | Disabled. No authorized development evidence |
| `sealed-validation` | Disabled. No validation capability, custody mechanism or token |
| `report-only` | Disabled. No historical reports or performance readers |

Validate the exact request type, typed mode, source, integer revision and two digest bindings before loading the fixture. Recheck even a previously valid request. Validate the immutable tape length and complete ordered digest before constructing the cursor. Return a receipt only on the exact accepted count and paired finality. Errors carry stable reasons with no caller-supplied values. The [command](../../../src/forex_demo_lab/program23/__main__.py) accepts just the literal `invented` and never echoes rejected arguments.

**Build a new unit fixture.** [Sequencer](../../../src/forex_demo_lab/program23/sequence.py) accepts one already constructed synthetic record per `push`. This lower-level interface has no reader, path handling, run-mode selection or completion authority. It cannot verify where a caller obtained numbers. Use only invented inputs. A successful prefix gives no right to open files or publish results.

```python
from forex_demo_lab.program23 import Clock, Quote, Sequencer, Watermark

cursor = Sequencer(deadlines_ms=(1000,))
q = Quote(seq=1, order=1, source_ms=990, receipt_ms=995, bid=111100, ask=111110)
assert cursor.push(q).final_before_ms is None
assert cursor.push(q) is None
assert cursor.push(Clock(seq=1, order=2, receipt_ms=1000)).due_ms == (1000,)
proof = Watermark(seq=2, order=3, until_ms=1000, receipt_ms=1004)
assert cursor.push(proof).final_before_ms == 1000
```

## Records and identities

The [record types](../../../src/forex_demo_lab/program23/events.py) are frozen, slotted values. Supported scalar inputs are exact integers, exact booleans and allowlisted symbols. Counters, prices, revision and clock segment are positive. The invented clock uses signed integer milliseconds, bounded to ±(2⁶³ − 1) including error. Time zero is defined by the fixture. Price units are integer points. The built-in EURUSD and GBPUSD grid is 0.00001. Retain each instrument's own levels.

- `EventKey(stream, revision, seq)` identifies an original message inside this source namespace. The scheduler uses `clock` revision 1. A source revision change requires a new scope. Each registered symbol uses one contiguous sequence across quotes and watermarks. The scheduler has a separate sequence. Each starts at 1.
- `order` is the original global delivery position, also contiguous from 1. Equal timestamps can denote distinct updates only with a proven order. Inputs never get sorted by symbol, price or type to resolve a tie.
- Each quote provides both sides and explicit update flags. Require bid ≤ ask and at least one side updated. A first quote must establish both sides. A side marked unchanged must equal its last known value. The synthetic schema permits equal sides. No historical zero-spread policy is inferred. Non-tradeable observations cannot satisfy readiness.
- Require complete coverage, a matching revision and a single clock segment. Unsupported corrections, missing evidence or a clock discontinuity stop the path. The schema does not repair or apply corrections in this release.
- The cursor reconstructs each input from its scalar fields before admission. Remember accepted identities and their complete content digests. An exact old redelivery has no clock, sequence, deadline or digest effect, including after later events. Changed content under the same key halts the path. Compare identity before testing whether a replayed receipt is older than the current one.
- Each accepted step contains just the current observation, original order, deadlines due first, immutable frontiers and the digest through that step. No future index, future deadline list, tape handle, complete input digest or final bar is exposed in a step.

On a rejected push, retain the last accepted evidence, mark the cursor halted and reject further pushes. A constructor error before delivery is a separate input failure. Stop the enclosing run in either case. This single-writer, in-memory cursor retains up to 4,096 unique events and accepts at most 4,096 ordered, distinct deadline instants. It does not evict old identities. The built-in run sets a tighter limit of nine. Durable recovery, concurrency, load qualification and expanded resource budgets remain later work.

## Clock order, deadlines and completeness

Use closed uncertainty bounds `[t − error, t + error]`. The entire source interval must be no later than the earliest receipt. The previous receipt's upper endpoint cannot exceed the next lower endpoint, even across feeds. Apply the same check to successive source times within each symbol. Equality can pass with explicit sequence evidence. A delayed peer is ordered by receipt, never inserted retroactively into another stream.

1. **Scheduled cutoffs** through the earliest credible receipt are due first. If a cutoff lies strictly after the lower bound but at or before the upper bound, reject ambiguous ordering. A `Clock` message can advance due time without fabricating a quote. The caller must apply the [priority contract](../s02/PRIORITY.md) when implementing actions. Simultaneous obligations at the same instant share one cutoff.
2. **Finality** requires a `Watermark` carrying an exclusive `until_ms` no later than the earliest credible receipt. It asserts all source updates earlier than that instant are known on that stream. A subsequent quote must have its entire source interval at or beyond the proof. Repeating a frontier under a new ID is allowed. Moving it backward is a fault. Neither silence, an advancing quote, a clock message nor end-of-input establishes completeness.
3. **Paired history** uses the minimum frontier over registered symbols. Until every symbol supplies evidence the joint frontier is unknown. An advanced stream must obey its own proof even if the other stream lags. A later peer proof cannot change an earlier decision.
4. **Readiness** receives an already calculated cutoff. For the common processing rule that is the latest required availability plus 2,000 ms. Both source and receipt must be strictly later. Equality fails. A bounds overlap that could change eligibility raises `ambiguous-readiness`. This predicate is one prerequisite for a future attempt.
5. **S06 responsibility** includes deciding which half-open bucket owns each earlier observation, testing calendar availability and recording actual publication. A watermark cannot resolve uncertain bucket membership. A quote spanning a bar boundary still needs explicit resolution or rejection. Preserve individual symbol evidence for time-sensitive comparisons such as ICT-H.

## Paired example

All timestamps below are invented milliseconds. The repeated first message retains its original identity and original order. The clock at 1,000 discharges a deadline but does not finalize a bar.

| Accepted order | Record | Receipt | Due first | EURUSD frontier | GBPUSD frontier | Joint frontier |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | EURUSD quote, source 5 | 8 | — | — | — | — |
| 2 | GBPUSD quote, source 5 | 8 | — | — | — | — |
| — | Redelivery of order 1 | 8 | — | — | — | — |
| 3 | Clock | 1000 | 1000 | — | — | — |
| 4 | EURUSD proof | 1003 | — | 1000 | — | — |
| 5 | GBPUSD ask update, source 999 | 1004 | — | 1000 | — | — |
| 6 | GBPUSD proof | 1004 | — | 1000 | 1000 | 1000 |
| 7 | EURUSD quote, source 1000 | 1004 | — | 1000 | 1000 | 1000 |
| 8 | GBPUSD proof | 3000 | 3000 | 1000 | 3000 | 1000 |
| 9 | EURUSD proof | 3002 | — | 3000 | 3000 | 3000 |

The GBPUSD update at order 5 is valid despite the earlier EURUSD proof. The EURUSD observation exactly on the 1,000 boundary belongs to the next interval. At order 8 the pair is still complete only before 1,000. This is why time and finality need distinct records.

## What the fingerprints bind

The [encoding](../../../src/forex_demo_lab/program23/fingerprints.py) uses SHA-256 over compact ASCII JSON arrays `["P23-S05/v1", domain, value]` with sorted object keys, no whitespace and no floats. Use lowercase hexadecimal digests. The schema version and domain distinguish different kinds of evidence.

| Domain | Value |
| --- | --- |
| `config` | The fixed configuration object from the reviewed run definition |
| `event` | Record type name and every named field, including identity, flags, bounds and order |
| `input` | List of delivered event digests, including duplicates |
| `start` | Invented mode, sorted symbols, revision and segment |
| `step` | Previous prefix digest, accepted event digest, due instants and current sorted symbol/frontier pairs. Missing frontiers use JSON null |
| `receipt` | Configuration, input and last prefix digests, accepted count and joint cutoff |

The full input binds the delivered sequence. The prefix represents only what was admitted. Inserting an exact duplicate changes the full input digest while leaving the accepted prefix unchanged. A change to a future quote or future schedule cannot affect any earlier step. These checks establish reproducibility against reviewed bytes. They cannot prove source entitlement, market completeness, process isolation or trading safety.
