# Native reference and adaptation review

[Sprint 10](README.md) · [Frozen control inventory](../s01/controls.csv) · [Approved adaptations](../s02/adaptations.csv) · [Runtime contract](CONTRACT.md) · [Four synthetic cells](coverage.csv)

**21 December 2026 · Accepted for invented S11 integration only.** The review distinguishes the committed binary implementation, the same native rules calculated exactly and the adapted common account. This distinction matters at equalities and lot floors. The examples below test the implementation. They do not estimate returns.

## Native behaviour first

The [reference checks](../../../tests/program23/test_s10_native.py) verified the 115 CASH decision for all 27 combinations of buy, sell and abstention. C00 checks used the committed 008 decision and 019B tick path with both 003 profiles. They include sparse histories, both sides, prior and current equality, a previous-close gap, insufficient size, skipped openings, spread rejection, target overshoot, stop gap, Wednesday financing, pause, native checkpoint restoration and final settlement.

The comparison uses exact integer points, lot steps and rational USD. The original Python implementation represents prices as binary floats. Only when projecting an archived numeric field for comparison do the tests allow an absolute difference of at most `1/1,000,000,000` in the field's unit. Discrete side, eligibility, quantity and event order have no tolerance. The original loss comparison's explicit USD epsilon remains in the exact native lane. The common book uses exact equality at its threshold.

### Classified differences in the archived implementation

| Boundary | Frozen CPython 3.12.3 observation | Exact rule and disposition |
| --- | --- | --- |
| Current SMA equality | With the 51 closes `[110001, 110003] + [110000] × 29 + [110002] + [110000] × 19`, the stored current price difference is positive by 2⁻⁵². The original buys. The mirror sells | Previous difference −1/50 point then exactly zero. Both exact directions abstain at the tie |
| Spread at 15 points | Bid 110001 and ask 110016 become about 1.500000000000945 pips. The original declines | Exactly 15 points passes the spread check |
| Step floor | Fourteen 58-point ranges in base or 55-point ranges in adverse produce a stop fractionally above 116 or 110. The original takes 19 steps | In each example the planned one-lot loss is exactly USD 125. At USD 25 risk, 20 steps are affordable |

These are reproducible representation exceptions. They are explicitly tested as differences and excluded from the matched-parity claim. The S02 exact comparison rules govern the program. No archived source was edited and no tolerance was used to relabel a different decision as a match.

## Four reference cells

The [fixture](../../../tests/program23/control_tapes.py) contains 234 deliveries. It constructs 201 H1 bid bars and two funded hours, including a Wednesday midnight transition. Its S05 ordered input digest is `be91b06f74da8bb6a79b9a13d1e2dcbde59eebff75ccb50305f765d57ddd59cd` for all four rows. The [coverage file](coverage.csv) includes separate plan digests, stage counts, expected settlements and named checks. Each native C00 path was cross-checked against the frozen implementation on the same source ticks.

| Account and cost | Steps | Fill → target | Gross USD | Fees USD | Carry debit USD | End USD |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| CASH base | 0 | — | 0 | 0 | 0 | 10,000.00 |
| CASH adverse | 0 | — | 0 | 0 | 0 | 10,000.00 |
| C00 base | 22 | 111080 → 111280 | 44 | 1.54 | 1.98 | 10,040.48 |
| C00 adverse | 21 | 111083 → 111283 | 42 | 2.10 | 3.78 | 10,036.12 |

The **first difference** for C00 is timing. The source opening is delivery 230 at `t` with bid/ask 111068/111078. The watermark is delivery 231 at `t + 100 ms`. The common fill is delivery 232 at `t + 2,101 ms`. Both entry observations have the same price. Fourteen ranges sum to 700 points, so both distances are 100. On the base path USD 25 divided by USD 109 per lot permits 22 steps. The adverse denominator is USD 115 and permits 21. Both accounts settle on delivery 233 after the financing charge. Delivery 234 proves finality.

The next difference is the pre-trigger mark. Native base marks USD 9,996.59. Common base reserves another USD 0.44 of exit slip and USD 0.77 of closing fees, marking USD 9,995.38. Adverse marks are USD 9,995.80 and USD 9,993.70. Those differences carry into the next day's **pre-charge** references. On a target trigger both methods cap the realized fill at the target and book the exit fee once. Equal ending cash does not imply identical daily returns or drawdown.

## Reconciliation by rule

