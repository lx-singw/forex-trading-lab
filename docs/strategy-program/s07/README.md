# P23-S07 · Exact accounting and funding

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-1--common-simulation-foundations) · [Funding contract](CONTRACT.md) · [Verification map](coverage.csv) · [S04 witnesses](../s04/WITNESSES.md) · [Gate register](../GATES.md)

**21 December 2026 · Sprint 07 complete · 7 of 36 sprints · G1 pending**

**All 78 postings across the 22 independent Sprint 04 ledgers matched.** The comparison checked the ordered actions, quantities, gross proceeds, fees, financing, cash, equity, reference and pause at every delivery. Twenty paths ended flat. The two paths without a required closing quote retained their positions and unknown final equity.

The 40 Sprint 07 tests passed. All 152 tests in the isolated S04–S07 suite passed without skips. This evidence is limited to invented observations and specified accounting assumptions. No market history or strategy performance was evaluated.

## What the results show

- [Sizing](../../../src/forex_demo_lab/program23/sizing.py) agreed with the independent S04 enumeration on 1,000 combinations. At 0.239 raw lots ComLucro can reserve 0.22, split into 0.11 each. A shortfall of even USD 0.00000000000000000001 at a deposit boundary reduced volume by one step.
- [Reservations and the book](../../../src/forex_demo_lab/program23/funding.py) distinguish a waiting slot, a fixed reservation and held exposure. A competing origin cannot take over during partial release or on the delivery that frees the slot. A stricter margin limit after commitment recorded a breach and retained the entire loss.
- [Cash postings](../../../src/forex_demo_lab/program23/postings.py) preserved fractional cents. The base split-carry path paid USD 0.770 at entry and 0.385 at each exit. After the first half closed, Wednesday carry on the remaining 0.11 lot was USD 0.99. Final cash was USD 10,007.81.
- [Balance transitions](../../../src/forex_demo_lab/program23/balances.py) measured drawdown from executable equity. A jump through both targets settled each at its cap. The observed peak on that path was USD 10,058.63. A loss at exactly 1% of the UTC reference latched the pause. Recovery preserved the latch and protection through the rest of the day.
- [Calendar checks](../../../tests/program23/test_s07_days.py) reproduced the same weekend state with three separate midnights or a single catch-up before Monday's quote. The Friday short paid USD 0.15 once. The pre-gap reference was USD 9,999.85. The reopening stop left USD 9,898.85 and a pause.

## Reconciliation by path

Each path starts separately with USD 10,000. The [test adapter](../../../tests/program23/test_s07_ledgers.py) passes only the cost profile, order and event tape into replay. It compares the resulting rows with the untouched [S04 answer key](../../../tests/program23/ledgers.py). The [independent arithmetic checker](../../../tests/program23/harness.py) also reconstructs the observed postings. All 78 nonempty prefixes reproduced the same preceding rows. An injected one-cent cash error failed at step 3 of `both-capped`.

| S04 path | Rows | Fees USD | Carry USD | Final cash USD | Final exposure |
| --- | ---: | ---: | ---: | ---: | --- |
| high-before-fill | 5 | 1.54 | 0 | 9,976.90 | Flat |
| fill-before-high | 5 | 1.54 | 0 | 10,008.80 | Flat |
| both-capped | 3 | 1.54 | 0 | 10,058.63 | Flat |
| split-carry | 6 | 1.54 | 0.99 | 10,007.81 | Flat |
| split-carry-adverse | 6 | 2.20 | 1.98 | 10,005.83 | Flat |
| busy | 6 | 1.54 | 0 | 10,008.80 | Flat |
| short-widen | 3 | 1.54 | 0 | 9,976.90 | Flat |
| short-widen-adverse | 3 | 2.20 | 0 | 9,975.58 | Flat |
| bid-only | 4 | 0 | 0 | 10,000.00 | Flat |
| visit-to-target | 5 | 1.54 | 0 | 10,112.86 | Flat |
| through-stop | 2 | 1.54 | 0 | 9,958.42 | Flat |
| through-stop-adverse | 2 | 2.10 | 0 | 9,959.05 | Flat |
| market-wednesday | 4 | 1.47 | 1.89 | 9,973.33 | Flat |
| market-sale | 2 | 1.47 | 0 | 10,101.85 | Flat |
| market-sale-adverse | 2 | 1.90 | 0 | 10,091.01 | Flat |
| gap-pause | 4 | 1.47 | 0 | 9,891.43 | Flat, paused |
| missing-settlement | 3 | 0.77 | 0 | 9,999.23 | 0.22 lot, unknown equity |
| breaker-gap | 2 | 0.91 | 0 | 9,965.03 | Flat |
| midpoint-gap | 2 | 1.19 | 0 | 9,961.07 | Flat |
| stop-before-clock | 3 | 0.98 | 0 | 9,976.20 | Flat |
| clock-exit | 3 | 0.98 | 0 | 10,007.14 | Flat |
| no-clock-exit | 3 | 0.49 | 0 | 9,999.51 | 0.14 lot, unknown equity |

