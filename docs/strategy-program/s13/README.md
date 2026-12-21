# P23-S13 · JEA-B confirmation and JEA-D weekly retest

[Program](../README.md) · [Phase 3](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked examples and accounts](CONTRACT.md) · [Verification map](coverage.csv) · [Release checker](verify.py)

**22 December 2026 · Phase 3 · Sprint 13 · 13 of 36 sprints**

## JEA-B and JEA-A on one origin

The two policies observe the same H4 demand, first bid contact and D1 objective. JEA-A enters on the first executable return. JEA-B waits for a confirmed M15 break, a separate departure and a new return. In the worked buy it enters 20 points higher and 3,647 seconds later. Its tighter stop permits a larger size. Compare the complete policies, since both the entry timing and risk geometry change.

| Invented outcome, net USD | JEA-A base | JEA-B base | JEA-A adverse | JEA-B adverse |
| --- | ---: | ---: | ---: | ---: |
| Worked long | +112.86 | +152.83 | +107.10 | +142.10 |
| Worked short | +100.60 | +130.41 | +95.00 | +124.80 |
| A stopped before B is ready | −26.18 | +152.83 | −26.25 | +142.10 |

The [paired ledger](CONTRACT.md#independent-funding-and-missed-trades) preserves skipped and superseded opportunities. On a separate fast move, A gained USD 112.86 while B remained flat. On another path A paid overnight financing while B missed the move. These invented alternatives cannot establish which policy performs better.

## JEA-D weekly change and market retest

Two weekly decisions selected one untouched daily demand zone. A first contact spent it. The next review could not refresh it. An H4 break published at 12:00:01 excluded the hour already underway. The 13:00–14:00 retest held, followed by the first eligible market quote at 14:00:03.001 UTC.

The [full trace](CONTRACT.md#weekly-change-and-market-retest) checks both directions, exactly 3R of remaining reward, one point short, modeled slippage, Wednesday financing and weekend exposure. The base buy made USD 80.20 at the target or lost USD 25.10 at an ordinary stop. A weekend gap produced a USD 40.60 loss against USD 24.20 of planned risk.

## Reproduce the acceptance checks

Run from the repository root in the pinned Ubuntu environment with CPython 3.12.3 and SQLite 3.45.1.

```bash
sha256sum --strict --check docs/strategy-program/s13/S13.sha256
python3 -I -B docs/strategy-program/s13/verify.py
```

The [15-file manifest](S13.sha256) has SHA-256 `eb1c4f86e92a97aa1174e04d0b5273f11ba8dc4f0bf44b80e03b8a1802a69cf8`. The verifier follows the existing release chain and S01 source pins. Four isolated test modules can run concurrently. The recovery tests use temporary private journals.

| Test module | Tests | Evidence |
| --- | ---: | --- |
| [Child confirmation](../../../tests/program23/test_s13_child.py) | 9 | Pivot publication, first break, strict overlap, supersession, jump, expiry and immediate protection |
| [Independent pair](../../../tests/program23/test_s13_pair.py) | 7 | Both costs and directions, reversed execution order, a loss before B is ready, missed moves, unvisited and unmatched origins |
| [Weekly review](../../../tests/program23/test_s13_week.py) | 14 | Weekly finality, changed daily selection, spent origin, six H4 and four H1 limits, shortened session, slipped prices and financing |
| [Recovery](../../../tests/program23/test_s13_replay.py) | 3 | Reserved B limit, D pending retest and held weekend position, stale tips, changed inputs and fault retention |

The [S04 assignments](coverage.csv) comprise JEA/B01–B06, JEA/D01–D06 and JEA/X11. All 33 tests and 45 mapped variants across 13 cases passed without skips. The S01–S12 verifiers passed, including G1 and G2.

## Review and disposition

The family implementation used separate Codex contributors for the B detector, paired accounting and weekly tape with journal recovery. The integration owner implemented D and checked the expected prices and postings. Cross-review covered the B detector independently of the paired report and D independently of its implementation. Review corrected the count of full buckets across early closures and made expiry precede an uncertain readiness check. An overnight test expectation now includes USD 0.66 carry. An equal H4 close waits for a later break, and the exact-hour fixture uses a quote with sufficient remaining reward. The focused reproductions are in the linked tests.

**JEA-B and JEA-D pass for invented simulation only.** Four of 23 candidates now have synthetic implementations. Phase 3 remains open. No new program gate was due. S14 covers CL-A and CL-B. S23 also needs S19. A changed input, release mismatch or failed case withholds the affected result. The prior S12 release remains independently reproducible.

The six-week and 16-week witnesses use reduced history for software checks. Historical scoring remains blocked. No market data, terminal, order placement or deployment was used. [All previous projects remain parked](../PARKED.md), including Tori and local Sprint 247.
