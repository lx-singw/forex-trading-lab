# S27 · Independent cash and equity checks

[Coverage](coverage.csv) · [S04 case register](../s04/shared.csv) · [Ledger](../../../tests/program23/g3_ledger.py) · [Cash tests](../../../tests/program23/test_s27_cash.py)

The five cases cover 17 named checks. The audit uses invented EURUSD observations and common-account receipts. The [S01 source fingerprints](../s01/sources.sha256) bind the original execution tables. Both cost profiles use the same price drawings.

| Source and named checks | Test in `CashTests` | Evidence |
| --- | --- | --- |
| [CL/V02](../../comlucro/VERIFICATION.md) 01–03 | `test_cl_v02` | CL-A, B and C. Buy and sell. Half exits before Wednesday rollover. Target or original stop on the remainder. 24 paths. |
| [JEA/V02](../../jeafx/VERIFICATION.md) 01–02 | `test_jea_v02` | A through D in each direction, held over Wednesday rollover. Stop or target. 32 paths. |
| [JEA/X08](../../jeafx/EXECUTION.md#4-independent-pencil-calculations) 01–04 | `test_jea_x08` | Four USD 25 examples, eight risk rows. A and B use limits. C sells and D buys at slipped market prices. 16 paths. |
| [TM/X09](../../trader-mayne/EXECUTION.md#5-independent-pencil-calculations) 01–05 | `test_tm_x09` | All 20 buy and sell rows for A through E. Reprice A and E before sizing. 40 paths. |
| [ICT/X10](../../ict/EXECUTION.md#4-thirty-two-independent-arithmetic-checks) 01–03 | `test_ict_x10` | All 32 rows for A through H. Mirror bids, rebuild the ask and reprice D, E and G. 64 paths. |

## What is independent

The [cash tests](../../../tests/program23/test_s27_cash.py) pass a published intent and raw quotes to S08. For each of the 60 source rows, fresh accounts separately encounter a normal stop and the objective. Expected prices and cash never enter the simulator. Mayne and ICT specify both outcomes. JeaFx specifies distance, unit loss, volume and planned loss. Its objective proceeds are computed separately from the original card levels. The 56 overnight paths add split and full liquidation examples. These 176 short paths isolate execution, with separate chart tests covering signal formation.

The [audit](../../../tests/program23/g3_ledger.py) also accepts complete candidate and control histories, including warmup. It trusts the chart's choice of intent, admission or withdrawal and its deadlines. It compares delivered observations with the input tape, checks the prior balance and ticket, then derives accepted order levels, affordability, quote crossings, protection, fills and closing cash. An active limit gets its frozen price and quantity even when the crossing quote moves through its stop. Stops use the executable side with slippage. Caps settle before a later clock exit. The audit also checks the C07 and C08 one-time change to residual protection.

All postings use integer thousandths of a dollar. Ratios and budget comparisons keep exact fractions. One point on a 0.01 lot step is 10 thousandths. At ten times leverage, margin in thousandths per step equals the integer entry price. The checker searches down from 100 steps for a quantity fitting both cash and risk, using even steps for a split. It reconstructs booked commissions, gross proceeds, overnight debits, remaining margin, free funds, open liquidation value after slippage and unpaid fees, the daily pause, equity peaks, maximum drawdown, duration and recovery. Every due UTC boundary and every delivered state must agree. Settlement must end flat with equity equal to cash and no unresolved incident.

## Checks on the calculations

- JeaFx A–D use 0.22, 0.31, 0.16 and 0.10 lots under base costs. Adverse costs give 0.21, 0.29, 0.15 and 0.09 lots. The market distances for C and D move from 143 and 233 points to 146 and 236 points.
- JeaFx D buys at 1282 in the base example. After 0.90 USD of Wednesday financing and 0.70 USD round-trip fees on 0.10 lots, the two separate outcomes are +80.20 USD and −25.10 USD. Financing alone takes this ordinary stop beyond the planned USD 25 budget.
- The split witness carries 0.11 of the original 0.22 lots through midnight. The base long debit is 0.99 USD and the base short debit is 0.495 USD. Rounding to cents at booking would corrupt the short ledger.
- `test_corrupt_receipts` rejects a wrong quote identity, fill price, posted fee, one-cent change in open equity, altered peak, missing midnight debit, changed drawdown and omitted receipt. An identical repeated delivery with no posting remains valid.

These checks apply to the invented common accounts and the stated price grid. Native-control differences have separate evidence. Actual market liquidity, gap size and financing remain unknown. The examples establish no return estimate or loss guarantee.
