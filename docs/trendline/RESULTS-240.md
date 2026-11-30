# Sprint 240 · Public EURUSD source and gap evidence

30 November 2026. Screen public alternatives for historical EURUSD
opening and receipt evidence. Follow the Market History gap-map lead
for the previously audited EV holiday intervals.
[Receipt source review](RESULTS-228.md) · [Exness benchmark review](RESULTS-239.md)

## Scope declared before metadata access

Use the documented keyless EURUSD one-minute gap map for Market
History's `fx/global` dataset. Its published description attributes
the series to SWFX and describes bid-only bar construction. The
terms allow internal research on keyless responses. The comparison
uses absence and presence of timestamps in the returned metadata.
It cannot establish a paired price or historical receipt event.
[FX dataset guide](https://getmarkethistory.com/docs/guides/forex-1-minute-data/) · [Gap-map API](https://getmarkethistory.com/docs/api/reference) · [Data licence](https://getmarkethistory.com/docs/terms#5-data-license)

Make one anonymous HTTPS GET per row, in order, against
`/api/v1/fx/global/EURUSD/gaps` on `getmarkethistory.com`. Use
`timeframe=1m` and the listed inclusive UTC query bounds. Stop the
batch on a request or schema failure. Retain the responses privately
and report derived counts only. Use the vendor's range boundaries
and keep its classifications distinct from the Dukascopy schedule.

| Query start, UTC | Query end, UTC | Tested EV holiday interval, UTC, end exclusive |
| --- | --- | --- |
| 2020-01-01 00:00 | 2020-01-01 22:59 | 2020-01-01 00:00 to 22:00 |
| 2020-12-25 07:00 | 2020-12-25 22:59 | 2020-12-25 08:00 to 22:00 |
| 2020-12-31 21:00 | 2021-01-01 22:59 | 2020-12-31 22:00 to 2021-01-01 22:00 |

The windows cover previously audited dates only. Require that the
response accounts for every requested minute before interpreting its
ranges. Check whether the minute evidence agrees with the 60
modeled absent hours and whether any adjacent hour also has no bars.
The December 2020 and January 2021 split in the prior data is
treated as one interval across midnight.
[EV coverage](RESULTS-231.md) · [EV holiday scenario](RESULTS-232.md)

## Results

Three gap-map responses returned HTTP 200 and identified EURUSD,
one-minute resolution, SWFX and eight reference instruments. The
minutes reconcile across all three queries. Of 3,900 requested
minutes, the dataset reports 177 bars and 3,723 missing minutes.
Every one of the 3,600 minutes in the three modeled EV closures
is absent and classified as a venue break.

| Holiday interval | Modeled hours | Venue-break minutes within interval | Following hour, from 22:00 UTC |
| --- | ---: | ---: | --- |
| New Year 2020 | 22 | 1,320 | 59 bars from 22:01. The first minute is `this_ticker/no_record`. |
| Christmas 2020 | 14 | 840 | All 60 minutes are `market_wide`. The returned holiday ends at 22:00 exclusive. |
| New Year 2021 | 24 | 1,440 | All 60 minutes remain `venue_break`. The returned break ends at 22:00 on 3 January, exclusive. |

The New Year 2021 break record spans the holiday and the ordinary
weekend through the expected Sunday reopen. Its extension adds
no closed H1 slots to the Sprint 232 scenario. The extended break
boundary comes from the returned calendar entry. The query itself
ends on 1 January at 22:59 UTC. The New Year 2020 break record
starts on 31 December 2019 at 22:00 UTC, ahead of the first
requested minute. This is a calendar label only. The metadata
for 25 December from 07:00 to 08:00 shows 58 bars and two
`market_wide/no_quote` minutes. The hour before the December
New Year break has all 60 bars. [EV holiday scenario](RESULTS-232.md)

Market History assigns `venue_break` from overlap with its break
table and reports `market_wide` when fewer than half of the
reference instruments have bars. The evidence supports the modeled
holiday gaps. EV names Dukascopy as its upstream source, and
Market History names SWFX. The underlying dated break notices, their
publication dates and the exact relationship between the two
archives remain unverified. A bid-only minute archive supplies
neither the paired first quote nor its historical receipt time.
[Gap-map classifications](https://getmarkethistory.com/docs/api/reference) · [SWFX bar construction](https://getmarkethistory.com/docs/guides/forex-1-minute-data/)

## Other historical leads

| Lead | What the documentation establishes | Remaining requirement |
| --- | --- | --- |
| ING EURUSD research dataset | Dealer-origin and ING-receipt timestamps accompany best bid and ask observations for 27 February to 27 March 2020. [Study methods and data availability](https://www.mdpi.com/1099-4300/26/9/738) | The documented period overlaps part of warm-up only. ING keeps the raw data private. |
| LMAX Global | The historical API documents best bid and ask ticks, live-environment history from October 2010 and a few months of demo history. [LMAX Global API FAQ](https://www.lmax.com/documents/LMAXGlobal-API-FAQs.pdf?nr=1) | Historical URLs require an authenticated session. The public description leaves the historical recipient clock and eligible access unverified. |
| BidFX consolidated history | The documented spot schema provides bid and ask with one timestamp, and the query supports a minimum spacing between returned ticks. [Consolidated history documentation](https://docs.bidfx.com/api-historical-price-data/consolidated-feed.html) | The schema gives no separate historical receiver timestamp. Exact coverage and quote completeness remain unverified. |

## Disposition and verification

Phase 10 remains `UNAVAILABLE` with null actual counts. The gap
map corroborates the modeled absences. The study still requires
a source with paired opening quotes, a supported session calendar
and defensible historical availability across the warm-up and
development window. The source review used primary documentation
and three metadata responses. Illustrative price examples in the
documentation were excluded from the comparison. No historical
price payloads were requested.

```sh
PYTHONPATH=src python3 -m tools.market_history_gap_evidence_240 reports/trendline-source-240/gap-evidence.json
```

The verifier uses the three retained response files under the
ignored report directory. It reconciles the ranges and clipped
break records against the Sprint 232 holiday slots. A separate
calculation checked the retained Sprint 232 calendar segments and
the hash of the scope declared before acquisition. All 49 focused
tests passed. The canonical Phase 10 status matches Sprint 239
byte for byte.
