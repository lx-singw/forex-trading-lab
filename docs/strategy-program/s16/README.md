# P23-S16 · Inter Equity recovery and first breach

[Program](../README.md) · [Phase 3](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked decisions and accounts](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 16 · 16 of 36 sprints**

## One opportunity, four accounts

The same four-hour recovery and first pair of 15-minute swings supply all four policies. Each account gets one attempt per origin. The [worked buy](CONTRACT.md#first-breach-and-defense) uses an internal high of 1180 and pullback low of 1100. The first bid below that low is 1099. A later bid at 1040 reaches the deeper block.

| Policy | Additional evidence before the attempt | Base buy in the worked example |
| --- | --- | ---: |
| IE-S · simple sweep control | First strict breach of the pullback | 1108 |
| IE-A · Da Vinci | A previously published close through 1180 | 1108 |
| IE-B · additional defense | A separate whole candle with low 1112 and close 1184 | 1108 |
| IE-C · deeper block | A's setup and first contact with the fresh 1000–1040 block | 1048 |

IE-B requires an IE-A signal. **IE-B can still fill while IE-A is busy.** The [two-day example](CONTRACT.md#capacity-after-a-skip) changes the first defense low from 1112 to 1121, one point outside the band. IE-A trades and carries its position overnight. IE-B skips, then enters on the second recovery while IE-A has no free slot. The base difference of USD 1.89 equals the financing charged to IE-A in this constructed example.

## What the tests established

- **Timing matters.** IE-S can act if the first breach arrives before the break proof. IE-A cannot use that later proof. Changing the order of the target and breach while preserving the same candle changed whether IE-A entered.
- **The first attempt consumes the opportunity.** A return to the pullback level during processing cancels A. C may still reach the deeper block. A return to K, an escape from the block during processing or a missed deadline prevents a retry.
- **Costs change size.** Under base and adverse costs the worked A buy used 0.21 and 0.19 lots. The corresponding C buy used 0.43 and 0.37 lots. On a gap to bid 900, the base losses were USD 45.57 and USD 67.51. A stop can execute beyond the planned price.
- **Restart preserves the decision.** Recovered accounts matched uninterrupted receipts, final balances and journal seals through duplicate delivery. Changed inputs, stale journal tips and conflicting identities were rejected.

## Reproduce the checks

Run from the repository root on the reviewed Ubuntu environment with CPython 3.12.3 and SQLite 3.45.1.

```bash
sha256sum --strict --check docs/strategy-program/s16/S16.sha256
python3 -I -B docs/strategy-program/s16/verify.py
```

The [17-file manifest](S16.sha256) has SHA-256 `ec6409a4d0c0af6ca909631e8943294a995b87e9ac8531d6e4441bb1fac79f85`. The verifier checks prior releases and research pins, runs isolated test modules and checks all assigned S04 variants against passing test methods.

| Module | Tests | Evidence |
| --- | ---: | --- |
| [Outer recovery](../../../tests/program23/test_s16_outer.py) | 12 | G03–G10 and C01–C04, old pivots, calendar and block formation |
| [M15 turn](../../../tests/program23/test_s16_turn.py) | 11 | A02, A04 and B02–B08, first pair, publication and defense band |
| [Ordered path](../../../tests/program23/test_s16_path.py) | 12 | A03, A05–A08, G11 and V02, proof order, deadlines and no retries |
| [Depth](../../../tests/program23/test_s16_depth.py) | 6 | C05–C10, jumps, recovery, escape and contact clock |
| [Accounts](../../../tests/program23/test_s16_accounts.py) | 7 | X04–X10, 3R, mirrored costs, stop gaps, target cap and financing |
| [Pairs](../../../tests/program23/test_s16_pair.py) | 5 | A01, B01 and V03, common origin, signal inclusion and later capacity |
| [Recovery](../../../tests/program23/test_s16_replay.py) | 5 | Four reopened accounts and terminal faults |
| **Total** | **58** | **44 cases, 103 variants** |

## Handoff

Eleven of the 23 strategy candidates now have synthetic implementations. IE-S is a matched control. Full examples meet the local H4 and H1 warmup allowances. [Compact probes](CONTRACT.md#evidence-and-identity) use shorter histories. These synthetic observations cannot establish an edge or rank the candidates. Historical comparison and trading remain unavailable. All previous work stays [parked](../PARKED.md).

Next is [Sprint 17](../ROADMAP.md#phase-3--complete-the-eight-families), ICT-G and G-return.