| S02 rule | Preserved behaviour and observed difference | Evidence |
| --- | --- | --- |
| `cash` | Same dates and USD 10,000. Every mark stays flat, including midnight. No order path, interest, fees, trade ratios or fictitious trades | [CASH and comparison tests](../../../tests/program23/test_s10_comparison.py) |
| `hour` | Same completed H1 bids, exact 20/50 rule and 201-hour minimum. Publication and processing move the attempt. A change from 10 to 16 spread points loses an entry, the reverse gains one. An eligible later quote cannot retry a rejection | [Clock tests](../../../tests/program23/test_s10_clocks.py) |
| `hour` and P10 | The next full contiguous H1 is mandatory. Busy on its opening consumes that crossover even when a stop on the same quote frees the account before the watermark. A later opposite signal never reverses a holding. Both proof orderings and an actual scheduled closure are tested | [P10 priority](../s02/PRIORITY.md) and [clock tests](../../../tests/program23/test_s10_clocks.py) |
| `grid` | Native `S/7` stays fractional. Round the positive distance up once before sizing, then double it for the target. A sum of 701 makes the common distances 101 and 202, in both directions. Preserve the symmetric entry floor using the applicable distance | [Comparison checks](../../../tests/program23/test_s10_comparison.py) |
| `common` prices and costs | Observed spread enters through the sides once. Actual 003 base/adverse slip is 2/5 points, commission 7/10 USD per lot, daily long debit 3/6 and short 1.5/3. Both use 10:1 leverage. No voting account spread floor or 30:1 margin rule. A short can stop solely on an ask jump | [Native oracle](../../../tests/program23/native_reference.py) and [comparison checks](../../../tests/program23/test_s10_comparison.py) |
| `common` capacity | Both include margin and opening fee and round down to whole 0.01 lots. Entry at 150012 with 20-point distance limits size to 66 steps by margin. Common risk also respects remaining room. A 1% loss latches the pause while existing protection stands | [Funding rules](../s07/CONTRACT.md) and [comparison checks](../../../tests/program23/test_s10_comparison.py) |
| `common` equity and days | Native marks an untriggered position without prospective exit slip or closing fee. Common marks include both. Native catches up elapsed swaps on an observed day change. Common processes every UTC boundary, including while closed. A midnight proof can reset a pause after the last native quote | [019B path](../../../src/forex_demo_lab/program23/native_hour.py) and [day checks](../../../tests/program23/test_s07_days.py) |
| `common` termination | Native closes survivors on the final observed quote. Common closes at the first eligible quote in a predeclared interval after honoring protection. A shifted entry and earlier close produce net USD 6.82 native versus USD 0.22 common. Missing settlement retains 22 protected steps, unknown equity and no completion | [Replay checks](../../../tests/program23/test_s10_replay.py) |
| All four rules | A restart during warmup, during processing or while holding reproduces the corresponding uninterrupted results. Changed inputs, damaged evidence and conflicting redelivery block completion. No code, settings or market files from a parked checkout are opened by the runtime | [Durable wrapper](../../../src/forex_demo_lab/program23/control_replay.py) |

### Two independent examples where the conclusion changes

**Rounding changes an exit.** With `S = 519`, native risk distance is `519/7` points and the common distance is 75. An executable move of 149 points reaches the native limit of `1038/7` but misses the common target of 150. The following quote gaps through the common stop. Base size moves from 30 to 29 steps. The native trade nets `2967/70` USD while the common trade loses USD 54.81. Adverse size moves from 28 to 27, with net results of USD 38.72 and −53.46. This is a constructed discontinuity. Neither stop is a maximum-loss guarantee.

**One loss changes the next trade.** A first long loses USD 89.98 after costs, leaving USD 9,910.02 against a USD 10,000 reference. The next genuine crossover sells with a 148-point stop. Native risk is USD 24.77505. Common risk is limited to USD 10.02. At USD 157 ordinary loss per lot these permit 15 and six steps. The two accounts finish at USD 9,906.87 and USD 9,908.76. A deeper first gap instead triggers the day pause and blocks both new entries.

## Status outside this fixture

The [S03 coverage table](../s03/coverage.csv) remains authoritative for development and validation. CASH and C00 each have two costs across two historical partitions. All eight historical cells remain blocked. No missing account was inserted as cash. The examples here use only invented context, source clocks and prices. They establish no trading edge and retire no requirement for G2 or data admission.
