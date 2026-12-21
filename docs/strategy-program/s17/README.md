# P23-S17 · ICT-G Turtle Soup and G-return

[Program](../README.md) · [Phase 3](../ROADMAP.md#phase-3--complete-the-eight-families) · [Rules and worked sequence](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 17 · 17 of 36 sprints**

## What changed by waiting

Both policies saw the same first breach of 1220 and the same previously untouched hourly gap from 1150 to 1200. **ICT-G began its delay at the first valid contact with the gap. G-return waited for a later bid strictly back above 1220 and began a fresh delay.** The first breach at 1219 was still outside the gap. Neither account could buy there.

| Base purchase on invented quotes | ICT-G | G-return |
| --- | ---: | ---: |
| Processing started, New York | 08:35:10 | 08:36:10 |
| Entry after processing | 1202 | 1242 |
| Initial stop | 1149 | 1149 |
| Size in lots | 0.40 | 0.24 |
| Planned risk in USD | 24.80 | 24.48 |
| Net USD if both reach 2000 | +316.40 | +180.24 |
| Net USD if bid jumps to 1100 after both enter | −44.40 | −36.24 |

The earlier entry gained 40 points of price advantage on this path and allowed a larger position. That position lost more on the jump through protection. With a favorable escape during processing, **only the recovery account filled**. The [account comparison](CONTRACT.md#independent-accounting) covers both cost profiles and mirrored sales. These examples establish simulation behavior only.

## What the checks established

- [Gap freshness](CONTRACT.md#hourly-gap-freshness) begins at the hourly candle's end. A touch even before publication spends the area. A later five-minute gap cannot qualify a prior trade. A jump through the frozen area cannot substitute a farther one.
- [Contact timing](CONTRACT.md#worked-sequence) uses actual quote receipt. Both clocks must clear two seconds. Equality waits. Entry must precede the original five-minute bar end, 10:30 and any earlier partition cutoff.
- [The recovery decision](CONTRACT.md#contact-and-recovery) can survive a favorable escape that costs G its chance. It must remain strictly beyond the breached level during its own delay. A rejected entry gets no retry.
- [The account checks](CONTRACT.md#alternative-endings) preserve the original stop when a deeper low arrives, reprice the 2R test separately and retain unresolved settlement when timely closing evidence is missing.
- [The restart checks](CONTRACT.md#comparing-and-replaying) compare two interruptions per account against uninterrupted receipts, journal seals and final balances. Redelivering a quote cannot create another claim or fill.

## Reproduce the checks

From the repository root on the reviewed Ubuntu environment with CPython 3.12.3 and SQLite 3.45.1, run the following commands.

```bash
sha256sum --strict --check docs/strategy-program/s17/S17.sha256
python3 -I -B docs/strategy-program/s17/verify.py
```

The [15-file manifest](S17.sha256) has SHA-256 `d9d75de34679b30177e0a5c7fc68c2ced0c4012bdc5b551b0df62b25c05352fa`. The verifier checks prior releases, the ICT source pins and module dependencies, then requires each assigned S04 variant to resolve to a passing test. The [input digests and example command](CONTRACT.md#reproducible-inputs) reproduce the comparisons.

| Test module | Count | Primary evidence |
| --- | ---: | --- |
| [Hourly gap](../../../tests/program23/test_s17_gap.py) | 8 | G01–G02, geometry, strict proof time, freshness and ranking |
| [Contact](../../../tests/program23/test_s17_contact.py) | 4 | G03–G05, jumps, exact edges and retirement |
| [Timing](../../../tests/program23/test_s17_timing.py) | 9 | Receipt lag, opening quote, strict recovery and cutoff ties |
| [Pairs](../../../tests/program23/test_s17_pair.py) | 7 | G06–G07, independent misses, future low, room and reconciliation |
| [Accounts](../../../tests/program23/test_s17_accounts.py) | 5 | G08, two profiles, protection, costs, gaps and forced exits |
| [Restart](../../../tests/program23/test_s17_replay.py) | 3 | Reopen, duplicates and changed inputs |
| **Total** | **36** | **8 cases and 16 variants** |

## Handoff

This completes family F3 on invented inputs. Twelve of the 23 candidates now have synthetic implementations. G-return counts as a matched control. The short fixtures cannot meet the historical study's coverage or validation requirements. Historical comparison remains blocked, trading stays unavailable and [all prior work stays parked](../PARKED.md).

Next is [Sprint 18](../ROADMAP.md#phase-3--complete-the-eight-families), TM-A, TM-E and E0.
