# Sprint 244 · Forward EURUSD quote schedule and clock bounds

3 December 2026. Check whether the public ScoreCM documents
qualify the specific biquote EURUSD stream for a forward
receipt pilot. Verify how clock uncertainty affects an exact
H1 boundary and the delayed-entry decision.
[Forward feed review](RESULTS-243.md) · [Delayed-entry rule](RESULTS-230.md)

## Source use and schedule

| Evidence | Finding |
| --- | --- |
| Permission to retain and analyze quotes | Biquote allows local research and storage within the rights it holds and says upstream terms may apply. ScoreCM's published client terms limit download and use of its electronic-system content. The reviewed public material leaves the grant and terms for this particular relayed stream unverified. [Biquote terms](https://biquote.io/terms.html) · [ScoreCM client terms, §8.4](https://www.scorecm.com/en/company/legal-documents/terms-and-conditions) |
| Weekly trading hours | ScoreCM's product table lists EURUSD trading from 00:00 to 23:59 on weekdays, subject to changes. Its general client terms give Monday 00:00:01 through Friday 23:59:59 at GMT+3. Taken literally, those generic endpoints convert to Sunday 21:00:01 and Friday 20:59:59 UTC. They give a trading-hours reference and leave the relayed quote schedule, seasonal clock mapping and dated exceptions open. [ScoreCM trading hours](https://cdn.scorecm.com/en/trade-conditions/trading-hours) · [ScoreCM client terms, §9.5](https://www.scorecm.com/en/company/legal-documents/terms-and-conditions) |
| Weekly quote sessions | MetaQuotes documents separate functions for quoting and trading sessions. The quote function takes the symbol, weekday and session index, with returned times expressed relative to midnight. A weekly metadata read would still need exact feed lineage, effective UTC offset and dated exceptions to pin a pilot. [Quote session API](https://www.mql5.com/en/docs/marketinformation/symbolinfosessionquote) · [Trade session API](https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade) |
| Tick timestamp | Biquote describes `timestamp` as UTC and its REST documentation distinguishes it from native MetaTrader `time`. MetaQuotes defines `MqlTick.time_msc` as a last-price-update timestamp. The relayed field's mapping, effective resolution and bounded clock error remain unknown. [Biquote tick documentation](https://biquote.io/docs/#ticks) · [MT5 tick structure](https://www.mql5.com/en/docs/constants/structures/mqltick) |

Biquote remains a metadata lead. Sunday 21:00:01 UTC is an
arithmetic translation of the broker terms. Use the exact
relayed quote session and effective date to select a pilot window.

## Host clock check

A read-only snapshot on the current WSL host reported
`systemd-timesyncd` active and `NTPSynchronized=yes`. The
daemon displayed a sample offset of +1.479016 s and a delay
of 160.434 ms. Windows reported its Windows Time service
stopped. The WSL root-distance setting of 5 seconds is a
server-selection threshold. The reported sample, service flags
and threshold do not establish a UTC error bound at a quote
receipt. Systemd can step the clock after a large offset or
adjust it gradually after a smaller one.
[Systemd time status](https://www.freedesktop.org/software/systemd/man/latest/timedatectl.html) · [Root-distance setting](https://www.freedesktop.org/software/systemd/man/latest/timesyncd.conf.html#RootDistanceMaxSec=) · [Clock adjustments](https://github.com/systemd/systemd/blob/main/man/systemd-timesyncd.service.xml)

For the prospective pilot, use local monotonic markers and
ordinals to order observed callbacks within one run. Retain
separate, independently supported UTC bounds for source time,
receipt and decision, with measurement validity spanning the
window. Preserve gaps when the clock mapping changes or expires.
A fresh reference on the collector side still leaves the remote
quote clock to qualify. [Monotonic clock semantics](https://docs.python.org/3/library/time.html#time.monotonic_ns) · [Existing interval prototype](../FRESH-INPUT-135-RESULTS.md)

## Invented receipt diagnostic

Use inclusive UTC bounds at nanosecond precision. The exact
opening pair requires both bounds to collapse to the scheduled
instant. One bound entirely outside the boundary rules out
exact alignment. A missing or overlapping bound leaves it
unresolved. The delayed-entry check can establish that the
decision preceded the opening only when its latest possible
time is strictly earlier. Local ordinals order local events.
A contradiction with those ordinals or a source time entirely
after its receipt invalidates the clock comparison.

| Invented evidence | Opening pair | Decision relative to opening |
| --- | --- | --- |
| Exact opening source and receipt, earlier decision | At boundary | Before |
| Source, receipt and decision bounds each span the boundary, local order known | Unresolved | Unresolved |
| Receipt at least 10 ms late, earlier decision | Outside boundary | Before |
| No source bounds, exact receipt and earlier decision | Unresolved | Before |
| Exact pair and decision at the boundary | At boundary | At or after |
| Source definitely follows receipt, or UTC bounds contradict local ordinals | Clock contradiction | Clock contradiction |

The diagnostic makes conservative comparisons of the declared
bounds. It supplies no measured offsets or historical count.
[Paired opening semantics](RESULTS-221.md) · [Receipt ties](RESULTS-227.md)

## Verification and status

```sh
PYTHONPATH=src python3 -m tools.forward_clock_bounds_244 reports/trendline-source-244/clock-bounds.json
```

All 66 focused tests passed. The independent check verified
the UTC conversions and all seven invented cases. The canonical
Phase 10 report matches Sprint 243 byte for byte and stays
`UNAVAILABLE` with null actual counts. The review used public
documentation and read-only host status. No quotes were collected.
