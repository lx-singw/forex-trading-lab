# P23-S18 · Trader Mayne weekly and London recoveries

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked evidence](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 18 · 18 of 36 sprints**

## Three decisions

| Policy | When the account can act | What spends the destination |
| --- | --- | --- |
| TM-A · Weekly Swing Failure Pattern | After a completed weekly failure, during the first hour of the next regular New York week | A touch of the opposite weekly swing during the test week or before entry |
| TM-E · London Power of Three | After the first failed break of the morning range and a separate confirming close within two more M15 bars | A touch of the opposite range edge from 07:00 through the decision |
| TM-E0 · Matched control | After the same first reclaim closes, with no additional confirmation | The same target rule through E0's own earlier decision |

**The far edge must still be available to the account that is about to trade.** In a [worked scenario](CONTRACT.md#independent-fills) E0 has already entered when the target trades. E0 receives its exit. TM-E is still processing its confirmation and loses the opportunity. A separate scenario rejects E0 for excessive spread and permits TM-E to fill later.

## What the tests established

- [The weekly exception](CONTRACT.md#weekly-opening-exception) preserves exactly one hour at the next regular opening. New York clock changes produced 47-, 48- and 49-hour weekend closures. A late publication, a holiday week or an invalid reopening cannot move the deadline.
- [The weekly purchase](CONTRACT.md#worked-reopening) entered at 1152 with protection at 1049 and a target of 1900 under base costs. A gap through the stop after a weekend cost USD 40.04 including financing, exceeding the planned USD 24.64. A later valid signal could not add units while the slot was occupied.
- [The London comparison](CONTRACT.md#one-reclaim-and-two-decisions) entered E0 at 1232 and E at 1252 on the main purchase path. Both used 1179 and 1600 for protection and target. Tests cover both fills, each possible single fill and neither.
- [London settlement](CONTRACT.md#london-settlement-across-dst) remained at 16:00 local on six dates around the separate US and UK changes. Protection acts first. A price arriving at 16:15 cannot settle a surviving position.
- [Recovery](CONTRACT.md#accounting-and-recovery) preserved the weekly claim across closure, the London reclaim while E was flat and E0's protected position. Replayed and uninterrupted records agreed after duplicate delivery.

The figures describe invented paths. They supply no performance ranking or evidence of a trading edge.

## Reproduce the checks

Run from the repository root on the reviewed Ubuntu environment with CPython 3.12.3, SQLite 3.45.1 and the S06 pinned time zones.

```bash
sha256sum --strict --check docs/strategy-program/s18/S18.sha256
python3 -I -B docs/strategy-program/s18/verify.py
```

The [16-file manifest](S18.sha256) has SHA-256 `1a80622b349d75813812be9e50d2e064b88086b23474ac3f12d180db7b578a25`. The verifier checks earlier releases, the Trader Mayne research pins and module dependencies. Every assigned S04 variant must resolve to a passing test. The [fixture digests and comparison command](CONTRACT.md#reproduce-the-comparison) reproduce the worked evidence.

| Suite | Tests | Coverage |
| --- | ---: | --- |
| [Weekly map](../../../tests/program23/test_s18_week.py) | 13 | A01–A04, A07–A08, prior visits, 40 eligible centers and holidays |
| [Reopening](../../../tests/program23/test_s18_open.py) | 9 | A05–A06, X12, 2R, target cap, financing, gaps and capacity |
| [London map](../../../tests/program23/test_s18_london.py) | 12 | E01–E07, strict timestamps, median, first reclaim and later close |
| [Execution and DST](../../../tests/program23/test_s18_exit.py) | 5 | E08, mirrored costs, quote clocks and unresolved close |
| [Paired decisions](../../../tests/program23/test_s18_pair.py) | 9 | E05, final millisecond, price order, rejection and common dates |
| [Restart](../../../tests/program23/test_s18_replay.py) | 4 | Three recovered accounts, source binding and duplicate delivery |
| **Total** | **52** | **17 cases, 42 variants** |

## Handoff

This completes F4 on invented inputs. Four of eight families and 14 of 23 candidates now have synthetic implementations. E0 is a matched control. The [historical data gate](../s03/README.md) remains closed. Trading remains unavailable and [previous work stays parked](../PARKED.md).

Next is [Sprint 19](../ROADMAP.md#phase-3--complete-the-eight-families), ICT-D. Its sequence requires both edges to trade in order. The London paths above provide the comparison where reaching the far edge too early consumes the idea.
