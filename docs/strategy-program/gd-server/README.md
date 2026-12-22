# easyMarkets server history and the Aplus downloads

[Program](../README.md) · [GD decision](../s31/GD.md) · [Account checks](../gd-mt5/README.md) · [Aplus source review](../gd/APLUS.md) · [Review index](GD-R3.sha256)

**22 December 2026 · P23-GD-R3 · Transfer untested.** The remote history available to these accounts is unknown. No tick request was sent. The owner chose to keep the [support inquiry](../gd/REQUEST.md) unsent and record the limits. No inference about the broker's response, history quality or available years follows.

## Server evidence beyond the cache

| MT5 class verified in GD-R2 | Symbol | Earliest downloadable bid/ask tick | Server transfer in GD-R3 |
| --- | --- | --- | --- |
| Demo | EURUSD | Unknown | Untested |
| Demo | GBPUSD | Unknown | Untested |
| Real | EURUSD | Unknown | Untested |
| Real | GBPUSD | Unknown | Untested |

The two classes shared the same server cache in GD-R2. Those checks did not establish two distinct servers, account-specific permissions or which account fetched any file. We did not reopen the terminal or inspect its cache for this review. The [broker's Australian MT5 page](https://www.easymarkets.com.au/mt5-platform/) explicitly advertises over 20 years of downloadable history. It gives no resolution or entitlement for any row here.

**Why a historical end date is insufficient.** Inspection of the installed Python bridge 5.0.6231 without initialization found two public tick history functions. [`copy_ticks_from`](https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksfrom_py) limits returned records by count. [`copy_ticks_range`](https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py) selects by date. Both return observations. `COPY_TICKS_INFO` selects quote changes. No public retention-only call surfaced.

[Native range bounds](https://www.mql5.com/en/docs/series/copyticksrange) constrain the returned ticks. MetaQuotes separately describes [synchronization](https://www.mql5.com/en/book/applications/timeseries/timeseries_ticks_mqltick) for both native tick calls from the oldest requested date through the present if local history is missing. The Python interface supplies no narrower transfer guarantee. A one-tick limit or local filtering would leave the underlying transfer unbounded by the requested end.

On the review date, that possible transfer reaches the [reserved November–December 2026 band](../s31/EXPOSURE.md) from any earlier start. Even the less restricted parts of 2024 have only a development ceiling. No assigned test day or independently bounded retrieval was established. This prevents the download check independently of whether the ticks would later pass GD.

- The [tester journal documentation](https://www.metatrader5.com/en/terminal/help/algotrading/tester_journal) describes real ticks within test dates. It also describes wider symbol-history preparation and possible cross-rate synchronization. A fresh terminal or tester is no guarantee against extra retrieval.
- The [MT5 chart tool](https://www.metatrader5.com/en/terminal/help/mcp_and_ai/capabilities) returns historical prices and volume. [Broker server and manager interfaces](https://www.metatrader5.com/en/brokers) are administrative integrations. We have no evidence of a retail catalogue or a separate export entitlement through those interfaces.

## What Aplus documented

**Aplus downloaded candles and separately recorded a latest quote.** Tick volume tells us how many price updates occurred within a candle. It does not preserve their prices or order. We found no evidence of a historical tick download for either pair.

The read-only recheck used tracked source and acquisition notes at Aplus revision `e716f37`. No Aplus code was executed and no private cache, broker session or generated report was opened. Source references below are relative to that repository.

| Source | Finding |
| --- | --- |
| `docs/BACKTEST_DESIGN.md` lines 47–49 and `docs/ROADMAP.md` lines 93 and 936–937 | The design records GBPUSD minute candles from 2015. The roadmap describes EURUSD as daily only. These are prior project records, with no guarantee of current server availability |
| `tools/mt5_export.py` lines 70–116 and `mktscan/history.py` lines 15–55 and 103–135 | WSL used a Windows Python bridge to logged-in MT5. It called [`copy_rates_range`](https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesrange_py) for candles, sliced M1 history into 60-day requests and wrote per-symbol files. Multi-symbol jobs could resume and skip saved files |
| `tools/mt5_export.py` lines 42–56, 77–83 and 103–112 | Each historical row has a bar timestamp, OHLC, [tick volume](https://www.metatrader5.com/en/terminal/help/indicators/volume_indicators/volumes) and spread in the range export. A separate [`symbol_info_tick`](https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfotick_py) returns the latest quote. The single-symbol history command keeps its time. The batch command also returns current bid and ask |
| `aplus/journal/mt5.py` lines 143–172 | The journal looks up orders and deals. Those records do not reconstruct a market quote stream |
| `tools/futures_fetch.py` and `aplus/data/_futures.py` | The separate [Databento route](../gd/APLUS.md) targets minute futures data for gold and Nasdaq. It supplies no evidence about either easyMarkets FX pair |

A search of locally available Git history across Python, MQL and common script and native source extensions found no conventional MT5 tick-copy calls, `MqlTick`, `OnTick` or `.tkc` reader. This cannot exclude unrelated tools or an external feed. The December GBPUSD filename seen in GD-R2 cannot be attributed to Aplus.

**What the smallest interval can support.** Separately cleared M1 candles can help test bar construction and some closed-candle signals. The Aplus minute evidence covers only GBPUSD of the two. EURUSD daily candles cannot supply intraday entries. A bar-based exercise would require its own scope, explicit timing and fill assumptions and separate reporting. No existing study was resumed and no substitution was made.

The [invented example](verify.py) holds a long position with a stop at 98 and a target at 102. Bid paths `100 → 102 → 98 → 101` and `100 → 98 → 102 → 101` have the same minute OHLC, tick count, spread and last quote. One touches the target first and the other touches the stop first. This illustrates missing order only. It makes no fill or loss guarantee. Original cross-pair timing is a [separate problem](../gd-mt5/TIMING.md).

## Evidence needed to change the answer

A documented, account-specific retention schedule could establish advertised dates. Actual transfer evidence would require a permitted nonprotected interval, guaranteed physical limits including background requests and a broker receipt distinguishing a fresh server response from cache reuse. Keep the classes and symbols separate. Success in one interval establishes only that interval. A timeout, empty result, unavailable entitlement and unsupported date must remain distinct.

GD stays blocked before S32. No validation observations, paid requests, automation or trades. [All previous work stays parked](../PARKED.md). The [offline check](verify.py) verifies the policy overlap and the candle example only. It cannot certify remote history.

```sh
sha256sum --strict --check docs/strategy-program/gd-server/GD-R3.sha256
python3 -I -B docs/strategy-program/gd-server/verify.py
```
