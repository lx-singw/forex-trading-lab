# How much can MT5 tell us about historical timing?

[Account checks](README.md) · [Exposure](../s31/EXPOSURE.md) · [Quality](../s31/QUALITY.md) · [ICT-H contract](../s20/CONTRACT.md)

**Review date 22 December 2026.** We found no documented way to query the earliest retained tick for each easyMarkets account and symbol while guaranteeing both zero observation access and zero history synchronization. The remote answer is unknown. Three different dates matter.

| Question | What we can establish |
| --- | --- |
| How far back are there local file labels? | [Yearly HCC](https://www.mql5.com/en/docs/series/timeseries_access) stores minute bars. [Monthly TKC](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation) is for ticks. The [tester documentation](https://www.metatrader5.com/en/terminal/help/algotrading/tester_journal) associates a six-digit TKC name with a specific month. A [separate tick file](https://www.metatrader5.com/en/terminal/help/start_advanced/structure) can also exist. No directory label proves completeness |
| How far back can the broker deliver bid and ask updates? | [easyMarkets MT5](https://www.easy-markets.com/int/en-za/platforms/mt5/) advertises more than 20 years of historical data. Its [MT5 launch announcement](https://www.easy-markets.com/int/about/company/easymarkets-launches-mt5-with-variable-spreads/) is dated 10 May 2022. Earlier history is possible. Establish its origin, backfill method, revisions and actual contemporaneous receipt records. The [demo explanation](https://www.easy-markets.com/int/en-za/learn-centre/mastering-self/trading-live-vrs-trading-demo/) does not promise historical parity. Regional pages can redirect and cannot establish account-specific terms |
| When did each decision become knowable? | [MqlTick](https://www.mql5.com/en/docs/constants/structures/mqltick) contains update time in seconds and milliseconds, side values and flags. The two time fields describe the same update. A separate original receive time, its uncertainty, a common sequence and proof that all earlier events have arrived are missing. Export time cannot supply them |

## Why we stopped before a historical request

| Proposed shortcut | Evidence and decision |
| --- | --- |
| Use the earliest series date or the symbol start | [Series properties](https://www.mql5.com/en/docs/constants/tradingconstants/enum_series_info_integer) describe bar series. [Symbol dates](https://www.mql5.com/en/docs/constants/environment_state/marketinfoconstants) distinguish the start of trading and latest update. None establishes tick retention. The [Python symbol object](https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfo_py) includes prices |
| Ask for one tick, a short range or timestamps alone | [CopyTicks and CopyTicksRange](https://www.mql5.com/en/book/applications/timeseries/timeseries_ticks_mqltick) can synchronize from the earliest requested instant through the present. Even a [matrix time-only field](https://www.mql5.com/en/docs/matrix/matrix_initialization/matrix_copyticks) returns observation times and can initiate synchronization. A timeout, output filter or historical end date cannot guarantee the physical read boundary |
| Open the history dialog or run the tester to learn a first date | [Market Watch](https://www.metatrader5.com/en/terminal/help/trading/market_watch) can download or display data. [Test preparation](https://www.metatrader5.com/en/terminal/help/algotrading/test_preparation) can load extra history. A [tester journal](https://www.metatrader5.com/en/terminal/help/algotrading/tester_journal) can report tick starts after preparation. No tester was launched and no journal was inspected |
| Infer receipt or UTC alignment | The [Python interface](https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py) specifies UTC. That convention leaves actual historical accuracy, DST transitions, revisions and transmission delay unverified. [Published hours](https://www.easy-markets.com/int/en-za/trade/hours/) warn of MT5 differences. [TimeCurrent](https://www.mql5.com/en/docs/dateandtime/timecurrent) uses a server clock. [OnTick](https://www.mql5.com/en/docs/event_handlers/ontick) can coalesce notifications. Neither reconstructs original historical arrivals |

## Why it affects the comparison

[Seven invented cases](verify.py) use the [same EURUSD raid](../../../tests/program23/raid_tapes.py) and identical [GBPUSD quotes](../../../tests/program23/peer_tapes.py), including flags and source times. Only evidence outside those quotes changes. ICT-H needs the aligned GBPUSD M5 bars complete by ICT-A's publication. A watermark is proof that the stream is complete to a boundary. The two-second execution delay grants no extra time to obtain it.

| Final GBPUSD proof relative to ICT-A | ICT-H at the decision | Audit result |
| --- | --- | --- |
| 1 ms before, or exact tie with verified peer first | Accept | Comparable |
| 1 ms after, or exact tie with verified primary first | No signal available | Late once proven, comparable |
| Exact tie without shared order, overlapping uncertainty or unreliable clock | No evidence released | Unknown, paired difference withheld |

The test checks unchanged ICT-A and A0 receipts in every case. Even complete source quotes can correspond to all three outcomes. Local row numbers, a fixed delay and sorting by instrument cannot decide which occurred. This is a synthetic demonstration of information loss. No historical edge or actual broker delay was measured.
