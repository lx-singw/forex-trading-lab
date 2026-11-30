# Sprint 243 · Read-only forward EURUSD feed review

30 November 2026. Check whether a documented paired-quote stream
could support a forward receipt pilot. The review is for indicative
research data. The historical Phase 10 candidate has its own source
space and coverage requirements. [Forward date proposals](RESULTS-242.md)

## Metadata scope declared before the request

Make one anonymous HTTPS GET to the documented biquote exact-symbol
metadata endpoint `/api/symbols/EURUSD` on `biquote.io`. Use a short
timeout and stop on a redirect, request failure or unexpected response.
Identify the symbol, asset type and source labels. Report only the
catalogue metadata. The request excludes live quotes, history,
subscription and account actions. [Symbol metadata reference](https://biquote.io/docs/#symbols)

## Catalogue and feed findings

The metadata endpoint returned HTTP 200. It listed `EURUSD` as
`Forex` under `FOREX`, with `ScoreCM.com` as the source and both
`isActive` and `hasData` true. Those flags describe the catalogue.
The response contained no bid, ask or historical quote rows.
The acquisition receipt and raw metadata remain in the ignored
report directory.

| Candidate | Documented access and pricing | Applicability |
| --- | --- | --- |
| biquote | Anonymous SignalR `ReceiveTick` includes bid, ask, a source label and an ISO UTC tick timestamp. The provider describes indicative prices from upstream feeds. | Best no-account lead for a receipt pilot. The public documentation leaves upstream sequence, continuity and the exact generation point of the published timestamp unverified. [SignalR documentation](https://biquote.io/docs/#websocket) · [Data models](https://biquote.io/docs/#models) |
| OANDA v20 Practice | An existing eligible practice account and a token are required. The stream includes paired price ladders. It emits at most four prices per second per instrument and sends the last price in each occupied 250 ms window. | Can observe delivered quotes and heartbeats. A bucket can omit the first market update, making it unsuitable for verifying the full opening sequence. [Practice access](https://developer.oanda.com/rest-live-v20/development-guide/) · [Pricing stream](https://developer.oanda.com/rest-live-v20/pricing-ep/) |
| cTrader Open API | Documents a view-only OAuth scope and demo access. Spot events can omit either side and request a spot timestamp. The initial subscription supplies the latest quote. | Conditional alternative with a permitted existing demo feed. The opening audit would need a justified reconstruction of both sides and evidence distinguishing initial state from fresh updates. [View-only permissions](https://help.ctrader.com/open-api/account-authentication/) · [Spot message fields](https://help.ctrader.com/open-api/messages/#protooaspotevent) |

The biquote terms expressly allow research, local storage and
derived backtests within the rights it can grant. They reserve
any original source restrictions. ScoreCM's public client terms
limit use of content from its electronic systems. The applicability
of those terms and the scope of any separate licence for biquote's
stream remain unverified. The public ScoreCM hours describe trading
with the broker. The effective quote and holiday schedule for the
relayed feed still needs evidence. Keep biquote at metadata
qualification until use and timing are established.
[biquote terms](https://biquote.io/terms.html) · [ScoreCM client terms, sections 8.4 and 9.5](https://www.scorecm.com/en/company/legal-documents/terms-and-conditions) · [ScoreCM hours](https://cdn.scorecm.com/en/trade-conditions/trading-hours)

## Receipt pilot evidence

A prospective pilot would cover one ordinary H1 boundary and one
weekend reopen on the declared source's own schedule. Before
connecting, bind the permitted use, exact source, date bounds,
request and retention scope. Record the paired quote, original
timestamp, local receipt UTC with measured uncertainty, monotonic
receipt marker and local event ordinal. Keep quote, subscription
snapshot, disconnect, reconnect and missing coverage distinct.
A local ordinal orders observed callbacks within a run. It gives
no evidence about updates omitted upstream.

If the pilot observes candle notifications, label them as provider
midpoint bars. The provider documents that a candle can close
upon the first tick of the following window, so its label alone
cannot supply H4 availability, paired opening prices or a
decision timestamp. Record the notification and quote arrivals in
one ordered trace. Compare the observed quote and decision against
the already selected opening. [Candle notification semantics](https://biquote.io/docs/#websocket) · [Delayed-entry rule](RESULTS-230.md)

The offline diagnostic uses five invented traces. An on-time
source label with a receipt one nanosecond late fails the exact
boundary check. A source one nanosecond late with a receipt two
nanoseconds late also fails. Flooring either example to milliseconds
would produce a false boundary match. When the decision and quote
share the boundary timestamp, a local ordinal can order the
observations, while the delayed-entry rule still requires a strictly
later scheduled opening. In the invented weekend case, the quote
arrives 70 ms after the boundary and the decision 130 ms after it.
These cases establish the timing arithmetic and make no claim about
the provider's timestamp accuracy. [Opening evidence contract](RESULTS-221.md) · [Receipt ties](RESULTS-227.md)

## Verification and status

```sh
PYTHONPATH=src python3 -m tools.forward_opening_receipts_243 reports/trendline-source-243/invented-opening-receipts.json
```

All 36 focused tests passed. Phase 10 remains `UNAVAILABLE` with
null actual counts. Its canonical status matches Sprint 242 byte for
byte. The review made one catalogue request. It opened no quote
stream, account or price archive. Documentation search results
included illustrative prices, including February 2026 examples,
which the diagnostic did not use.
