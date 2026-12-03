# Sprint 246 · Collector clock continuity dry run

3 December 2026. Measure clock continuity across a local WSL
window after the one-shot UTC discrepancy observed in Sprint 245.
Use a clock-only dry run. [Collector UTC review](RESULTS-245.md)

## Scope declared before acquisition

Send one plain NTPv4 client request to `time.cloudflare.com`
before the local window and one after it, over IPv4 UDP port 123.
Use a single resolved address, three-second socket timeout and
eight-second process deadline for each request. A failed reference
remains a failed edge. Use the Sprint 245 reply checks and preserve
the original exchange brackets. [Cloudflare NTP](https://developers.cloudflare.com/time-services/ntp/usage/)

Between those exchanges, record 121 samples at nominal 250 ms
spacing over 30 seconds. Each wall, raw monotonic and boot-time
read is bracketed by the same monotonic clock used for the NTP
exchange brackets. Flag a read bracket wider than 2 ms, a gap
longer than 750 ms, and a wall or boot-time advance more than
2 ms outside the possible monotonic elapsed range. For raw
monotonic comparison, allow 2 ms plus 1,000 ppm of elapsed time.
These are diagnostic thresholds. The packet and clock evidence
sets no clock or account configuration.
[Linux clock semantics](https://man7.org/linux/man-pages/man3/clock_gettime.3.html)

## Recovery scope declared before acquisition

The two original reference child invocations returned process
errors without transport details. Retain their budgets as spent.
Run one separate 30-second recovery window with the same clock
sampler and NTP limits. Use the recovery script's absolute path
for its two child invocations and call the existing NTP exchange
function directly in each child. Bind this scope to a new receipt.
Keep any result separate from the original trace.

## Findings

Each window retained all 121 readings. The cadence stayed
close to 250 ms. Each trace has one interval when the wall clock
advanced more than two seconds farther than monotonic. No
sampling gap, wide read bracket or boot-time divergence crossed
its threshold. The local clock reads and the short read-only
time-service log review leave the cause unverified.

| Measurement | Original | Recovery |
| --- | ---: | ---: |
| Monotonic window, lower elapsed bound | 30.000260 s | 30.000504 s |
| Widest read bracket | 79.644 µs | 30.968 µs |
| Largest gap between read brackets | 250.473 ms | 250.509 ms |
| Wall advance beyond upper monotonic bound | +2.491223 s at sample 38 | +2.107374 s at sample 109 |
| Raw monotonic advance between the first and last reads | 31.981843 s | 31.951803 s |
| Raw divergence flags | 120 of 120 transitions | 120 of 120 transitions |
| External reference result | Both child processes failed | Both NTPv4 replies usable |

The recovery used the same NTP exchange function directly from
a separate worker. The worker returned estimates of UTC minus
the WSL wall clock of approximately +263 to +437 ms at the start
and +117 to +290 ms at the end, rounded outward to whole
milliseconds. The ranges overlap. The 2.107 s wall discontinuity
inside the sampled window still flags it. The two references
cannot certify the intervening timestamps.

Raw monotonic and the adjusted monotonic clock also advanced
at different rates during both runs. Boot-time stayed within its
diagnostic tolerance of adjusted monotonic during sampled
intervals. These comparisons describe the measured WSL clocks.
They supply no calibration of raw monotonic to UTC.
[Linux clock semantics](https://man7.org/linux/man-pages/man3/clock_gettime.3.html)

## Effect on the pilot

Keep receipt markers in one local monotonic domain. Treat
a clock discontinuity or sampling gap as a break in the UTC
mapping. Establish fresh UTC evidence for each usable segment.
Periodic samples can reveal inconsistencies and can miss a
change that reverses between consecutive samples. The two
measured windows remain flagged. The relay still needs
source-clock evidence, applicable use terms and a dated quote
calendar. [Forward schedule and permissions](RESULTS-244.md)

## Verification and status

```sh
PYTHONPATH=src python3 -m tools.collector_clock_continuity_246 reports/trendline-source-246/acquisition.json reports/trendline-source-246/original-reviewed.json
PYTHONPATH=src python3 -m tools.collector_clock_continuity_246 reports/trendline-source-246/recovery.json reports/trendline-source-246/recovery-reviewed.json
```

All 67 focused tests passed. Invented traces exercised both
directions of wall-clock change, missed samples, a boot-time
difference, wide read brackets and missing or disjoint
references. The independent check verified the two scope hashes,
each detected discontinuity and the overlapping recovery
reference intervals. No EURUSD data was collected. The canonical
Phase 10 report is byte-identical to Sprint 245 and remains
`UNAVAILABLE` with null actual counts.
