# P23-S10 · CASH and frozen C00

[Program](../README.md) · [Phase 2](../ROADMAP.md#phase-2--first-complete-comparison) · [Reference contract](CONTRACT.md) · [Reconciliation](RECONCILIATION.md) · [Four-cell ledger](coverage.csv) · [Release checker](verify.py)

**21 December 2026 · Sprint 10 complete · 10 of 36 sprints · G2 pending**

CASH and C00 now run from invented, ordered quotes, clocks and watermarks. CASH remained flat through both cost schedules. C00 matched the original tick reference on the shared demonstration. Its adapted execution used a later quote and included prospective exit costs in open equity.

| Synthetic cell | Native opening mark | Common opening mark | Ending cash in both lanes |
| --- | ---: | ---: | ---: |
| CASH base | $10,000.00 | $10,000.00 | $10,000.00 |
| CASH adverse | $10,000.00 | $10,000.00 | $10,000.00 |
| C00 base | $9,996.59 | $9,995.38 | $10,040.48 |
| C00 adverse | $9,995.80 | $9,993.70 | $10,036.12 |

These figures are hand-checkable results on a constructed accounting path. In a separate rounding example, the original fractional target filled while the common target missed by one point. The remaining common position then stopped across a gap. The [reconciliation record](RECONCILIATION.md) shows why the results can differ, including a second example where the daily loss limit changes the next position size.

## Acceptance and review

Engineering owner E implemented the paired controller and reconciliation. Separate Codex contributors built the committed-source test oracle, the exact native model and the timing tests. Independent reviewer Q (`s10_qa`) checked six source tapes and the final comparison suite. The review found a receipt that could mutate internal history, a missing symmetric price guard and acceptance of unexplained undersizing. Regression tests reproduce all three and now pass. A missed terminal quote also retains protected exposure when the final delivery is a watermark.

The [15 pinned source bindings](../../../tests/program23/native_reference.py) include committed rules, cost files and the reference implementations. **Three classes of floating-point exceptions** remain explicit. The archived implementation can turn a mathematical tie into a signal, decline a 15-point spread or lose one lot step at an exact floor. The program follows the frozen mathematical rules and records the archived observations separately. Parity applies to the reviewed witnesses. No historical equivalence claim follows.

| Checks | Count | Scope |
| --- | ---: | --- |
| [Native](../../../tests/program23/test_s10_native.py) | 9 | CASH abstention, exact features, native C00 decisions, original 019B fills and marks, sizing, fees, gaps, restart and representation exceptions |
| [Clocks](../../../tests/program23/test_s10_clocks.py) | 9 | Both P10 orderings, exclusive expiry, spread, gaps, delayed publications, duplicate and future evidence, terminal liability |
| [Comparison](../../../tests/program23/test_s10_comparison.py) | 15 | Both costs, independent step floors, entry and exit sides, daily room, fractional levels, forced exits, unchanged CASH and deliberately incorrect results |
| [Durability](../../../tests/program23/test_s10_replay.py) | 5 | All four cells reopened during context, processing and exposure, replay conflicts, damaged storage and failed settlement |

All **38 Sprint 10 checks passed**. The S04 register has no original educator case due in S10. Acceptance comes from [the control register](../COMPARATORS.md), [P10](../s02/PRIORITY.md) and the `cash`, `common`, `hour` and `grid` entries in [the adaptation ledger](../s02/adaptations.csv). The 356 source assignments remain unchanged.

## Reproduce

Run from the repository root with the reviewed Ubuntu environment, CPython 3.12.3, SQLite 3.45.1 and the frozen Git objects available locally.

```bash
sha256sum docs/strategy-program/s10/S10.sha256
sha256sum --check docs/strategy-program/s10/S10.sha256
python3 -I -B docs/strategy-program/s10/verify.py
```

The [15-file release manifest](S10.sha256) has SHA-256 `f6cee5e521447f4a27587d56ddcd7078a9a9e93e0a58c39427656ea0e5eda2f6`. It extends [G1](../s09/G1.md) at `654e7b242a155cf215d55d612f6adc7461f59847`. The verifier checks the release chain, runs native tests before the adaptations and recomputes the four-cell ledger. Detailed journals stay in disposable private directories.

**Next is S11.** Implement JEA-A end to end and compare it with CASH and adapted C00 on one invented calendar under both costs. G2 requires all six reconciled paths. No market data, operational work, deployment or trade is authorized. The [historical evidence block](../s03/ELIGIBILITY.md) and [parking decision](../PARKED.md) continue, including Tori and the unfinished local Sprint 247.
