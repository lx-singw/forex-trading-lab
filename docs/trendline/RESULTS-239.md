# Sprint 239 · Exness native opening benchmark

30 November 2026. Check Exness's documented candle products for a
same-feed reference for the reconstructed H1 opens. Match the
18 selections from the nine previously audited weekends against
nominal whole-hour H1 intervals. This comparison uses public
documentation and retained timestamp receipts.
[Completed-bar method](RESULTS-238.md) · [Selected openings](RESULTS-237.md)

## Reference product review

| Product | Available evidence | Qualification for this check |
| --- | --- | --- |
| Exness candle history API | An account-scoped endpoint documents either price side or both, with historical H1 and H4 bars over the available history. Its filter uses candle open timestamps. The both-sides schema returns bid and ask OHLC under one candle label. [Historical candles](https://www.exness-api.com/reference/trading/get-candle-history) | Possible source for a historical bid-open comparison. The documents leave the earliest EURUSD date, construction of both opens from one paired quote, exact ZIP feed equivalence and original publication times unverified. Access requires an eligible verified Exness account and signed requests. [Exness eligibility](https://get.exness.help/hc/en-us/articles/27866287512476-Exness-API) · [Developer prerequisites](https://www.exness-api.com/trading/get-started) |
| Exness Trade historical charts | Exness says historical charts use a separate source from real-time chart data and can differ from MT5 or change after refresh. [Exness chart source notes](https://get.exness.help/hc/en-us/articles/30553857642780-Why-can-chart-candles-differ-in-Exness-Trade) | The exact archive lineage of those historical charts remains open. |
| MetaTrader history | Exness documents native history export. MetaQuotes documents the nominal whole-hour H1 grid, OTC bid candles, and the stored minimum spread. [Exness export guide](https://insights.exness.com/trading-basics/forex-data-download/) · [MetaTrader grid and bid basis](https://www.mql5.com/en/book/applications/timeseries) · [Spread field](https://www.mql5.com/en/book/applications/timeseries/timeseries_mqlrates) | A native bid bar can check bid reconstruction when the exact feed and bar interval are established. Verify the opening ask separately. The bar record dates the interval and leaves the first receipt and historical publication unverified. |
| Exness streaming API | The first stream response can be the latest tick snapshot. Subsequent delivery may be throttled to one update per 500 ms. [Tick subscription](https://www.exness-api.com/reference/trading/get-ws-ticks) | A future capture could establish receipt of the messages it sees. A snapshot or throttled stream alone supplies no complete sequence of the underlying feed and no receipts from 2022. |

The provider has a read-only key scope. The candle API still depends
on account eligibility and approved historical access. The review
used public documentation. It made no account or market-data requests.
[API scope documentation](https://www.exness-api.com/authentication/api-key-and-host-setup)

## Match the sampled windows

Map each selected H1 against the nominal interval starting on the
whole hour of the same assumed UTC clock. Verify the selected start
and end against the pinned Sprint 220 calendar. Carry both candidate
and nominal bounds into the report. Check the existing two-second
bar publication deadline.

| Release scenario | Weekend selections | Exactly match nominal H1 bounds | Completed bar meets deadline |
| --- | ---: | ---: | ---: |
| Clock | 9 | 0 | 9 |
| First archived quote label | 9 | 9 | 5 |

All nine clock-model selections begin at :05. Their nominal H1 bars
include five preceding minutes. An H1 open can be compared directly
only once the same feed's quote coverage in those five minutes is
established or equivalent clipped bars are obtained. The API's
documented sub-H1 history extends at most three years, so it supplies
no documented sub-H1 cross-check for January or July 2022 as of
this review. [Candidate calendar](RESULTS-220.md) · [History limits](https://www.exness-api.com/reference/trading/get-candle-history)

For the quote-label model, five July windows match nominal H1 and
reach completion before expiry in the scenario. They begin at
22:00 UTC on 3, 10, 17, 24 and 31 July 2022. These are the first
comparison targets if a permitted same-feed export becomes available.
Check both price sides and obtain independent support for the time
the evidence became available. The four January whole-hour slots
still miss the completed-bar deadline. [Deadline analysis](RESULTS-236.md)

## Disposition and verification

Phase 10 remains `UNAVAILABLE` with null actual counts. The API is
a documented benchmark lead. Exact account and date coverage,
permitted research use, feed mapping, and historical availability
remain open. The reviewed material included illustrative price
examples. The assessment used their field descriptions and opened no
historical data payload. [Archive provenance](RESULTS-235.md) · [Exposure review](RESULTS-202.md)

```sh
mkdir -p reports/trendline-source-239
PYTHONPATH=src python3 -m tools.exness_benchmark_windows_239 reports/trendline-source-239/benchmark-windows.json
```

The command binds the Sprint 237 diagnostic and independently checks
each selected slot against the Sprint 220 calendar. A separate date
and time calculation reproduced all 18 mapped intervals and deadline
results. All 57 targeted tests passed. The canonical Phase 10 status
matches Sprint 238 byte for byte.
