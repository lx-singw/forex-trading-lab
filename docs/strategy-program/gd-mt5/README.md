# easyMarkets MT5 · Demo and real account evidence

[Program](../README.md) · [Gate decision](../s31/GD.md) · [Previous review](../gd/README.md) · [Timing and retrieval](TIMING.md) · [Review index](GD-R2.sha256)

**22 December 2026 · P23-GD-R2 · GD remains blocked.** The bridge confirmed each connected account type in turn on one terminal. We checked the same server cache under both sessions. There was no common monthly tick file label for EURUSD and GBPUSD. The broker's earliest retained tick for each symbol and account remains unknown.

## What the terminal established

| Requested account | Actual connected type | Instrument | Local monthly tick labels (TKC) | Earliest and latest annual bar labels (HCC) |
| --- | --- | --- | --- | --- |
| Demo | DEMO | EURUSD | None found | 1971 and 2026 |
| Demo | DEMO | GBPUSD | December 2026 only | 1993 and 2026 |
| Real | REAL | EURUSD | None found | 1971 and 2026 |
| Real | REAL | GBPUSD | December 2026 only | 1993 and 2026 |

The table repeats two server-level observations across the two sessions. It does not establish who populated the files, identical feeds, account entitlements, continuity between labels, a first or last quote, or even that a particular file contains a usable record. A missing file leaves server history open. The [reserved December label](../s31/EXPOSURE.md) remains excluded. No file was opened to check it.

The long bar history labels help explain why [Aplus could request large histories](../gd/APLUS.md). Its batch and time-slice code establishes a path to bars. Neither its downloads nor these labels certify paired bid and ask ticks.

## Scope and method

- The owner's follow-up permitted an easyMarkets metadata check on both already authenticated account types. The user made the real session active between checks. This was a new operation after GD-R1. S31 and GD-R1 remain unchanged.
- One existing responsive Windows easyMarkets terminal matched. The local bridge was version 5.0.6231, terminal build 6410. The probe targeted the running executable, checked that the connection and installation matched and read the [actual trade mode](https://www.mql5.com/en/docs/constants/environment_state/accountinformation) twice per connection check. The demo session also had a server label containing “Live”. We used the server match only to locate the cache. Real mode was confirmed before and after its directory check.
- The bridge used [initialize](https://www.mql5.com/en/docs/python_metatrader5/mt5initialize_py), [terminal information](https://www.mql5.com/en/docs/python_metatrader5/mt5terminalinfo_py), [account information](https://www.mql5.com/en/docs/python_metatrader5/mt5accountinfo_py) and [shutdown](https://www.mql5.com/en/docs/python_metatrader5/mt5shutdown_py). The API returns broader objects in memory. Only the necessary checks and sanitized conclusions were retained. No credentials were supplied, no account identifiers recorded and no account change requested via the API. Initialization can launch a terminal. Do not automate reconnection or run this as a background check.
- The installation mapping identified one matching data directory. Under that server's `ticks` and `history` branches both exact symbol directories existed. We checked ordinary monthly `YYYYMM.tkc` and yearly `YYYY.hcc` filename labels, rejecting reparse points. A limited search for common name variants yielded no additional candidate. No `ticks.dat` was found for either symbol. The matching tester server folder was absent in the checked data and installation locations. This was a scoped check, with no claim about other machines, standalone agents, remote storage or other aliases.
- We did not request observations, timestamps, bars, symbols with prices, reports, statements, journal contents or counts. No market file contents, sizes, hashes, timestamps or samples were used. No chart, history request, strategy test, order call, terminal settings change, compilation or deployment was initiated. An already running terminal may do its own background work. These checks cannot attest to its earlier or concurrent behavior.

## Decision and next evidence

| [Open requirements](../gd/proofs.csv) | Result of this check |
| --- | --- |
| A01–A03 · Scope, rights, prior knowledge | Metadata permission only. No replay license, scoped historical grant or exposure clearance. Preserve both Aplus flags |
| A04–A06 · Physical bounds, isolation, custody | No dates assigned. Standard synchronization can cross reserved windows. Shared storage cannot demonstrate independent custody or a one-use grant |
| A07–A10 · Calendars, clocks, costs, pairing | No dated contract and cost history or verified session conversion. Standard tick fields lack original independent arrival and cross-pair finality evidence. Affects every primary account and the additional ICT-H filter |
| A11–A12 · Horizon and capacity | No common 120 eligible prior weeks, longer required lookbacks, three complete development years, two later untouched years or settlement tail proved. [Scale limits](../gd/CAPACITY.md) remain |
| Q01–Q07 · Observation checks | Development checks unrun. Validation metadata only, observation checks deferred to an authorized S35. Unknown coverage cannot be scored as zero |

**Stop the ordinary MT5 export route for the frozen study.** Even complete server tick histories would leave a [timing ambiguity](TIMING.md). Keep the separate direct archive question open for both [R01 and R02](../gd/routes.csv). The decisive question for easyMarkets is whether documentation exists for a physically bounded, paired quote archive with original event and independent receiver timestamps, ordered delivery, loss controls and replay rights. Ask for a retention schedule per account class and symbol, including the origin of any pre-launch backfill. The [broker inquiry](../gd/REQUEST.md) remains unsent.

Only a new submission under the [qualification plan](../gd/PLAN.md) can change the decision. No counts, backtest, protected access or smaller panel released. No support inquiry, history request or credit use. [Earlier work stays parked](../PARKED.md). [Automated trading is prohibited](../../../AGENTS.md), including on demo. No strategy has demonstrated an edge under this program.

Q separately reviewed the written evidence, timing cases and scope and concurred with keeping GD blocked. Q did not access the terminal or independently attest to private observations. The [208 cell decisions](../s31/cells.csv) remain unchanged, with 168 blocked and 40 withheld.

## Reproduce the offline checks

Use the [S31 environment](../s31/README.md) from the repository root.

```sh
sha256sum --strict --check docs/strategy-program/gd-mt5/GD-R2.sha256
python3 -I -B docs/strategy-program/gd-mt5/verify.py
```

The [verifier](verify.py) checks the frozen GD-R1 decision and runs the invented timing example. It has no terminal or market input. It cannot independently repeat the dated observations above. No private snapshot or executable terminal probe is distributed.