A smaller adverse size explains the slightly lower loss on `through-stop-adverse`. The base path lost USD 41.58 despite a planned USD 24.20 stop estimate. An observed gap can exceed planned risk. An outstanding cash balance alone cannot settle a missing close.

## Verification and reproducibility

The [45-variant map](coverage.csv) preserves each assigned label from [S04](../s04/shared.csv). The test column gives `module.Class.method` within `tests/program23/test_s07_<module>.py`. A parameterized method can cover several variants.

| Source | Assigned cases | Variants |
| --- | --- | ---: |
| [ComLucro](../../comlucro/VERIFICATION.md) | E06 | 6 |
| [JeaFx](../../jeafx/VERIFICATION.md) | X09, X10, X13 | 17 |
| [Inter Equity](../../inter-equity/VERIFICATION.md) | X12, X14 | 7 |
| [Trader Mayne](../../trader-mayne/VERIFICATION.md) | X14, X16 | 7 |
| [ICT](../../ict/VERIFICATION.md) | X12, X13 | 8 |

The [balance tests](../../../tests/program23/test_s07_balances.py) exercise all six [G0 rollover examples](../s02/DEFINITIONS.md) and loss thresholds just above, at and below equality. The [sizing tests](../../../tests/program23/test_s07_sizing.py) verify the pinned 003 terms. The [funding tests](../../../tests/program23/test_s07_funding.py) cover adverse crossings, occupied accounts, deposits, duplicate instructions and malformed postings. Review caught omitted crossed fills, omitted split exits, an unresolved marker that could bypass a stop, and shared numeric objects in returned snapshots. Regression tests cover each correction.

Run from the repository root in Ubuntu. Verification used Python 3.12.3. The combined suite also requires the [S06 timezone files](../s06/CONTRACT.md).

```sh
sha256sum docs/strategy-program/s07/S07.sha256
python3 -I -B docs/strategy-program/s07/verify.py
PYTHONPATH=src python3 -B -m unittest discover -s tests/program23 -t tests
```

The [manifest](S07.sha256) has SHA-256 `a84cc3facb4828700ec3b6bd1afc5952ef280d1e8bd6971495142f3e6b14301b`. The [verifier](verify.py) checks four runtime modules, five test files, the contract, coverage map and verifier against the release inventory. It checks the G0 and S05 bindings and inherited S04 inputs, verifies all case links, runs the named tests and repeats the posting comparison and arithmetic audit.

## Handoff

S08 integrates the [chart publications](../s06/CONTRACT.md) with the [funding interface](CONTRACT.md) and selects actual simulated attempts, exits and settlement according to [policy priority](../s02/PRIORITY.md). The S07 test adapter supplies injected events. It cannot establish whether a setup was reachable. In-memory restore tests leave durable crash recovery for S09. **G1 remains pending.**

The [evidence restrictions](../s03/README.md) remain in force. No historical comparison, demo or broker access was opened. All 14 modified and six untracked paths from [parked work](../PARKED.md) remain outside the sprint. Their aggregate SHA-256 is `5a721aed07bc6743125d594d1157306262ad9c55e0e9b9f617e4f4a6c362f683`.
