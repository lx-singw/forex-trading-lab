# Sprint 245 · Independent collector UTC reference

3 December 2026. Test an independent time reference from the WSL
collector after the Sprint 244 clock status observation.
[Forward clock review](RESULTS-244.md)

## Scope declared before acquisition

Send one IPv4 NTP client packet on UDP port 123 to
`time.cloudflare.com` and one to `time.nist.gov`, in that order.
Use a three-second socket timeout and a bounded process deadline
for each target. Use a single resolved address per target. Keep
the transport result and the local wall and monotonic stamps.
Compare UTC using the same process clock as the prospective WSL
collector. The configured synchronization service is a separate
reference. This diagnostic does not change any clock setting.
[Cloudflare NTP endpoint](https://developers.cloudflare.com/time-services/ntp/usage/) · [NIST endpoints and traffic limits](https://tf.nist.gov/tf-cgi/servers.cgi)

If fewer than two usable NTP replies arrive, take one TLS-verified
HTTPS HEAD sample each from `https://www.time.gov/` and
`https://developers.cloudflare.com/time-services/ntp/`. Retain
status, Date, Age, Cache-Control and the local request bracket.
Do not follow redirects or retry. Treat these headers as coarse
server labels, with no certified UTC bound.
[RFC 9110, Date](https://www.rfc-editor.org/rfc/rfc9110.html#section-6.6.1)

Accept plain NTP analysis only for a matched origin stamp, server
mode, version 4, zero leap flags, valid stratum and ordered
server receive/transmit stamps. Require a local bracket of at most
three seconds with wall elapsed time within 1 ms of the monotonic
elapsed range. Retain any disagreement and avoid a clock
correction. The comparison covers time references only.
[RFC 5905, on-wire protocol](https://www.rfc-editor.org/rfc/rfc5905.html#section-8)

## Measurements

The configured WSL synchronization service named a third endpoint.
Both one-shot NTP queries returned 48-byte replies. Cloudflare
passed the declared version 4 rules. NIST returned server mode,
zero leap flags and stratum 1 with the `NIST` identifier, but used
version 3. The original version 4 comparison therefore counts one
usable reply. The separate version 3 analysis reuses the retained
packet and validates its request stamp and signed root dispersion
under that specification. No live query was repeated.
[NIST protocol notes](https://www.nist.gov/pml/time-and-frequency-division/time-distribution/internet-time-service-its) · [RFC 1305](https://www.rfc-editor.org/info/rfc1305/)

| Exchange | Result | Round-trip path delay | Estimated UTC minus WSL wall clock, rounded outward |
| --- | --- | ---: | ---: |
| Cloudflare NTPv4 | Usable under declared rules | 24.89 ms | +1.834 to +2.025 s |
| NIST NTPv3 | Usable in separate retained-packet analysis | 296.48 ms | +1.792 to +2.093 s |

The ranges overlap. Both exchanges indicate the WSL clock was
behind the references at those observations. The range uses
separate nonnegative one-way delays, server-reported root
dispersion and half of nonnegative root delay, server precision
and a 1 ms local bracket allowance. It assumes correct server
metadata and a stable local mapping during each exchange. The
probes used unauthenticated NTP. An echoed request timestamp
matches a reply to its request. Server authentication requires
separate evidence. [RFC 5905](https://www.rfc-editor.org/rfc/rfc5905.html#section-8) · [RFC 8915](https://www.rfc-editor.org/rfc/rfc8915.html)

Both fallback HTTPS HEAD requests returned HTTP 200. At the time
the headers arrived, their displayed dates were roughly 1.15 s
(NIST site) and 1.76 s (Cloudflare docs) ahead of WSL. The dates
have whole-second precision. Both responses omitted Age, and the
NIST site advertised a cache lifetime of one day. Keep these as
coarse observations with no clock calibration value.

## Implication for pilot readiness

This audit establishes a discrepancy on the proposed collector.
A fixed two-second correction would outlive the evidence. The
collector needs a fresh UTC mapping bracketing any approved
pilot, with explicit bounds, delay uncertainty and discontinuity
checks. Retain the monotonic ordering separately. The ScoreCM
relay's source clock, usage terms and dated quote sessions still
need qualification. [Forward source and schedule](RESULTS-244.md)

## Verification and status

```sh
PYTHONPATH=src python3 -m tools.collector_utc_reference_245 reports/trendline-source-245/acquisition.json reports/trendline-source-245/reference.json
```

The ignored receipt retains time-reference replies and excludes
market data and account identifiers. An independent calculation
reproduced both offset ranges, checked the retained scope hash
and verified the fallback request count. All 70 focused tests
passed. The canonical Phase 10 report matches Sprint 244 byte for
byte and stays `UNAVAILABLE` with null actual counts.
