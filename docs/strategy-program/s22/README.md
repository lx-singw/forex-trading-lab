# P23-S22 · TM-B and Mayne B50

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked evidence](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 22 · 22 of 36 sprints**

## The sweep selects the setup and the breaker sets the price

[TM-B](../../trader-mayne/strategies/B.md) requires the M15 sweep extreme to retrace 61.8% through 78.6% of the H4 impulse. [Mayne B50](../../trader-mayne/BENCHMARKS.md) retains the half-range and block tests while omitting that narrow band. Both require a later closing reversal and use the same frozen M15 breaker edge. B50 is a matched control.

On the invented 1000–2000 impulse, the sweep reached 1290, or **71%**, while the order rested at 1460, or **54%**. [Independent changes](CONTRACT.md#independent-variations) separated location from execution.

- Moving the sweep from 1214 to 1213 excluded only TM-B. B50 still proposed 1460.
- Holding the sweep at 1290 and moving the pivot high to 1470 moved both orders to 1470.
- A sweep of 1382 met the numerical boundary but missed the block ending at 1380.

## Comparison with TM-D

The [same H4 return](CONTRACT.md#one-h4-origin-and-two-clocks) led to different orders. Below are the worked purchase and its reflected sale. Prices are EURUSD points above 1.10000. Each account has USD 10,000 and its own exposure limit.

| Account | Buy limit | Sale limit | Basis |
| --- | ---: | ---: | --- |
| TM-B | 1460 | 1540 | M15 breaker after the qualifying sweep |
| TM-B50 | 1460 | 1540 | Same breaker with the broader location rule |
| TM-D | 1420 | 1580 | Midpoint of a confirmed M5 gap |

On a shallow return only the breaker purchases filled. A different path left only D eligible. On the [gap through protection](CONTRACT.md#execution-and-recovery), the same quote stopped B and D at 1198. B lost USD 34.97 and D lost USD 38.93 because D carried more volume. Both exceeded the planned stop loss.

The [two-origin example](CONTRACT.md#the-depth-filter-and-later-capacity) shows why signal inclusion and fills must be checked separately. B50 entered a Wednesday setup that B excluded. Both qualified on Friday, but only B had a free slot. The replay preserved the prior position, its stop and financing.

## Verification

Use the reviewed Ubuntu environment with CPython 3.12.3, SQLite 3.45.1 and the S06 pinned time zones. Run from the repository root.

```bash
sha256sum --strict --check docs/strategy-program/s22/S22.sha256
python3 -I -B docs/strategy-program/s22/verify.py
```

The [15-file manifest](S22.sha256) has SHA-256 `5020e3ecfbbf5b5b83ab7f423c7bb0661a086cb891be1429b57d60359e2cfab0`. The verifier checks the S21 release chain, pinned Mayne source chapters and simulator dependencies. It checks all [assigned variants](coverage.csv) against the passing test IDs. See the [comparison command and seven input digests](CONTRACT.md#reproduce-the-comparison).

| Suite | Tests | What it checks |
| --- | ---: | --- |
| [Chart](../../../tests/program23/test_s22_chart.py) | 12 | B01–B08, sweep and pivot independence, exact boundaries and proof delays |
| [Execution](../../../tests/program23/test_s22_execution.py) | 9 | X04, X11, X13, cost profiles, stops, room, expiry, rejection and settlement |
| [Capacity](../../../tests/program23/test_s22_capacity.py) | 3 | V05, raw inclusion, two independent positions across accounts and daily reconciliation |
| [Paired accounts](../../../tests/program23/test_s22_pair.py) | 5 | Common origin, walkthrough, mirrored sale, shallow return and input checks |
| [Origin variations](../../../tests/program23/test_s22_origins.py) | 4 | Either signal alone, rejected parent and delayed shared proof |
| [Recovery](../../../tests/program23/test_s22_replay.py) | 3 | Restart, duplicates, triple debit, journal binding and stale tips |
| **Total** | **36** | **12 cases, 30 variants** |

## Handoff

All five F6 candidates now have synthetic implementations. The program has completed six of eight entry families and 20 of 23 candidates. JEA-C, ICT-E and TM-C remain. G3 integration is pending and the [historical data gate](../s03/README.md) stays closed. The scenarios provide no estimate of profitability. Market access and automated trading remain disabled. [All previous work stays parked](../PARKED.md).

Next is [Sprint 23](../ROADMAP.md#phase-3--complete-the-eight-families). Implement JEA-C and ICT-E. Check M10 slowing and the New York box independently, then compare the far boundary across ICT-E, ICT-D and TM-E.
