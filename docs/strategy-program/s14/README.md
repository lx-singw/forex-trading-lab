# P23-S14 · CL-A order block and CL-B retracement

[Program](../README.md) · [Phase 3](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked examples and ledger](CONTRACT.md) · [Case map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 14 · 14 of 36 sprints**

## Decision before funding

Both policies require a fresh H4 gap, a first M15 visit and a later closing reversal. Only the **M15** leg determines which entry test applies. A directional gap selects the CL-A order block test. Zero directional gaps select the CL-B retracement test. A failed setup leaves the key with neither policy. A policy cannot acquire the other policy's rejection.

On one [eight-week invented input](CONTRACT.md#three-keys-on-one-tape), both accounts recorded the same three H4 keys.

| Key | Chart decision | Account result |
| --- | --- | --- |
| 176 | CL-A | Spread 16 exceeded the 15-point cap. No CL-B attempt. |
| 207 | CL-B | 0.30 lot filled. Two 0.15-lot exits at 1209 and 1450. |
| 238 | Neither | Gap present but no valid opposite candle. Both stayed flat. |

The [one-point test](CONTRACT.md#one-branch-or-neither) held the parent and contact fixed. A third low at 1085 left CL-B eligible. A low at 1086 formed a one-point gap and selected CL-A.

## Equal exits and risk

The following are independent worked examples with ten-point spreads, both targets reached and no rollover. The reflected sales produced the same net amounts. The inputs are constructed to verify behavior and cannot rank the strategies.

| Policy | Base lots | Each exit | Net USD | Adverse lots | Each exit | Net USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CL-A | 0.22 | 0.11 | +58.63 | 0.22 | 0.11 | +57.97 |
| CL-B | 0.30 | 0.15 | +76.05 | 0.28 | 0.14 | +70.14 |

A valid order needs two legal equal halves and a final target beyond 2R. The account rejected a one-step allowance and a target exactly at 2R. The first exit left the remaining stop unchanged. On an opening gap through both the working limit and stop, the CL-A example lost USD 44.88 against USD 23.10 of planned risk. The [accounting record](CONTRACT.md#execution-and-equal-exits) shows the calculations and alternative paths.

## Verification

Run from the repository root on the pinned Ubuntu environment with CPython 3.12.3 and SQLite 3.45.1.

```bash
sha256sum --strict --check docs/strategy-program/s14/S14.sha256
python3 -I -B docs/strategy-program/s14/verify.py
```

The [15-file manifest](S14.sha256) has SHA-256 `e08d23a160f8fce9fccc6fc7254e84ad759ead1c57404bc3f5976dd98140ba37`. The checker follows the predecessor manifests and source pins, runs the modules in isolated workers and validates the mapping back to S04. Temporary journals use private directories.

| Test module | Tests | Evidence |
| --- | ---: | --- |
| [Context](../../../tests/program23/test_s14_context.py) | 7 | Parent finality, spent latest gap, strict pivot cutoff, delayed proof, closing breaks and first visits |
| [Leg](../../../tests/program23/test_s14_leg.py) | 9 | Opposite candle selection, no fallback, ordered extrema, exact fractions, frozen endpoint and short legs |
| [Priority](../../../tests/program23/test_s14_priority.py) | 5 | Optional sweep, tied H4 veto, earlier executable fill, late M15 proof and scheduled closure |
| [Accounts](../../../tests/program23/test_s14_accounts.py) | 11 | Worked buys and sales under both costs, rejections, even sizing, two targets, gap loss, financing and expiry |
| [Common tape](../../../tests/program23/test_s14_stream.py) | 3 | One ledger across three decisions and 19 UTC dates, including incompatible evidence |
| [Recovery](../../../tests/program23/test_s14_replay.py) | 3 | Reservation and partial-exit restarts, duplicate deliveries, incompatible inputs and durable faults |

All **38 tests** passed without skips. The [41 mapped variants](coverage.csv) cover 13 assigned cases, CL/A01–A04, B01–B04, S04 and S06–S09. The S01–S13 regression verifiers passed. The broader program and historical acceptance gates remain separate.

## Review and disposition

The implementation owner integrated the chart, simulation, per-origin ledger and daily accounting. Separate Codex contributors implemented parent context, child geometry, synthetic tapes and recovery. Cross-review reproduced a late-proof case where a subsequent M15 close had already breached the H4 gap when the reversal became known. The corrected path preserves the chart decision and cancels the attempt before admission. A separate proof produces the same flat result. The ledger also checks that only exact duplicate observations may lack a second receipt. The checker initially omitted the existing sizing dependency. Its reviewed import list now includes the S07 cost schedule.

**CL-A and CL-B pass for synthetic simulation.** Six of 23 candidates now have implementations. No new gate was due. The next sprint is S15, covering TM-D, ICT-B and B50-ICT. CL-C also needs S20 before S21. A failed case or changed release invalidates the affected comparison. S13 remains independently reproducible.

The short synthetic panels cover H4 and M15. They do not meet the full study's common history and market qualification requirements. Historical scoring remains blocked. No external observations, terminal access, deployment or automated orders were used. [All earlier work stays parked](../PARKED.md), including Tori and unfinished Sprint 247.
