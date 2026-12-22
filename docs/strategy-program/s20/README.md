# P23-S20 · ICT-A, ICT-H and A0

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked evidence](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 20 · 20 of 36 sprints**

## One raid, three policies

| Policy | Decision after an eligible EURUSD raid |
| --- | --- |
| ICT-A0 · Strength control | Take the first directional shift and its immediate confirming gap, retaining the original timing and price rules |
| ICT-A · 2022 mentorship model | Also require the first shift to pass the relative body and closing quartile checks |
| ICT-H · SMT divergence | Retain A's exact order only when GBPUSD extends its own raid extreme while EURUSD holds, with proof available at A's publication |

The [worked purchase](CONTRACT.md#worked-purchase) generated a limit at 1340, protection at 1179 and a daily objective of 2000. A first shift with a body of 79 points against an 80-point requirement left A0 alone. A stronger next candle could not restart A or H.

### What changed when only GBPUSD changed

| Peer evidence | ICT-A | ICT-H | Paired comparison |
| --- | --- | --- | --- |
| Timely extension | Original order | Same order and timing | Available |
| Absent | Original order | Unknown | Withheld |
| Complete 100 ms late | Original order | Missed | Available |
| Timely move in the opposite direction | Original order | Declined | Available |

[The four histories](CONTRACT.md#four-peer-histories-on-the-same-raid) produced identical A and A0 receipts across runs. The comparison also covers equality, a one-point extension, proven and unproven timestamp ties, mirrored sales and incomplete coverage. Only EURUSD enters the simulated accounts.

[Two consecutive mornings](CONTRACT.md#two-independent-mornings) demonstrated why signal inclusion does not determine order size. After H skipped a loss, both accounts started the next morning flat. Under base costs A reserved 0.19 lots and H reserved 0.20. Under adverse costs both reserved 0.19. The [busy-account test](CONTRACT.md#occupied-account-and-restart) ran separately and contributed no returns.

## Reproduce the checks

Run from the repository root in the reviewed Ubuntu environment with CPython 3.12.3, SQLite 3.45.1 and the S06 pinned time zones.

```bash
sha256sum --strict --check docs/strategy-program/s20/S20.sha256
python3 -I -B docs/strategy-program/s20/verify.py
```

The [16-file manifest](S20.sha256) has SHA-256 `f7276e602dbe4ebb93e7dfb51f9ab0333b280aa17ffdd7d88198f92f69a5a7ab`. The verifier checks earlier releases, the ICT research chapters, the S02 capacity ruling, module dependencies and each assigned S04 variant against passing tests. [Reproduce the four histories](CONTRACT.md#reproduce-the-four-histories) lists the input digests and comparison command.

| Suite | Tests | Coverage |
| --- | ---: | --- |
| [Chart](../../../tests/program23/test_s20_chart.py) | 12 | A01–A08, morning pivots, first raid, strength, gap and deadlines |
| [Peer](../../../tests/program23/test_s20_peer.py) | 11 | H01–H07, window alignment, evidence quality and direction |
| [Comparison](../../../tests/program23/test_s20_pair.py) | 8 | H08, V02, V03, raw inclusion, first mismatch and two-day balances |
| [Capacity](../../../tests/program23/test_s20_injection.py) | 1 | H08, occupied A, free H and a blocked retry across restart |
| [Execution](../../../tests/program23/test_s20_accounts.py) | 11 | X08, X09, X11, both costs, reservations, gaps, protection and settlement |
| [Restart](../../../tests/program23/test_s20_replay.py) | 5 | All three policies, delayed evidence, input binding and duplicates |
| **Total** | **48** | **21 cases, 55 variants** |

## Handoff

F6 has begun. Five of eight families are complete and 17 of 23 candidates have synthetic implementations. A0 is a matched control. These invented paths provide no performance evidence. The [historical data gate](../s03/README.md) remains closed. No market access or trading was enabled. [Earlier work stays parked](../PARKED.md).

Next is [Sprint 21](../ROADMAP.md#phase-3--complete-the-eight-families). Implement ICT-F and CL-C. Check the intervening candle, compare a gap already complete with one confirmed a candle later and verify protection on split sales.
