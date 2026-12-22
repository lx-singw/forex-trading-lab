# GD · Calendar and capacity rehearsal

[Gate GD](../s31/GD.md) · [Synthetic check](capacity.py) · [Resource baseline](../s29/CAPACITY.md) · [Recording services](RECORDINGS.md)

**22 December 2026 · A12 remains blocked.** These probes use invented calendar labels and in-memory quotes. They establish hard limits in the reviewed program. They measure no historical activity, execution performance or validation coverage. No application limits were changed.

## Reproduction

Run at the repository root under the [S31 environment](../s31/README.md). The probe checks S05 and S06 source bindings, uses their pinned civil clock and takes no arguments.

```sh
python3 -I -B docs/strategy-program/gd/capacity.py
```

| Probe | Accepted boundary | Rejected case |
| --- | --- | --- |
| [Grid session count](../../../src/forex_demo_lab/program23/grids.py) | 1,024 ordinary daily sessions | Session 1,025 raises `invalid-calendar` |
| Elapsed span | Two invented 24-hour H1 sessions spanning exactly 1,500 days including the gap | Spanning 1,501 days raises `calendar-limit`. The separate civil date limit also applies |
| Intraday grid | 28 full sessions plus 128 aligned five-minute intervals, yielding 8,192 buckets | One additional aligned interval raises `grid-limit`. This check sums whole widths by continuous period. Partial buckets have separate treatment |
| [Shared sequencer](../../../src/forex_demo_lab/program23/sequence.py) | 4,096 unique alternating deliveries, 2,048 per symbol | Delivery 4,097 raises `event-budget`. The sequencer halts with its previous count intact |

Even an ideal 120-week preload at five full sessions per week requires 600 sessions and 172,800 M5 intervals. Budget 840 days for 120 seven-day weeks plus at least 1,095 calendar days for development. Even counting only the 833 days from the first to the last Sunday opening, the combined period exceeds the limit. A single reviewed grid cannot span that design. Short weeks, longer lookbacks, visit history and tails can increase requirements. The event budget is shared by both symbols and also counts new proof and clock messages.

## What a delayed Sunday opening changes

The [calendar](../s06/CONTRACT.md) uses the previous civil day's 17:00 New York opening. The probe moves only the scheduled Sunday opening of a five-session week. An actual first quote arriving late in an otherwise open session is a different coverage question.

| Scheduled Sunday open in New York | D1, W1 and TM_W1, each tested alone | M5 buckets missing from the initial hour | First H1 bucket |
| --- | --- | ---: | --- |
| 17:00 | Accepted | 0 | Whole |
| 17:05 | `invalid-venue-day` | 1 | Partial, excluded |
| 17:30 | `invalid-venue-day` | 6 | Partial, excluded |

An intraday grid that builds under fewer frames cannot establish full account coverage. Keep the [TM-A opening rule](../s18/CONTRACT.md#weekly-opening-exception) fixed. Never extend the first hour, invent flat quotes, conceal a scheduled break or shift funded dates to bypass the discrepancy. Require dated session specifications and an explicit decision on compatibility. A changed rule or calendar convention needs a new reviewed revision.

## Planning arithmetic only

Assume 120 plus 157 ideal five-day weeks, 24 hours per session and both instruments continuously updating. The 157 weeks approximate a three-year workload. No dates are allocated. Each symbol has 119,664,000 modeled open seconds. Assume an illustrative fixed 64-byte packed record. For a deliberately simple unshared replay, count 84 primary development cells plus two direct peer consumers, each visiting every applicable update including preload.

| Updates per second per instrument | Combined quote records | Quote-only bytes | Cell visits |
| ---: | ---: | ---: | ---: |
| 1 | 239,328,000 | 15,316,992,000 | 10,291,104,000 |
| 10 | 2,393,280,000 | 153,169,920,000 | 102,911,040,000 |

Actual storage, throughput and peak memory remain unknown. These examples omit raw originals, clocks, finality, indexes, checkpoints, scratch space, derived streams, independent reconstruction and reports. The [S29 probes](../s29/CAPACITY.md) ended at 123 deliveries. The [journal](../../../src/forex_demo_lab/program23/journal.py) caps each encoded record at 8 MiB and each file at 128 MiB. Extrapolating small-run speed or journal cost linearly would be unreliable.

## Required engineering before a historical release

1. Obtain the permitted provider envelope for file layout, per-channel bursts, revisions and maximum recovery backlog. Freeze explicit limits and reserve for disk, memory, throughput, recovery and output under the proposed scope.
2. Rehearse bounded partitions on longer invented inputs. Persist the original event identity, sequence, joint watermark and digest, partial bars, prior visits, calendar, account and settlement state across boundaries. Compare an uninterrupted reference with chunked and interrupted paths, including DST, overlapping retransmissions and late corrections. A fresh sequencer per chunk would silently reset evidence.
3. Require independent agreement on ordered receipts and final states. Fault-test exhaustion, stale revisions, missing history and crash recovery with no truncation or retry into protected spans. Revisit affected simulation, integration, reproduction and admission gates before any release.
