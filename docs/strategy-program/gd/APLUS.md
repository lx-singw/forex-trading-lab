# How Aplus acquired its data

[GD research decision](README.md) · [Broker and credit options](BROKER.md) · [Qualification plan](PLAN.md)

**22 December 2026 · Read-only review.** Aplus gives us a practical engineering pattern and two separate acquisition paths. Its reviewed records do not establish a complete EURUSD and GBPUSD tick archive for P23.

## What the local project establishes

The references below are relative to the sibling `aplus-trading-lab` checkout at `e716f37dbdf1d88a15c1b1c82a392678e87c79a3`. They identify tracked documentation and source lines, so this review can be checked without opening protected data. The review did not run that project's tools or tests, inspect private files, use its access credentials, change its automation or copy its historical data.

| Question | Evidence at the pinned revision | Consequence here |
| --- | --- | --- |
| Where did the broker bars come from? | `README.md` lines 112–121 and 191–202 describe WSL calling a Windows Python bridge to a logged-in easyMarkets MetaTrader 5 terminal. `tools/mt5_export.py` lines 70–110 call `copy_rates_range` for one or several symbols | This is a broker history export. The project also supports TradingView CSV as a backup and synthetic inputs for tests. Those options do not identify the provenance of each historical row |
| What gets cached? | `mktscan/history.py` lines 1–44 and 47–54 request time slices, convert the apparent server offset, trim, deduplicate on the bar index and sort. An extra M1 series uses 60-day chunks. Lines 103–135 keep per-symbol bars and a separate download-time quote | The records carry time, OHLC, volume and spread points. A bid/ask snapshot at download cannot recreate the original two-sided event path. Index deduplication would discard legitimate simultaneous updates if copied to ticks |
| Which symbols are usable there? | `docs/ROADMAP.md` lines 93 and 936–937 describe GBPUSD minutes from 2015 and EURUSD daily history only. The checked broker list in `aplus/data/broker.csv` and code in `aplus/data/_minutes.py` lines 83–99 name XAUUSD, GBPUSD, NDQUSDc and SPIUSDc | The live scanner command in `README.md` line 133 happens to include EURUSD. That does not establish paired historical minute or tick coverage. Neither the actual cache nor a server was probed |
| How is timing treated? | `mktscan/clock.py` lines 25–98 and 108–117 derive shifts from daily break timing across weeks. `aplus/data/_minutes.py` lines 107–127 and 235–260 apply checked correction records and identify gaps | Useful evidence that UTC labels require independent checks. Retrospective break inference and a corrected minute label cannot establish event delivery, original cross-symbol order or what was known before a decision |
| How is access bounded? | `aplus/data/_broker.py` lines 23–66 and 83–125 check file identity, link count, size and a pinned source list. `aplus/data/_minutes.py` lines 129–159 verify an approved byte prefix. `aplus/data/_gate.py` lines 42–85 recheck a release page | Reuse the principles of fixed inventories, exact byte limits and fail-closed checks. P23 additionally needs physical separation before retrieval, independent controls and a durable attempt record. A prefix check cannot authorize an object containing a barred span |
| What did Databento supply? | `README.md` line 225 and `tools/futures_fetch.py` lines 1–17, 35–36, 122–145 and 153–197 describe GLBX.MDP3, `ohlcv-1m` plus `definition`, parent symbols, cost and record estimates, raw DBN preservation, outright contract filtering and a manifest. `aplus/data/_futures.py` lines 29, 44–79 and 190–197 constrain GC, MNQ and NQ contract windows | This path targets gold and Nasdaq futures. The two requested spot pairs are outside that design. Neither a minute bar nor replacing the contracts with currency futures recovers the requested spot quotes |

### How it scaled beyond the four-symbol reader

The four-symbol limit belongs to the checked minute reader. Aplus also designed a daily study across **82 markets, including 46 currency pairs** (`docs/BACKTEST_DESIGN.md` lines 185–188). `run_trend_multi.py` lines 5, 29, 40 and 50 identify the separate D1 cache and currency mappings. A universe of 82 does not certify that every file or day arrived.

- The multi-market downloader in `mktscan/history.py` lines 103–139 groups requests, uses a long bridge timeout, keeps one file per symbol and skips existing files when restarted. It explicitly notes that the terminal can fetch minute history internally while constructing D1. That internal activity does not turn the D1 export into a saved minute or tick archive.
- `tools/mt5_export.py` lines 86–116 loop over symbols, temporarily select them in Market Watch, retry a rates call up to three times and restore prior visibility. This helps explain the scale. P23 forbids changing terminal settings, including temporary selection. Downloads, automatic retries and unverified file reuse would also violate a tightly bounded qualification.
- The acquisition history includes `5a88b21` for caching, `a237313` for the multi-market runner, `68a865f` for M1 on four markets and `3bccb9a` for clock correction. A search of tracked Python and MQL5 changes through the pinned revision found no `copy_ticks_range`, `copy_ticks_from`, `CopyTicksRange` or `COPY_TICKS_ALL` export. That limited finding does not rule out other tools outside the reviewed source.

The acquisition code establishes how these paths work. The roadmap is the source of the inventory claims. No conclusion depends on inspecting file counts, downloaded payloads, account identity or trades. A description of the project's intended broker does not prove the identity of every historical server.

## New prior-knowledge questions

Record both flags against [the existing exposure register](../s31/EXPOSURE.md). These are unresolved workstream overlaps. Neither flag authorizes inspecting the underlying cache or designates every stored day as seen.

| Flag | Instrument and possible reach | Owner and disposition |
| --- | --- | --- |
| AP-EUR | Daily EURUSD use reported, individual dates, readers and outcomes unknown | P and Q must obtain a permitted provenance-only statement of affected windows, strategies, viewers and type of exposure. Do not infer that changing to intraday data restores independence |
| AP-GBP | GBPUSD M1 availability described from 2015. Extent of prior viewing and analysis unknown | D and Q must include peer history, including warmup, examples, clock work, corrections and any earlier results when screening overlaps. Keep every unresolved intersection blocked |

Aplus has its own protected periods and access rules. Preserve them independently of P23's. A release in either workspace cannot release the other. Keep any nonpublic dates, identifiers and underlying evidence in the relevant custodian's control. Only an authorized, sanitized disposition belongs in the P23 register.
