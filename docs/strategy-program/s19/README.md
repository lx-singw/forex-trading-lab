# P23-S19 · ICT-D Judas Swing

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked evidence](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 19 · 19 of 36 sprints**

## What changed

ICT-D now runs from the prior New York daily reference through the Asian range, first midnight bid, two ordered breaches, recovery, delayed market entry, immediate protection and settlement. The [worked decision](CONTRACT.md#worked-decision) follows the evidence one delivery at a time.

- **Order matters even within one candle.** With the same open, high, low and close, moving the low breach ahead of the high removed the purchase. A wrong first breach consumes the opportunity. The sale reverses the order.
- **The first New York midnight bid sets the recovery threshold.** A closing bid of 1390 qualified with an opening bid of 1389 and failed at 1390. The [recovery tests](CONTRACT.md#breach-order-and-midnight-recovery) also require the close to stay inside the far edge and every subsequent bid to remain in that interval until entry.
- **The far edge plays different roles.** In the [paired example](CONTRACT.md#disagreement-with-tm-e), both policies saw [1300, 1600]. A first bid above 1600 satisfied ICT-D's first step and spent TM-E's purchase target. Moving the low breach first allowed TM-E alone to enter. Both outcomes held in mirrored sales during a US and UK daylight offset mismatch.
- **The original daily objective survives.** The [base purchase](CONTRACT.md#accounting-and-recovery) entered at 1402, with stop 1259 and target 2000. Protection and prices include costs. The last eligible millisecond must clear the delay. Publication at 05:00 New York is too late.

## Reproduce the checks

Run from the repository root on the reviewed Ubuntu environment with CPython 3.12.3, SQLite 3.45.1 and the S06 pinned time zones.

```bash
sha256sum --strict --check docs/strategy-program/s19/S19.sha256
python3 -I -B docs/strategy-program/s19/verify.py
```

The [14-file manifest](S19.sha256) has SHA-256 `175f6ee1558816cb83f0567d95343fd796a644bf6b49c681ad12a9789c2572a0`. The verifier checks earlier releases, pinned ICT chapters, allowed module dependencies and each assigned S04 variant against the passing tests. The [comparison command and six digests](CONTRACT.md#reproduce-the-comparison) reproduce the worked paths.

| Suite | Tests | Coverage |
| --- | ---: | --- |
| [Chart](../../../tests/program23/test_s19_chart.py) | 12 | D01–D06, publication, time uncertainty and both directions |
| [Accounts](../../../tests/program23/test_s19_accounts.py) | 8 | D07, base and adverse costs, 2R, gaps, deadlines and unresolved exit |
| [Timing](../../../tests/program23/test_s19_timing.py) | 7 | D08, original target, 05:00, partition cutoff, future quotes and holidays |
| [TM-E contrast](../../../tests/program23/test_s19_contrast.py) | 4 | Identical funded inputs, two orderings, offset changes and mismatches |
| [Restart](../../../tests/program23/test_s19_replay.py) | 3 | Five interruption points, duplicates, changed inputs and sealed replay |
| **Total** | **34** | **8 cases, 17 variants** |

## Handoff

F5 is complete on invented inputs. Five of eight families and 15 of 23 candidates now have synthetic implementations. This sprint assumes an exact midnight update unless a synthetic lag bound is explicitly supplied. No historical bound has been qualified. The [data gate](../s03/README.md) remains closed. These examples provide no estimate of performance. Trading remains unavailable and [previous work stays parked](../PARKED.md).

Next is [Sprint 20](../ROADMAP.md#phase-3--complete-the-eight-families), the first part of F6. Test ICT-A, ICT-H and A0 against one raid with timely, absent, late and contradictory peer evidence. Preserve separate signals and account decisions.
