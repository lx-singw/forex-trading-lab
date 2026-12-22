# Phase 4, Sprint 27 · Core integration and G3

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-4--controls-comparison-and-independent-acceptance) · [Gate decision](G3.md) · [42 accounts](accounts.csv) · [Panel contract](CONTRACT.md) · [70 checks](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · 27 of 36 sprints complete · G3 passed for invented inputs only**

All 42 accounts settled under both cost profiles. One shared interval gave 84 account paths and 192,132 primary account deliveries. The [ten conditional references](../s26/coverage.csv) remain withheld. The 23 strategies remain 23 separate research candidates across eight entry families. No new candidate or test of performance was added.

| Question | Observed evidence |
| --- | --- |
| Did everyone see the same opportunity to act? | Each account saw the same 31 funded EURUSD deliveries and identical start, entry cutoff, liquidation and endpoint. [Four declared warmups](CONTRACT.md#one-master-four-history-windows) preserve the common suffix inside S05's capacity. H alone also consumed a separate GBPUSD stream |
| Which accounts actually traded? | Ten hourly accounts bought once each per cost on the common tape. CASH, C03 and the 30 educator accounts stayed flat. Separate [active witnesses](PREFIX.md) gave the 30 educator accounts 32 entries per cost. A reversion activated C03. These paths cannot be pooled or ranked |
| Could one trade change another account? | [Execution stress](../../../tests/program23/test_s27_isolation.py) compared every receipt in serial and interleaved runs at the same cost. Withholding CL-A margin changed only CL-A. A wide first quote caused 41 rejections without retries |
| Did the controls agree? | The [frozen checks](../../../tests/program23/test_s27_parity.py) matched the original native traces on the tested inputs. The [reconciliation](CONTRACT.md#hand-reconciliation) explains clock, price, deposit, mark and daily-room differences. Known binary threshold exceptions remain documented |
| Can the ledgers be reproduced? | [Independent accounting](LEDGERS.md) checks exact postings and marks on the integrated and active paths, plus 176 targeted stop, objective and overnight paths. Eight corrupted financial or identity examples failed their checks |
| Can the same move count twice? | [Opportunity checks](FUNNELS.md) separate observation, account, position and cash. They retain skipped and unfilled opportunities, including a comparison where the ranking by cash per fill reverses when every eligible parent counts |
| Could later data alter an earlier decision? | [Prefix tests](PREFIX.md) changed later observations and unfinished bars while preserving earlier receipts. Two tapes with identical candles and different proven update order led to different eligibility. An unresolved peer time tie blocks comparison |

The [G3 review](G3.md) covers 333 cases and 975 variants. This sprint resolves 21 cases and 70 variants with 38 tests. The remaining 23 study cases with 87 variants are due in S28–S30. [G4](../GATES.md) still requires both artificial partitions, the complete rehearsal and independent reproduction. The [historical screen](../DATA.md) remains closed. No historical backtest, validation read, deployment or trading took place. All [earlier work](../PARKED.md) stays parked.

## Reproduce the evidence

Use the reviewed Linux environment with CPython 3.12.3, SQLite 3.45.1 and the local Git objects for the native definitions. From the repository root run

```sh
sha256sum --strict --check docs/strategy-program/s27/S27.sha256
python3 -I -B docs/strategy-program/s27/verify.py
```

The [manifest](S27.sha256) binds 23 files. Its SHA-256 is `90ca0e1b7d0bae9551a46d5494d00fd59fac28b35902336a6240ca2ae176fadd`. The verifier checks the inherited release chain, joins the account records, follows cumulative case assignments to named tests and runs the complete S27 suite. The 26 earlier verifiers ran separately. To repeat them use the same Python invocation with the corresponding numbered sprint directory. These checks use invented observations, pinned definitions and prior metadata. Leave all data readers disabled.

**Next is S28** under Phase 4. Build the statistical reference and report generator from invented ledgers. Preserve the 57 questions, the ten withholding decisions and all earlier exclusions.
