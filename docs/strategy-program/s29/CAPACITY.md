# S29 · Checkpoint capacity and recovery

[Resource requirements](../GATES.md#3-continuous-verification-and-execution-limits) · [Checkpoint contract](../s09/CONTRACT.md) · [Bounded probe](capacity.py)

**22 December 2026 · Four invented paths.** A private [S09 journal](../../../src/forex_demo_lab/program23/journal.py) recovered a held position at each split. All four runs finished flat after a forced clock exit. Each sealed journal reopened with the expected tip. Every receipt and the terminal account state matched direct simulation from the beginning.

## What the probe measures

Run the following command from the repository root on the reviewed Linux environment with CPython 3.12.3 and SQLite 3.45.1.

```sh
python3 -I -B docs/strategy-program/s29/capacity.py
```

The diagnostic verifies the S09 manifest and dependencies, then runs each shape sequentially in a fresh Linux child. It accepts no paths or alternative modes. Each child uses a new private temporary directory beneath `/tmp` and releases its journal after the comparisons. No parent holds an open journal during a fork. The command prints a single JSON object only after every check passes. Treat the timing and memory values as run diagnostics and keep them outside deterministic comparisons.

The [execution simulator](../../../src/forex_demo_lab/program23/simulation.py) receives one already eligible IE-A purchase instruction at the session opening under adverse costs. The first quote arrives 2,101 milliseconds later. Once admitted, the position stays open through UTC rollover. The final executable quote coincides with the start of forced liquidation, one second before the endpoint. A final watermark closes the chart. Every path includes an entry, financing, fees and a clock exit. These are direct execution probes with H1 aggregation. They do not run the strategy detectors or supply accounts for the study matrix.

- **Sparse** uses one quote per hour for one 24-hour Tuesday venue session.
- **Dense** uses four quotes per hour spaced 15 minutes apart on the same calendar.
- **Bursty** uses four distinct sequential quotes at the same millisecond in each hour.
- **Long** uses one quote per hour for five consecutive 24-hour venue sessions, including Wednesday.

The names are relative to these bounded probes. Add one liquidation quote to the hourly stream. The clock and final proof add two further deliveries. All source prices, calendars, timing and the fixed signal are invented.

## Observations under concurrent test load

One WSL run, seconds rounded to three decimals. The split column counts committed deliveries with a position still open. The same checkpoint is reopened twice during each run.

| Shape | Quotes | Deliveries | Split | Write s | Deliveries/s | Midpoint recovery s | Sealed reopen s | Wall s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sparse | 25 | 27 | 13 | 1.449 | 18.639 | 0.235 | 0.337 | 2.037 |
| dense | 97 | 99 | 49 | 11.522 | 8.592 | 1.877 | 9.154 | 22.609 |
| bursty | 97 | 99 | 49 | 13.653 | 7.251 | 1.390 | 5.124 | 20.301 |
| long | 121 | 123 | 61 | 17.014 | 7.230 | 4.757 | 12.022 | 34.166 |

Write time adds the create-to-first-close interval and the continuation-to-sealed-close interval. It includes synchronous commits and the seal. Throughput divides deliveries by write time. Reopening includes the SQLite checks, expected-tip check and reconstruction of the committed prefix. Wall time covers creation through the last verified close, including both reopens and copying the final receipts. It excludes fixture construction, the direct comparison and process startup.

| Shape | Child peak RSS KiB | Prefix file bytes | Sealed file bytes | Encoded receipts bytes |
| --- | ---: | ---: | ---: | ---: |
| sparse | 22,800 | 86,016 | 176,128 | 138,360 |
| dense | 25,808 | 286,720 | 573,440 | 479,251 |
| bursty | 25,956 | 286,720 | 573,440 | 479,235 |
| long | 28,212 | 352,256 | 786,432 | 658,188 |

Peak resident memory comes from Linux `wait4` and includes the interpreter, inherited pages, copied results and comparison replay. The prefix and sealed sizes are logical file lengths after closing the SQLite handle. The encoded receipts are the size of the returned result tuple under S09 encoding. They describe a possible export and are not an extra persistent file. Temporary rollback files, filesystem allocation overhead and the separate full rehearsal exports need their own headroom.

## Reproduction boundaries

The command also emits input and result digests. The following tips bind the header, ordered deliveries, committed results and seal.

| Shape | Expected final journal SHA-256 |
| --- | --- |
| sparse | `35009adb1b6673e33942700b371d110afa13f1a6489d74b83d9ecc8ad1a5b479` |
| dense | `86165053bc3e0d311f135d67d3597bfe0bde33fe37a048ec6444ee9a279ee10d` |
| bursty | `09bea75401601f326ea26918fd050c8e8bec8feef9e98b2e5b0a4e512de9ba4e` |
| long | `8952f236f597186147d93adbfc21000fcae4055023eb5d2d9c36a0f5a1337a11` |

The test uses a clean writer close and a fresh handle. The [S09 crash probes](../s09/G1.md) separately exercise interruption inside a transition. The current measurements give one observation under shared load for each shape. Differences in elapsed time cannot isolate the effect of quote spacing. Full-state hashing and replay from the beginning make a constant delivery rate a poor extrapolation to longer histories. The longest fixture has 123 deliveries. The inherited limits remain 4,096 deliveries, 8 MiB per encoded record and 128 MiB per journal. None of those limits establishes feasible operating capacity. A future data run requires a qualified event envelope, measured reserve and a separate release decision.
