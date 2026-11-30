# Sprint 238 · Completed-bar opening evidence

30 November 2026. Verify how the Level B completed-bar route could
reconstruct the selected H1 opening from a paired quote stream.
Sprint 237 found zero exact source labels at the selected openings
in the two Exness samples. This sprint uses invented receipts to
verify price construction and when the evidence becomes available.
[Exness sample findings](RESULTS-237.md) · [Opening input contract](RESULTS-221.md)

## Construct and time the evidence

MetaQuotes documents that the minute bar can begin with a tick after
its time label. Its documented bar spread is the minimum spread in
points for that bar. The spread paired with an opening bid needs
the ask from the same observation. Both document fields are useful
when their provenance and meaning are recorded.
[Bar formation](https://www.mql5.com/en/articles/239) · [Bar spread field](https://www.mql5.com/en/book/applications/timeseries/timeseries_mqlrates)

The diagnostic takes an invented development tape and three times
in epoch milliseconds. The H4 close identifies the trigger window.
At the specified decision time, the existing quote tape must already
have published that H4 from its scheduled children. Select the first
scheduled H1 strictly after the decision, before next-H4 expiry and
before the declared H1 liquidation opening.
[Delayed-entry trial](RESULTS-230.md) · [Completed-bar deadline](RESULTS-236.md)

Seal the selected H1 at its end plus the declared finalization
delay. Use source labels to assign quotes to that half-open hour and
receipt times to enforce the seal. Preserve the first paired bid and
ask, its source time and receipt time, and the ordering sequence.
Compute the bid OHLC and the first-pair spread from the sealed quotes.
Report the minimum observed spread separately. Later receipts for
that hour contribute a diagnostic count and leave the sealed values
intact. The next hour supplies its own observations.

At one millisecond before the seal, the example reports
`PENDING_COMPLETED_BAR` with no opening price. At the seal, the first
pair's label is 50 ms after the scheduled open, its receipt is 110 ms
after the open, and its spread is 2.5 pips. The minimum spread in the
sealed hour is 0.5 pips. The bar contains three quotes and the bid
opens at 1.1004. The report marks the completed bar available by
expiry and records the absence of an exact boundary pair.

## Historical review still required

For a real source, establish the exact feed and dated schedule, then
corroborate the reconstructed bid open against a bar from that same
feed and calendar. Evidence for the spread must tie the two sides to
the same first observation. A reviewed publication record or
availability model must establish when the H4 decision and the
completed opening evidence become available. The source permission
and coverage checks remain prerequisites to historical counting.
[Exness provenance](RESULTS-235.md) · [Historical input review](RESULTS-221.md)

Phase 10 remains `UNAVAILABLE` with null actual counts. The report
is an invented diagnostic. The delayed-entry counter still uses its
reviewed historical manifest for any market count.

## Verification

```sh
PYTHONPATH=src python3 -m tools.completed_bar_opening_238 TAPE.json REPORT.json \
  --trigger-end EPOCH_MS --decision-at EPOCH_MS --as-of EPOCH_MS
```

The CLI produced matching input hashes at both cutoffs. An independent
decimal calculation matched the reported bid OHLC, paired spread,
minimum spread and quote times. All 57 targeted tests passed,
including cases for tied quote labels, missing H4 children,
post-seal receipts, expiry and liquidation. The canonical Phase
10 status matches Sprint 237 byte for byte.
