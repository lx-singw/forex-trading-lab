# P23-S06 · Causal calendars, bars and confirmed pivots

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-1--common-simulation-foundations) · [Calendar and publication contract](CONTRACT.md) · [Verification map](coverage.csv) · [Gate register](../GATES.md)

**21 December 2026 · Sprint 06 complete · 6 of 36 sprints · G1 pending**

**50 Sprint 06 tests passed.** The [S04 assignments](../s04/shared.csv) contain 19 cases for this sprint across the five collections. All 66 named variants link to passing chart or timing tests. The combined S04, S05 and S06 suite passed 112 tests without skips. These checks use invented observations. They establish component behavior for the tested conditions. They do not qualify a market feed, implement the 23 policies or establish an edge.

## What changed

The [chart builder](../../../src/forex_demo_lab/program23/chart.py) accepts an event at a time through the existing [sequencer](../s05/CONTRACT.md). It separates source time, receipt order, scheduled end and publication. The [contract](CONTRACT.md) includes a runnable example, grid rules, coverage assumptions, pivot windows and the paired cutoff.

| Evidence | Observed result |
| --- | --- |
| [Civil clock](../../../tests/program23/test_s06_civil.py) | New York 10:00 on 5 and 12 March 2026 mapped to 15:00 and 14:00 UTC, respectively. Johannesburg read 17:00 and 16:00. London shifted independently. The two New York transition weekends lasted 47 and 49 hours between close and reopen. |
| [Grid reconciliation](../../../tests/program23/test_s06_chart.py) | M5, M10, M15, H1 and H4 reconciled independently to ordered quote slices. A boundary update entered only the new interval. An H4 crossing 17:00 New York could not leak later bids into D1. A 120-week fixture produced 600 sessions and 120 weeks on each weekly grid. |
| [Pivot tests](../../../tests/program23/test_s06_pivots.py) | Two right neighbors are required for the five-bar pattern. Ties, outside dual extremes, broken sequences, stale centers, a wick without the required close and missing IE quarters were rejected. Intervening visits remained visible. |
| [Peer tests](../../../tests/program23/test_s06_peer.py) | Equal receipt times required proven order. A GBPUSD publication 100 ms late remained unavailable at the EURUSD decision. A later audit could label the miss without changing that decision. |
| [End-to-end tests](../../../tests/program23/test_s06_pipeline.py) | Every prefix of each of three 16-event tapes matched its full replay through that point. Changing the last high from 1029 to 1030 or 1200 changed the later pivot result only. A proof 5 ms after the end could not repair a prior decision. Missing peer proof prevented completion. |

## Source coverage

The [variant map](coverage.csv) retains the S04 order, original wording and one named test per variant. Each test name follows `module.Class.method` within `tests/program23/test_s06_<module>.py`. Several variants share the same parameterized test. Counts refer to source obligations and are separate from the number of test methods.

| Source | Assigned cases | Variants |
| --- | --- | ---: |
| [ComLucro](../../comlucro/VERIFICATION.md) | S01, S02, S03, S05, S11 | 20 |
| [JeaFx](../../jeafx/VERIFICATION.md) | G01, G02, G09, G10, G11 | 25 |
| [Inter Equity](../../inter-equity/VERIFICATION.md) | G01, G02, G12 | 7 |
| [Trader Mayne](../../trader-mayne/VERIFICATION.md) | G01, G02, G03, V03 | 8 |
| [ICT](../../ict/VERIFICATION.md) | Q04, Q06 | 6 |

Closure tests verify the cancel and preserve-risk instructions at the chart boundary. S08 must still prove their effect on actual simulated commitments and open exposure. The paired tests exercise evidence timing only. ICT policy decisions and the other strategy-level scenarios retain their later assignments.

## Reproduce and review

Run in the reviewed Ubuntu environment from the repository root. Python 3.12.3 and the pinned IANA 2026f timezone files were used. An absent or changed timezone file blocks the affected calendar.

```sh
sha256sum docs/strategy-program/s06/S06.sha256
python3 -I -B docs/strategy-program/s06/verify.py
PYTHONPATH=src python3 -B -m unittest discover -s tests/program23 -t tests
```

The [release manifest](S06.sha256) has SHA-256 `3471ece1d19f4f9355cd70566dd962a359926708d6e6180e3c1cf06783c808a1`. The [verifier](verify.py) checks six modules, five test files, this sprint's contract, coverage map and verifier, plus the S05 release and inherited S04 dependencies. It checks exact source labels and test bindings and fails on missing, skipped or unsuccessful checks.

Cross-review found and corrected a coverage reset at a continuous day change, a Sunday stub accepted as a shortened day, holiday handling at both calendar edges, retained session references and a quote cutoff that depended on the price inside an uncertain receipt interval. Regression tests now cover those failures and overlapping peer receipt bounds.

## Handoff

The 14 modified and six untracked files inherited from [parked work](../PARKED.md) stay outside this sprint. Their aggregate SHA-256 is `5a721aed07bc6743125d594d1157306262ad9c55e0e9b9f617e4f4a6c362f683`. No historical observations, account connections, orders or performance runs were used.

**S07 is next** for exact money, margin, quantity, reservations, rollover, drawdown and pause checks against the [hand-posted ledgers](../s04/WITNESSES.md). G1 still requires execution integration in S08 and recovery and replay verification in S09. The [S03 data restrictions](../s03/README.md) remain in force.
