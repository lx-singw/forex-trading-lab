# Sprint 237 · Exness delayed-entry opening evidence

30 November 2026. Check the Exness opening selected by the frozen
Level B delayed-entry trial for January and July 2022. The result
will extend the earlier weekend timing check with exact evidence
from the opening selected under each release model.
[Delayed-entry trial](RESULTS-230.md) · [Weekend timing](RESULTS-234.md) · [Completed-bar deadline](RESULTS-236.md)

## Scope declared before archive access

Use the already audited public unsuffixed EURUSD January and July
2022 monthly ZIPs, in that order. Make one GET for each unchanged
URL. Reuse the pinned HTTP response, size, SHA-256, member, schema
and archive bounds from Sprint 212 and Sprint 213. Stop the batch
on any mismatch or request failure. Keep the bodies and prices in
memory and retain only the checksums, source-label timing diagnostics
and aggregate spread statistics. The provider describes public local
analysis and backtesting. The full annual study still needs separate
source, use, clock and calendar qualification.
[January archive and bounds](RESULTS-212.md) · [July archive and bounds](RESULTS-213.md) · [Exness archive guide](https://www.exness.com/blog/product/exness-tick-history-bid-ask-prices/)

Use the pinned Sprint 220 Exness ordinary-hours calendar. Require
each H4 trigger and each selected H1 to be wholly within the same
audited month. Require archive presence in every H4 child. Set the
clock decision to the H4 close plus two seconds. In the second
scenario set it to the first archived quote label at or after the H4
close plus two seconds, within the audited month. Select the first
scheduled H1 open strictly later than the decision, with the existing
expiry and liquidation cutoffs. Check once for that H1. Report
whether its first quote label is exact or late and whether a completed
H1 could supply evidence by expiry at two seconds after its end.
Distinguish the nine previously identified Friday-to-Sunday decisions
from the all-trigger summary. No source label is assigned a receipt
time. The audit reads no new market dates and computes no setups,
strategy eligibility, performance or trades.
[Existing calendar scenario](RESULTS-220.md) · [Opening input contract](RESULTS-221.md)

## Results

Both responses matched their pinned byte lengths and SHA-256 digests.
The parser read 748,560 January rows and 1,626,091 July rows. They
reproduce the earlier hourly coverage totals of 506 and 504 windows.
Each month has 131 complete scheduled H4 windows in the comparison
scope. Every selected H1 has a paired source quote. All selected pairs
are labeled after their scheduled opening.

| Archive | H4 release scenario | Selected H1 pairs | Exact label | Positive lag below 1 s | Lag of 1 s or more | Too late as completed bars | Median / 95th percentile spread, pips |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| January 2022 | Clock | 130 | 0 | 81 | 49 | 4 | 0.6 / 0.7 |
| January 2022 | First archived quote label | 130 | 0 | 85 | 45 | 8 | 0.6 / 0.7 |
| July 2022 | Clock | 125 | 0 | 79 | 46 | 0 | 0.6 / 2.5 |
| July 2022 | First archived quote label | 125 | 0 | 84 | 41 | 0 | 0.6 / 1.6 |

The late labels rule out the strict `paired_quote` condition for
all 255 selected slots in each scenario under the modeled calendar.
The three exact labels in the full July sample occur outside the
selected slots. Spreads in the table describe the archived pairs
at their labeled times.
[July whole-month diagnostic](RESULTS-213.md) · [Historical opening contract](RESULTS-221.md)

Across the nine weekend decisions, the clock model selects the
Sunday :05 reopen. Its first pairs are labeled 17.540 to 268.088
seconds later. The other model selects the following whole hour,
where the first pairs are labeled 21 to 117 milliseconds late.
At the two-second completed-bar delay, the four January whole-hour
slots miss expiry by two seconds. The five July whole-hour slots
have 3,598 seconds of modeled margin. Four additional January
slots miss the deadline in each model. [Timing scenario](RESULTS-234.md) · [Deadline calculation](RESULTS-236.md)

The completed-bar check leaves 251 clock slots and 247 quote-label
slots across the two months before price and strategy checks.
Actual H4 availability, the opening price and spread assumptions,
the dated calendar, and source admission still require evidence.
Phase 10 remains `UNAVAILABLE` with null actual counts.
[Exness source review](RESULTS-235.md)

## Verification

Both download and validation passes completed. A separate parser
read the same in-memory bodies and independently checked the selected
opening counts, lag categories, spread percentiles, deadline
exclusions and weekend timestamps. All 55 targeted tests passed.
The canonical Phase 10 status matches Sprint 236 byte for byte.
The local JSON receipt retains the scope hash and checksums under
the report ignore rules.

```sh
PYTHONPATH=src python3 -m tools.exness_delayed_opening_237 NEW-REPORT.json
```
