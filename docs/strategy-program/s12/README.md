# P23-S12 · ICT-C Silver Bullet and delayed C+1h

[Program](../README.md) · [Phase 3](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked trace](CONTRACT.md) · [Account ledger](accounts.csv) · [Verification map](coverage.csv) · [Release checker](verify.py)

**21 December 2026 · Phase 3 · Sprint 12 complete · 12 of 36 sprints**

ICT-C and the matched delayed control each discover their own first aligned M5 gap. Both use the same New York daily reference, target, price rules, risk limits and 16:00 exit. Only the entry windows move. The [reconstruction](CONTRACT.md#reproduce-the-missed-gap) follows all six hours through their separate decisions.

## What the demonstration showed

- **A missed gap cannot be chased.** The bid returned to the 03:00 setup before activation. The 04:00 comparison found a fresh gap with only 149 chart points remaining to the same target. That hour was consumed without an order.
- **Both reward tests matter.** The 11:00 gap had exactly 150 points of gross reward over 75 of risk and qualified. A separate short example had 160 chart points but only 150 executable reward over 90 risk and failed.
- **The cutoff comes first.** A first executable quote one millisecond before the hour ended could fill. A first executable quote at the boundary could not. The afternoon fills had 104 and 44 minutes left to the same 16:00 exit.

| Independent USD account | Base ending | Adverse ending |
| --- | ---: | ---: |
| ICT-C | 9,998.95 | 9,994.73 |
| ICT-C+1h | 9,998.32 | 9,995.20 |
| ICT-C minus delayed | **+0.63** | **−0.47** |

All four accounts started at 10000 and used 644 invented deliveries. Each filled twice on a single eligible date. Changing costs reversed the sign of this small difference. The exercise tests accounting and timing only. It supplies no evidence of market performance or the best trading hour.

## Acceptance and review

| Suite | Tests | Coverage |
| --- | ---: | --- |
| [Plan](../../../tests/program23/test_s12_plan.py) | 7 | Daily thirds, publication at 19:00, prior target visits, exclusions, independent control calendars, gap edges |
| [Clock](../../../tests/program23/test_s12_clock.py) | 6 | All six windows in winter and summer, opposite gaps, straddling triples, exclusive expiry, protection before liquidation |
| [Room](../../../tests/program23/test_s12_room.py) | 9 | Remaining reward, same-hour consumption, both directions and costs, delayed proof, detached receipts, paid spreads and a second opportunity date |
| [Targets](../../../tests/program23/test_s12_target.py) | 6 | Stop versus target, narrowed and widened spread, occupied account, spread denial and daily loss pause after a gap |
| [Pairs](../../../tests/program23/test_s12_pairs.py) | 5 | Independent accounts, exact daily equity, reverse execution order, restart, incompatible journals and unresolved 16:15 close |

All **33 tests** passed. The [28 variants](coverage.csv) map to the eight ICT/C01–C08 entries and four shared ICT/Q01–Q03 and Q11 cases assigned in Sprint 04. S01–S11 verifiers also passed, including G1 and G2. No later gate or historical window was opened.

Family implementation owner F integrated the detector and comparison with separate Codex contributors for the plan, geometry, clock and account tests. Independent Codex reviewer Q (`ictqa12`) reconstructed the four balances from the raw fixture and verified multi-day target consumption. Review found that an uncertain optional 08:30 pivot could interrupt the report. The corrected report leaves that descriptive context unknown and retains the supported timed gap. The independent reproducer and regression test passed. The receipt test also distinguishes a derived display price from the source triple that defines identity. The consecutive-day calculation floors the second size to 0.42 lots.

## Reproduce

Run in the repository root under the reviewed Ubuntu environment with CPython 3.12.3, SQLite 3.45.1 and the S06 timezone files. Detailed journals stay in private temporary directories.

```bash
sha256sum docs/strategy-program/s12/S12.sha256
sha256sum --check docs/strategy-program/s12/S12.sha256
python3 -I -B docs/strategy-program/s12/verify.py
```

The [14-file inventory](S12.sha256) has SHA-256 `1fb4b4a9172e5121ffffcba75c216480cf7e7b2f794bf8bd86c439d598a764c0`. It extends [S11 and G2](../s11/G2.md) and binds eight frozen ICT chapters through the verifier. A failing check or changed input, rule, executable or clock requires a new review before relying on these results.

**Next is S13**, JEA-B and JEA-D on invented inputs. Phase 3 continues. [Historical eligibility](../s03/ELIGIBILITY.md) remains blocked. No collection, market read, historical backtest, deployment or trading was enabled. [All previous work stays parked](../PARKED.md), including Tori and local unfinished Sprint 247.
