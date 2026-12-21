# P23-S08 · Simulated execution and settlement

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-1--common-simulation-foundations) · [Execution contract](CONTRACT.md) · [Variant map](coverage.csv) · [Gate register](../GATES.md)

**21 December 2026 · Sprint 08 complete · 8 of 36 sprints · G1 pending**

The [simulator](../../../src/forex_demo_lab/program23/simulation.py) now selects market entries, resting limit fills, immediate protection, full and partial exits, time-based liquidation and settlement from ordered synthetic observations. **All 78 postings across 22 Sprint 04 paths matched** the independent answer key. All 64 S08 tests passed. The combined S04–S08 suite passed 216 tests without skips.

## The two required demonstrations

**Same candle, different outcome.** Both ComLucro tapes started with the same working buy plan. Their M5 bid open, high, low and close were 1140, 1287, 999 and 1050 points above 1.10000. The ask candles also matched. The chart published the same OHLC values on both paths. The [ordered replay](../../../tests/program23/test_s08_ledgers.py) produced these distinct results on otherwise identical USD 10,000 base accounts.

| S04 tape | Observed sequence | Final cash | Net change |
| --- | --- | ---: | ---: |
| `high-before-fill` | The high occurred before entry. All 22 steps stopped at 997 | 9,976.90 | −23.10 |
| `fill-before-high` | Entry came first. Eleven steps exited at 1287 and the remaining eleven stopped at 997 | 10,008.80 | +8.80 |

The USD 31.90 difference comes from the sequence of quotes. A bar by itself was rejected as an execution input. No assumed path was chosen.

**Gap through the stop.** A resting JeaFx buy met 900 / 915. It filled at its original 1080, immediately received its 979 stop and closed at 898 base or 895 adverse on that observation. The base account ended at USD 9,958.42 and the adverse account at USD 9,959.05. The adverse allocation was one step smaller. The [worked example](CONTRACT.md#reproduce-a-gap-through-a-buy-limit-and-its-stop) includes a final chart proof and a successful terminal check. A stop cannot guarantee a maximum loss.

## What was verified

| Area | Evidence |
| --- | --- |
| [Price and order terms](../../../tests/program23/test_s08_prices.py) | Price sides, one-time spread translation, room inequalities, slippage, split exits and fee reconciliation. The 41 order-capable profiles agree with G0. CASH places no orders. |
| [Decision timing](../../../tests/program23/test_s08_execution.py) | Both clocks strictly past readiness, distinct same-millisecond events, pre-activation misses, 15 versus 16 points, stale quotes, protected crossings, capped overshoots and conflicting redelivery. |
| [Priority and capacity](../../../tests/program23/test_s08_priority.py) | Publication versus attempt priority, a real watermark confirmation, an occupied opening, competing parents, blocked attempts, no replacement after a rejection or same-event release. |
| [Cutoffs](../../../tests/program23/test_s08_cutoffs.py) | Exclusive branch deadlines, IE source clocks, New York and London schedules, regular weekly reopen and uncertainty at boundaries. |
| [Settlement](../../../tests/program23/test_s08_settlement.py) | Stops and targets before a timed exit, first partial then forced residual, earlier entry cutoff, scheduled breaks, no next-partition price, terminal proof and sealing. |
| [Ledger replay](../../../tests/program23/test_s08_ledgers.py) | All 78 nonempty prefixes agreed. The [S04 harness](../../../tests/program23/harness.py) compared complete ordered postings and independently reconstructed the arithmetic. The [S07 reconciliation table](../s07/README.md#reconciliation-by-path) gives the same ending balances and liabilities. |

The S08 replay adapter supplies a previously published signal, its declared window and original event slices. It never supplies entry, exit or cancellation choices to the engine. Twenty paths ended flat. The two deliberate missing-close fixtures retained 0.22 lot in `missing-settlement` and 0.14 lot in `no-clock-exit` with unknown equity. Matching those expectations is a successful test of a blocked settlement. Neither path may be reported as settled.

Review corrected admission during closures, finality extending past a partition, stale source quotes after activation, expiry precedence and a timing ambiguity that could suppress a fully determined stop. The entry cutoff cancels all unfilled work. A separate liquidation start governs remaining exposure. The weekly Mayne exception uses a confirmed regular week and its verified reopening.

## Source coverage

The [coverage file](coverage.csv) binds the ordered labels from the [S04 shared register](../s04/shared.csv) to named methods in `tests/program23/test_s08_<module>.py`. Some tests exercise several variants. Every original case, including those assigned to later sprints, retains its frozen scope.

| Source | Cases due in S08 | Variants |
| --- | --- | ---: |
| [ComLucro](../../comlucro/VERIFICATION.md) | E01–E05, E07, E09, E10 | 36 |
| [JeaFx](../../jeafx/VERIFICATION.md) | X01, X02, X04, X06, X07, X16 | 19 |
| [Inter Equity](../../inter-equity/VERIFICATION.md) | X01–X03, X15, X18 | 14 |
| [Trader Mayne](../../trader-mayne/VERIFICATION.md) | X01–X03, X05–X08, X17, V02, V10 | 26 |
| [ICT](../../ict/VERIFICATION.md) | X01–X07, X14, X15 | 19 |
| **Total** | **38 cases** | **114** |

## Reproduce the release

From the repository root in Ubuntu with the [S06 timezone files](../s06/CONTRACT.md), run the commands below. Verification used Python 3.12.3.

```sh
sha256sum docs/strategy-program/s08/S08.sha256
python3 -I -B docs/strategy-program/s08/verify.py
PYTHONPATH=src python3 -B -m unittest discover -s tests/program23 -t tests
```

The [manifest](S08.sha256) has SHA-256 `e3a3e646689287670ffed951713c39835b945e84acdeb1c22366a01e28c7df54`. The [verifier](verify.py) checks the five source modules, six test files, contract, map and verifier plus the inherited G0, S04, S05, S06 and S07 bindings. It checks every variant against a passing method, reruns all 22 paths and audits their postings.

## Handoff

**S09 is next.** Interrupt each critical transition, recover from durable state and compare full histories across input chunking and restarts. Resolve every G1 requirement before moving to Phase 2. In-memory copies in these tests only check continuity. Same-event publication collisions use injected vetoes where the chart and quote are distinct deliveries. Strategy-specific signal generation and reachability remain with later sprints.

No historical comparison, market access, deployment or real order capability was opened. [S03 restrictions](../s03/README.md) still apply. All 14 modified and six untracked files from [parked work](../PARKED.md) remain outside this sprint. Their aggregate SHA-256 is `5a721aed07bc6743125d594d1157306262ad9c55e0e9b9f617e4f4a6c362f683`.
