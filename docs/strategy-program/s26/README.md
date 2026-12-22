# Phase 4, Sprint 26 · Conditional reference review

[Program](../README.md) · [Roadmap](../ROADMAP.md#phase-4--controls-comparison-and-independent-acceptance) · [Archive inventory](ARCHIVE.md) · [Compatibility findings](REVIEW.md) · [Ten decisions](coverage.csv) · [Verifier](verify.py)

**22 December 2026 · Sprint 26 complete · 26 of 36 sprints**

**Keep all ten conditional references withheld.** The review found useful agreement on invented examples. Each row still lacks a qualified common input and a verified end-to-end comparison account. No slot was populated with a legacy result or a substitute account.

| References | Decision and decisive limitation |
| --- | --- |
| [T12_D, MR20_D and MIX50_D](REVIEW.md#daily-references) | Three withheld. The archived UTC-day interface cannot represent arbitrary venue closes. Exact midpoint history, sizing and common-account equivalence remain unproved |
| [EWPB_D124 and EW_FULL_V1](REVIEW.md#elliott-references) | Two withheld. Confirmed pivots, expiry and selected execution checks pass. The restricted calendar bridge and full wave state still prevent an equivalent panel |
| [Five trendline references](REVIEW.md#trendline-references) | Five withheld. The frozen plan has no qualified Level Q source or opportunity counts. FXR_M also needs D1 pivots for its target search |

The [inventory](archive.csv) reconciles 23 candidates, 12 incumbents, seven matched variants and ten conditional accounts with 15 earlier decisions that add zero rows. The main comparison still has **42 accounts and 168 planned historical slots**. All 168 remain blocked. The ten wider rows reserve **40 withheld slots**. Their addition would raise the ceiling to 208. The 57 formal questions are unchanged.

## Evidence and limits

P23 used only committed definition metadata, prior P23 registers and invented inputs. The 35 checks cover nine daily, ten Elliott, ten trendline and six cross-program cases. They exercise selected frozen calculations, including individual in-memory transitions. They do not establish full strategy parity, opportunity frequency, profitability, operational readiness or a usable data source.

The first important differences include bid versus midpoint prices, UTC versus venue boundaries, native delays versus the common processing rule and the leverage used in deposit calculations. The [worked paths](REVIEW.md#shared-counterexamples) also show that a small fixture engine can pass a local test and lack capacity for the required study horizon.

No prior project, data collection, broker connection, market file, historical count, backtest or order was started. The [parking instruction](../PARKED.md) still covers Tori and the unfinished Sprint 247 changes. S26 adds test and review files only. It changes no account or admission code.

## Reproduction and handoff

Run in the reviewed Linux environment with CPython 3.12.3, SQLite 3.45.1 and local Git objects. No network data source is required.

```sh
sha256sum --strict --check docs/strategy-program/s26/S26.sha256
python3 -I -B docs/strategy-program/s26/verify.py
```

The [manifest](S26.sha256) binds the registers, detailed reviews, verifier and tests. Its SHA-256 is `e3c8ecd702b9d48b41eecd39188bb18e04a603a57aad5b7e22375aaf4711195f`. The verifier checks the S25 release chain, earlier inventory and availability records, [47 committed source bindings](sources.sha256), exact archive joins, ten row decisions and their named passing tests. S01–S03, S05–S08 and S25 regressions were also run separately.

**S27** can now bring the 42 core accounts together on invented inputs for independent G3 review. Preserve all ten exclusions in coverage. The research lead owns any future comparison proposal. Data and verification owners must resolve source and window evidence at GD in S31 under separate authority. The S26 decision alone admits nothing. Any altered definition or contradictory binding reopens that row's review.
