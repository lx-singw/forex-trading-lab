# Sprint 241 · LSEG Tick History recording clock

30 November 2026. Check whether LSEG Tick History Raw can support
the historical receipt evidence missing from the EURUSD source
review. Keep the proposed 2020 warm-up and 2021–2022 development
period. The assessment uses public documentation and carries no
source admission. [Historical receipt review](RESULTS-228.md) · [Proposed dates](RESULTS-199.md)

## What the clock establishes

| Evidence | What it can establish | What remains open |
| --- | --- | --- |
| Tick History Raw message header | LSEG developer support describes the header timestamp as when its server retrieved or recorded the real-time message. A Raw Market Price extraction preserves the real-time fields. | Confirm the recording point, effective precision, clock continuity and receipt order for the exact EURUSD feed across the study dates. This clock can support a replay at the LSEG recording point if qualified. [Recording timestamp explanation](https://community.developers.lseg.com/discussion/comment/19159/) · [Raw extraction documentation](https://developers.lseg.com/en/article-catalog/article/using-tick-history-in-r-language-part-3) |
| Quote fields in the message | The support examples distinguish the recorded timestamp from the quote time in the field payload. Field availability varies by feed. | Confirm the exact quote date and time fields, sequence and pairing of bid and ask for the historical instrument. Generic field definitions alone leave these open. [Timestamp and field definitions](https://community.developers.lseg.com/discussion/comment/19159/) |
| Extraction release time | LSEG documents when a customer can retrieve the historical file. Its user guide names `EUR=D3` in examples of records withheld by archive release cycles. | Resolve `EUR=D3` as a candidate identifier through historical metadata. The exact feed and 2020–2022 inventory still need verification. The recording field describes the earlier real-time event. [Tick History User Guide, chapter 5](https://developers.refinitiv.com/content/dam/devportal/api-families/thomson-reuters-tick-history-trth/thomson-reuters-tick-history-trth-rest-api/documentation/tick_hist_user_guide_jan2021.pdf) |
| FX Matching Binary Multicast and PCAP | Refinitiv announced the 5 ms Spot Matching feed in July 2020. LSEG announced FX Matching packet capture in September 2023. PCAP records packet arrival at a defined capture point. | The dates establish when the products were announced. The pre-launch inventory, feed revisions and exact relationship with Tick History Raw are unverified. [July 2020 feed announcement](https://www.lseg.com/en/media-centre/press-releases/refinitiv/2020/july/refinitiv-launches-enhanced-low-latency-data-feed-for-fx-trading) · [September 2023 capture announcement](https://www.lseg.com/en/insights/fx/revolutionising-fx-price-transparency-with-tick-history-pcap) |

Raw is the candidate for a replay of messages as recorded. The
normalized Time and Sales output is a potential cross-check. Its
documented default can apply trade corrections and cancellations
received after the query interval. For chronological replay, verify
the exact output settings and apply later updates only when they
entered the record. [Tick History User Guide, chapter 3](https://developers.refinitiv.com/content/dam/devportal/api-families/thomson-reuters-tick-history-trth/thomson-reuters-tick-history-trth-rest-api/documentation/tick_hist_user_guide_jan2021.pdf)

## Qualification sequence

1. With permitted read-only data access, resolve the exact historical
   identifier, contributor or venue and feed revisions across
   `[2020-01-01, 2023-01-01)` UTC. Start with the documented
   `HistoricalSearch` metadata and exact-RIC matching. Check
   date-effective session hours, holidays, archive coverage and the
   licence terms for replay, local retention and derived summaries.
   Historical search and data extraction require entitled access.
   [Historical search documentation](https://developers.lseg.com/en/article-catalog/article/using-tick-history-in-r-language-part-3) · [Access requirements](https://developers.lseg.com/en/article-catalog/article/request-tick-history-time-and-sales-data-using-python)
2. Once the source and scope are reviewed, choose one ordinary H1
   opening and one weekend reopen from the candidate's own calendar.
   Inspect the preceding H4 close, the opening update and the
   book state that precedes it. Resolve both timestamp fields and
   how the product represents snapshots, incremental updates,
   duplicates, gaps, tie order and feed resets. A snapshot must
   represent a known quote state at its recorded time to support
   a pair. A partial update can support a pair only if reviewed
   feed rules support reconstructing both sides from the same
   then-visible state.
3. Preserve source and receipt precision through the boundary check.
   The Level B paired-quote policy requires both timestamps at the
   selected H1 boundary. Flooring a sub-millisecond delay to that
   boundary would turn late evidence into eligible evidence. Check
   H4 release on the same reviewed replay clock, including the time
   needed to complete the bar and compute the decision. Preserve explicit
   ordering for ties. Separately check the completed-bar deadline if
   evaluating that opening approximation.
   [Paired opening contract](RESULTS-221.md) · [Receipt order](RESULTS-227.md) · [Completed-bar deadline](RESULTS-236.md)

The receipt lead applies to the exact LSEG feed once qualified.
A quote from another venue cannot establish receipt of an Exness
or EV opening. The review used public product guides, announcements
and support explanations. Documentation examples were excluded
from the comparison. [Exness benchmark review](RESULTS-239.md) · [SWFX gap evidence](RESULTS-240.md)

## Disposition and verification

The review found a documented server recording clock and a
candidate symbol for the historical inventory check. Entitled
access, instrument-level coverage, pair construction and receipt
ordering remain unverified. Phase 10 remains `UNAVAILABLE` with
null actual counts. The regenerated status matches Sprint 240 byte
for byte. All 47 focused tests passed. No price extraction was requested.
