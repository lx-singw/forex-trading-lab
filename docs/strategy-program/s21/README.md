# P23-S21 · ICT-F and CL-C

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked evidence](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 21 · 21 of 36 sprints**

## Which order exists at 09:02?

On the [shared invented break](CONTRACT.md#the-same-0900-break), the first two orders can fill at 09:02. The return itself can prevent the next gap from forming. A shallower return changes which accounts trade.

| Candidate | Evidence required | First possible reservation on this path | Purchase limit |
| --- | --- | --- | ---: |
| [ICT-F](../../ict/strategies/F.md) | Actual intervening pivot candle and a later closing break | 09:00:04 | 1320 |
| [CL-C](../../comlucro/strategies/C.md) | Hourly trend, M5 sweep and reclaim, fresh gap complete by the closing break | 09:00:04 | 1315 after spread |
| [ICT-A](../s20/README.md) | Strong closing break and the next M5 candle confirming its gap | 09:05:04 on the shallower return | 1340 |

Times are New York. Prices are points above 1.10000. The [separate TM-D chart check](../../../tests/program23/test_s21_mayne.py) gives TM-D its own H4 setup and the same final three candles as ICT-A. Both wait for the 09:05 proof. TM-D selects 1325 at the midpoint.

- [The intervening candle](CONTRACT.md#the-intervening-candle) must be the actual pivot. A wrong body can leave only A eligible. A modest crossing with no gap can still admit F.
- [CL-C](CONTRACT.md#a-gap-complete-at-the-break) freezes its reference levels at the reclaim. A gap that appears one candle late cannot revive the setup.
- [Split sale protection](CONTRACT.md#split-sale-protection) keeps the original ask stop after the first half closes. A wider ask alone can trigger it. A jump through protection at entry lost USD 45.98 against USD 24.20 reserved under base assumptions.
- [Recovery](CONTRACT.md#publication-and-recovery) preserved the partial exit and the remaining stop. Repeating the first exit delivery had no effect.

## Reproduce the checks

Run from the repository root under the reviewed Ubuntu environment with CPython 3.12.3, SQLite 3.45.1 and S06 time zones.

```bash
sha256sum --strict --check docs/strategy-program/s21/S21.sha256
python3 -I -B docs/strategy-program/s21/verify.py
```

The [17-file manifest](S21.sha256) has SHA-256 `9534cff34c20daf4ee9f002ef844962178fc73566f59147642e9b11d48f0d63d`. The verifier checks the S20 release chain, pinned research chapters, module dependencies and all [assigned S04 variants](coverage.csv). The [reproduction example](CONTRACT.md#reproduce-the-comparison) includes seven input digests.

| Suite | Tests | Evidence |
| --- | ---: | --- |
| [Intervening candle](../../../tests/program23/test_s21_breaker.py) | 10 | ICT/F01–F08, correct pivot, first crossing, readiness and expiry |
| [Hourly setup](../../../tests/program23/test_s21_cameron.py) | 12 | CL/C02–C04, integrity, double sweep, held levels, gap and rounding |
| [Split execution](../../../tests/program23/test_s21_split.py) | 10 | CL/C01, both sides and costs, protection, gaps and unresolved settlement |
| [Paired accounts](../../../tests/program23/test_s21_pair.py) | 6 | F and A on identical quotes with independent funding |
| [Publication order](../../../tests/program23/test_s21_timing.py) | 5 | Early return, later gap and hourly veto before and after fill |
| [Mayne comparison](../../../tests/program23/test_s21_mayne.py) | 1 | Same three candles, midpoint versus near edge |
| [Recovery](../../../tests/program23/test_s21_replay.py) | 3 | Restart, duplicates, conflicting delivery and changed inputs |
| **Total** | **47** | **12 cases, 31 variants** |

## Handoff

Four of five F6 candidates now have synthetic implementations. Across the program, five of eight families are complete and 19 of 23 candidates have passed synthetic checks. G3 awaits integration. The [historical data gate](../s03/README.md) remains closed. These invented scenarios establish no trading edge. No broker access or automated trading was enabled. [All previous work stays parked](../PARKED.md).

Next is [Sprint 22](../ROADMAP.md#phase-3--complete-the-eight-families). Implement TM-B and Mayne B50, distinguish sweep depth from the eventual breaker price and compare shared origins with TM-D.
