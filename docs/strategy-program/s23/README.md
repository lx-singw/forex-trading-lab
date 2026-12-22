# P23-S23 · JEA-C and ICT-E

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-3--complete-the-eight-families) · [Worked examples](CONTRACT.md) · [Verification map](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Phase 3 · Sprint 23 · 23 of 36 sprints**

## What a later break means

[JEA-C](../../jeafx/strategies/C.md) and [ICT-E](../../ict/strategies/E.md) complete F7. Both wait for recovery and a separate closing break. They differ in how they choose the range and what must happen while the order waits.

- **JEA-C** measures [seven M10 closes](CONTRACT.md#seven-m10-closes) before the first visit to an hourly zone. Earlier progress was 140 points, recent progress 20 and shelf width 42. A 52-point reversal body confirmed the sale. The base fill was 1228, protection 1371 and target 810.
- **ICT-E** uses [four New York M15 bars](CONTRACT.md#four-new-york-quarters) from 07:30 to 08:30. A recovery inside 1200–1350 and a later close at 1400 preceded the base purchase at 1412. At a modeled fill of 1440, only 560 points remained against a requirement of 582. The account stayed flat.

[During the delay](CONTRACT.md#during-the-wait), JEA-C can tolerate a temporary return to the shelf if the bid clears it again by the attempt and the stop and target remain untouched. ICT-E loses eligibility on any return to the crossed edge from the expansion bar's end through entry.

## Three roles for one price

The [shared comparison](CONTRACT.md#three-uses-of-the-far-edge) gives each account its own session and the same funded quotes. Each independently observes 1500 as the far edge. These are outcomes on four constructed paths.

| What happened to 1500 | Only strategy to enter | Why |
| --- | --- | --- |
| Untouched through the decision, no expansion | TM-E | The target remains available |
| Broken before the adverse raid | ICT-D | The required first breach occurred |
| Touched exactly before the raid | None | The touch spends the target and invalidates ICT-E, while ICT-D requires a strict breach |
| Crossed on a strong later close and held | ICT-E | A separate expansion confirms the entry |

The sessions differ. The tape repeats the price pattern once during the London and Judas overlap and again in the New York morning. The tests include a reflected sale during the US–UK daylight-saving mismatch. They establish distinctions between entry rules. They provide no estimate of relative performance.

## Verification

Run from the repository root in the reviewed Ubuntu environment with CPython 3.12.3, SQLite 3.45.1 and S06 time zones.

```sh
sha256sum --strict --check docs/strategy-program/s23/S23.sha256
python3 -I -B docs/strategy-program/s23/verify.py
```

The [17-file manifest](S23.sha256) has SHA-256 `ac38b0bfba9a22a81d86a302de9ed348551af0aec9b522f78fd0ffcf4120e215`. The verifier checks the S22 release chain, pinned research chapters, simulation imports, [15 input fingerprints](CONTRACT.md#reproducible-inputs) and every assigned S04 variant against passing test IDs.

| Tests | Count | Scope |
| --- | ---: | --- |
| [Slowing](../../../tests/program23/test_s23_slow.py) | 9 | Hourly structure, M10 nesting, shelf and reversal |
| [Box](../../../tests/program23/test_s23_box.py) | 14 | Opening, breaches, separate expansion, strength, proof delays and clocks |
| [Timing](../../../tests/program23/test_s23_timing.py) | 8 | Readiness, interim touches, spread, expiry and missing settlement |
| [Accounts](../../../tests/program23/test_s23_accounts.py) | 8 | Both directions and profiles, remaining reward, ordinary stops, gaps and forced exits |
| [Shared edge](../../../tests/program23/test_s23_edges.py) | 7 | London, Judas, New York, two daily differences and incompatible inputs |
| [Restart](../../../tests/program23/test_s23_replay.py) | 3 | Duplicate deliveries, replay equivalence, changed plan and stale tips |
| **Total** | **49** | **14 cases and 40 variants** |

To reproduce the comparison in isolation, run this from the same directory.

```sh
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from forex_demo_lab.program23.expansion_review import contrast
from program23.edge_tapes import MODES, fixture

for mode in MODES:
    match = contrast(*fixture(mode), "base").matches[-1]
    print(mode, match.funded, match.expansion.reason, match.judas.reason, match.london.reason)
PY
```

## Handoff

Seven of eight entry families and 22 of 23 candidates have synthetic implementations. [Sprint 24](../ROADMAP.md#phase-3--complete-the-eight-families) covers TM-C, the last candidate. Test the original block failure, retests in both directions and simultaneous competing origins. Reconcile direction and opportunity keys across TM-B, TM-C and TM-D.

G3 integration remains pending. The [historical data gate](../s03/README.md) remains closed. The short invented histories and two injected nesting checks are documented in the [contract](CONTRACT.md). No historical backtest or automated trading ran. [All earlier work remains parked](../PARKED.md).
