# P23-S24 · TM-C and the completion of Phase 3

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked evidence](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 complete · 24 of 36 sprints**

## What TM-C adds

[TM-C](../../trader-mayne/strategies/C.md) tests the failure of the original four-hour block. TM-B and TM-D look for continuation from that area. C takes the opposite direction only after the first return closes strongly through the entire block, with both the original objective and the preselected reversal objective still untouched. Entry requires a subsequent executable retest.

The [worked sales and purchase](CONTRACT.md#both-retests) show why the target has to be frozen in advance. All prices are points above 1.10000 on invented EURUSD quotes.

| Case | Limit / stop / target | Gross reward versus distance | Result |
| --- | --- | --- | --- |
| Sale with nearer low | 1150 / 1391 / 1010 | 140 versus 241 | Rejected. Minimum reward was 482 |
| Sale on a different, wider map | 1150 / 1391 / 510 | 640 versus 241 | Later bid retest filled |
| Reflected purchase | 1850 / 1619 / 2500 | 650 versus 231 | Bid touch waited for an executable ask |

When [two origins competed](CONTRACT.md#simultaneous-and-staggered-origins), the earlier published map had priority. A publication tie went to the earlier break bar. Rejecting the first order left the runner-up blocked. An existing holding retained its position and stop through rollover.

## One original opportunity, three independent decisions

The [shared history](CONTRACT.md#direction-and-opportunity-keys) produced two purchases and a later sale. On the base path the accounts had the following outcomes.

| Policy | Entry time UTC | Action | Net USD |
| --- | --- | --- | ---: |
| TM-B | 09:46:02 | Buy 1460, stop exit 1247 | −24.20 |
| TM-D | 09:47:04 | Buy 1420, stop exit 1247 | −23.40 |
| TM-C | 12:01:00 | Sell 1150, target exit 510 | +63.30 |

Both purchases stopped at 09:48. TM-C could first confirm after noon. Removing its later retest left the two earlier losses unchanged and TM-C flat. A separate jump through the block allowed only C to qualify. The tests retain rejected origins and check the identities, directions and daily differences independently.

## Sprint verification

Run from the repository root in the reviewed Ubuntu environment with CPython 3.12.3, SQLite 3.45.1 and the S06 time zones.

```sh
sha256sum --strict --check docs/strategy-program/s24/S24.sha256
python3 -I -B docs/strategy-program/s24/verify.py
```

The [14-file manifest](S24.sha256) has SHA-256 `e3885e7e6eb16426f67894594e810f9e1b98594af809168a3cb24a7f5b5800c0`. The verifier checks the S23 release chain, pinned Mayne chapters, simulation dependencies and [14 input fingerprints](CONTRACT.md#recovery-and-reproducibility). Every S24 variant has a named passing test.

| Suite | Tests | Coverage |
| --- | ---: | --- |
| [Failure chart](../../../tests/program23/test_s24_chart.py) | 10 | TM/C01–C05, timing, swing visibility, displacement and freshness |
| [Retests](../../../tests/program23/test_s24_retest.py) | 10 | TM/C06–C08, TM/X10, both costs, gaps, expiry and unresolved settlement |
| [Competing origins](../../../tests/program23/test_s24_rivals.py) | 6 | Ordering, publication tie, reflected purchase, rejections and prior occupancy |
| [Shared origins](../../../tests/program23/test_s24_origins.py) | 7 | TM-B/C/D keys, direction, timing, earlier losses, missing and mismatched evidence |
| [Recovery](../../../tests/program23/test_s24_replay.py) | 3 | First visit, competing reservation, duplicate delivery and incompatible restart |
| **Total** | **36** | **9 assigned cases and 20 variants** |

## Phase 3 coverage

The verifier cross-checks the [S01 participants](../s01/participants.csv) and [S04 entry cases](../s04/entries.csv) against the sprint coverage files and actual test method names from S11 through S24. The table counts entry cases only. It excludes shared execution and study checks such as TM/X10. This is a traceability audit. Independent batch acceptance remains at G3.

| Family | Candidates | Implementation | Entry cases | Variants |
| --- | --- | --- | ---: | ---: |
| [F1](../STRATEGIES.md#f1) | JEA-A, ICT-C | [S11](../s11/README.md), [S12](../s12/README.md) | 14 | 32 |
| [F2](../STRATEGIES.md#f2) | CL-A, CL-B, JEA-B, JEA-D, TM-D, ICT-B | [S13](../s13/README.md), [S14](../s14/README.md), [S15](../s15/README.md) | 36 | 99 |
| [F3](../STRATEGIES.md#f3) | IE-A, IE-B, IE-C, ICT-G | [S16](../s16/README.md), [S17](../s17/README.md) | 34 | 74 |
| [F4](../STRATEGIES.md#f4) | TM-A, TM-E | [S18](../s18/README.md) | 16 | 39 |
| [F5](../STRATEGIES.md#f5) | ICT-D | [S19](../s19/README.md) | 8 | 17 |
| [F6](../STRATEGIES.md#f6) | CL-C, TM-B, ICT-A, ICT-F, ICT-H | [S20](../s20/README.md), [S21](../s21/README.md), [S22](../s22/README.md) | 36 | 89 |
| [F7](../STRATEGIES.md#f7) | JEA-C, ICT-E | [S23](../s23/README.md) | 14 | 40 |
| [F8](../STRATEGIES.md#f8) | TM-C | S24 | 8 | 17 |
| **8 families** | **23 candidates** | **S11–S24** | **166** | **407** |

## Handoff

[Phase 4 begins with S25](../ROADMAP.md#phase-4--controls-comparison-and-independent-acceptance). Reconstruct C01–C08 and the frozen UNANIMOUS and AGREE2 voting rules. Reconcile timing, indicator warm-up, abstentions, ties, funding and exits against invented native traces.

These examples establish simulator behavior only. They cannot rank the strategies or support a claim of profitability. The [historical data gate](../s03/README.md) remains closed. Market access and automated orders remain disabled. [All previous work stays parked](../PARKED.md).
