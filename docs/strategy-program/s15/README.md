# P23-S15 · TM-D displacement and ICT-B retracement

[Program](../README.md) · [Phase 3](../ROADMAP.md#phase-3--complete-the-eight-families) · [Paths and calculations](CONTRACT.md) · [Coverage](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 15 · 15 of 36 sprints**

## When a return counts

**TM-D waits one more candle.** The first strong M5 crossing establishes a possible break. Only its immediate successor can prove the gap. In the [Mayne walkthrough](CONTRACT.md#mayne-origin-and-gap-clock), a break ending at 09:40 led to a 09:45:01 gap confirmation. A return to the midpoint during the proof delay invalidated the order. An odd-width gap rounded down to 1420 for a buy and up to 1580 for the reflected sale.

**ICT-B and B50-ICT freeze the same endpoints at the break.** They examine the ordered return path from the first quote at the extreme. A second visit to that extreme cannot erase an earlier touch. On the [worked morning](CONTRACT.md#ict-endpoint-path), U 1180 and V 1410 yield 1267 at 62% and 1295 at 50%. Both accounts can trade, either one can trade alone, or both can stay flat. [The four outcomes](CONTRACT.md#four-independent-fill-outcomes) include a lowest ask of 1280, an early midpoint touch inside the break and a separate room rejection.

## Independent account checks

The following invented paths deliberately reach the objective. Each starts with USD 10000 and a ten-point spread. Net USD includes costs. The two Mayne paths have a different clock and origin from the ICT examples. The comparator uses its own admission, size and settlement. These examples cannot estimate profitability.

| Book | Limit | Stop | Target | Base lots | Base net USD | Adverse lots | Adverse net USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TM-D buy | 1420 | 1289 | 2000 | 0.17 | +97.41 | 0.17 | +96.90 |
| TM-D sale | 1580 | 1721 | 1010 | 0.16 | +90.08 | 0.16 | +89.60 |
| ICT-B buy | 1267 | 1179 | 2000 | 0.25 | +181.50 | 0.24 | +173.52 |
| B50-ICT buy | 1295 | 1179 | 2000 | 0.20 | +139.60 | 0.19 | +132.05 |
| ICT-B sale | 1733 | 1831 | 1010 | 0.23 | +164.68 | 0.22 | +156.86 |
| B50-ICT sale | 1705 | 1831 | 1010 | 0.18 | +123.84 | 0.17 | +116.45 |

The [gap-loss example](CONTRACT.md#timing-comparisons-and-settlement) filled and stopped the TM-D buy on the same quote. The account lost USD 55.93 against USD 23.80 of estimated risk. A stop can execute beyond its planned level.

## Verification

Run from the repository root on the pinned Ubuntu environment with CPython 3.12.3 and SQLite 3.45.1.

```bash
sha256sum --strict --check docs/strategy-program/s15/S15.sha256
python3 -I -B docs/strategy-program/s15/verify.py
```

The [20-file manifest](S15.sha256) has SHA-256 `db084b34fca9340d9ac1df65d1935cae03ac0b695572689b72a99d145ab6d5cb`. The verifier checks prior releases, frozen sources, isolation and the exact S04 case map. Each recovery test uses a private temporary journal.

| Tests | Count | Evidence |
| --- | ---: | --- |
| [Map](../../../tests/program23/test_s15_map.py) | 8 | TM/G04–G11, H4 first break, target and visit |
| [Shift](../../../tests/program23/test_s15_shift.py) | 12 | TM/G12 and D01–D08, K, strength, Y and gap |
| [Mayne](../../../tests/program23/test_s15_mayne.py) | 5 | Complete accounts, delayed proof, expiry, jump through stop |
| [Morning](../../../tests/program23/test_s15_morning.py) | 11 | ICT/Q05, Q07–Q10, B02–B06 and B08, including 1200 rounding checks |
| [Endpoint path](../../../tests/program23/test_s15_ote.py) | 9 | ICT/B01 and B07, finality, expiry and future changes |
| [Accounts](../../../tests/program23/test_s15_accounts.py) | 6 | Both prices, both directions and costs, clock and stop |
| [Timing](../../../tests/program23/test_s15_timing.py) | 3 | Conditional comparisons of gap publication, strength and depth |
| [Replay](../../../tests/program23/test_s15_replay.py) | 3 | Reopening all three books, duplicates and mismatches |
| **Total** | **57** | **30 assigned cases, 72 variants** |

## Handoff

Eight of 23 candidates now have synthetic implementations. B50-ICT is a matched control. The short fixtures exercise the local lookbacks under the event ceiling. Full historical warmup, eligibility, candidate ranking and validation remain outstanding. The timing probes supply context for later strategies without implementing them. No gate changes here. All earlier work stays [parked](../PARKED.md).

Next is [S16](../ROADMAP.md#phase-3--complete-the-eight-families), the Inter Equity recovery family and IE-S control.
