# P23-S11 · JEA-A versus CASH and C00

[Program](../README.md) · [Gate G2](G2.md) · [Reconstruction and daily differences](CONTRACT.md) · [Six-cell ledger](cells.csv) · [Case map](coverage.csv) · [Release check](verify.py)

**21 December 2026 · Phase 2 closed · 11 of 36 sprints complete · G2 passed for synthetic work**

JEA-A now derives a four-hour entry and a daily target directly from ordered bid and ask quotes. The simulator follows the first visit through reservation, fill, protection, exit and settlement. All six independent accounts used the same 793 invented quotes and 86 finality messages. Every account started with USD 10000.

| Common account | Wednesday equity | Thursday equity | Friday equity | Net USD |
| --- | ---: | ---: | ---: | ---: |
| CASH base | 10,000.00 | 10,000.00 | 10,000.00 | 0.00 |
| CASH adverse | 10,000.00 | 10,000.00 | 10,000.00 | 0.00 |
| C00 base | 9,926.97 | 9,924.45 | 9,926.67 | −73.33 |
| C00 adverse | 9,928.50 | 9,925.20 | 9,927.07 | −72.93 |
| JEA-A base | 9,958.42 | 9,958.42 | 9,958.42 | −41.58 |
| JEA-A adverse | 9,959.05 | 9,959.05 | 9,959.05 | −40.95 |

At delivery 719 the bid touched 1080 while the ask stayed at 1090. The buy remained unfilled. In the main path the next ask reached 1080 and the following quote jumped through protection. The base loss exceeded the planned 24.20 by 17.38. Higher adverse costs reduced size from 0.22 to 0.21 lots, explaining the smaller loss. In a second path the bid bounced to 1081. The order retired and a later crossing could not restore it.

C00 took three trades. The [native reconciliation](CONTRACT.md#c00-bridge-to-the-frozen-reference) explains the 0.13 difference between the original adverse reference and the common account. CASH made no trades. These deliberately constructed paths test mechanics. They establish no market advantage, win rate or ranking.

## Verification

| Checks | Count | Evidence |
| --- | ---: | --- |
| [Geometry](../../../tests/program23/test_s11_zones.py) | 8 | K and P timing, first break, base and gap boundaries, opposing zones, protected pivot, provenance |
| [Context](../../../tests/program23/test_s11_context.py) | 7 | Finite warmup, pre-publication visits, lost direction, no inherited setup, missing finality and unresolved exposure |
| [Execution](../../../tests/program23/test_s11_direct.py) | 10 | Bid and ask sides, short translation, activation, expiry, gap, bounce, duplicate, fees and carry |
| [Comparison and recovery](../../../tests/program23/test_s11_matrix.py) | 9 | Frozen parity, six cells, 18 closes, paired daily changes, reversed batch, changed suffix, durable conflict and unresolved liquidation |

The 34 checks cover all 13 assigned S04 cases and 41 variants. The verifier first repeats nine native reference checks. [G2](G2.md) records independent review, capacity, release conditions and limitations. The [six-week panel](CONTRACT.md#registration-and-limits) has only the synthetic context required for this demonstration. Historical qualification and the full study warmup remain outstanding.

## Reproduce

Run in the repository root with the reviewed Linux environment, CPython 3.12.3, SQLite 3.45.1, S06 timezone files and original Git objects available locally. The journals use private temporary directories and are removed after the checks.

```bash
sha256sum docs/strategy-program/s11/S11.sha256
sha256sum --check docs/strategy-program/s11/S11.sha256
python3 -I -B docs/strategy-program/s11/verify.py
```

The [14-file inventory](S11.sha256) has SHA-256 `46d75e2c09a2151e5dc7e9f890c7d1124c75fc14ad5ef7a275cb526292ad6428`. It extends [S10](../s10/README.md). The checker binds the archived rules, prior releases, code, fixture, gate decision and expected receipts.

**Next is [Phase 3, S12](../ROADMAP.md#phase-3--complete-the-eight-families)** for ICT-C and delayed C+1h on invented inputs. [Earlier work stays parked](../PARKED.md), including Tori and local Sprint 247. The [historical evidence block](../s03/ELIGIBILITY.md) continues. No operational or trading activity is released.
