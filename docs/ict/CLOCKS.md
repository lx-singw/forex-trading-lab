# Whose clock is on the chart?

[Research guide](README.md) · [Chart rules](RULES.md) · [SMT](strategies/H.md) · [Execution](EXECUTION.md) · [Study qualification](STUDY.md)

A chart label, a completed interval, publication of its final value and the first possible trade are four different facts. The following contract is a proposal. No historical feed or dates have passed it.

## 1. Civil dates and market dates

Use a pinned release of the [IANA time zone database](https://www.iana.org/time-zones). Record the named zone, offset and UTC instant for every boundary. Keep the source's session zone separate from the analyst's display zone. [NIST's US daylight saving dates](https://www.nist.gov/pml/time-and-frequency-division/popular-links/daylight-saving-time-dst) put the 2026 changeovers on March 8 and November 1. [Johannesburg](https://www.timeanddate.com/time/zone/south-africa/johannesburg) stays on UTC+2 throughout 2026. Convert each date independently. London and New York need not change together.

| Landmark | America/New_York | Johannesburg when New York is UTC−4 | Johannesburg when New York is UTC−5 |
| --- | --- | --- | --- |
| D Asian box | 19:00 prior day–00:00 | 01:00–06:00 | 02:00–07:00 |
| D opportunity | 00:00–05:00 | 06:00–11:00 | 07:00–12:00 |
| C first hour | 03:00–04:00 | 09:00–10:00 | 10:00–11:00 |
| J and K history | 06:00–08:30 | 12:00–14:30 | 13:00–15:30 |
| E reference box | 07:30–08:30 | 13:30–14:30 | 14:30–15:30 |
| Morning first raids | 08:30–10:30 | 14:30–16:30 | 15:30–17:30 |
| C second hour | 10:00–11:00 | 16:00–17:00 | 17:00–18:00 |
| C third hour | 14:00–15:00 | 20:00–21:00 | 21:00–22:00 |
| ICT account close begins | 16:00 | 22:00 | 23:00 |

The 03:00 hour is commonly called the London opportunity. It is specified by the [New York rule](https://www.youtube.com/watch?v=tRq1hyGGtl4&t=493s). A recurring event at a fixed London hour is a different experiment. Basing it on the terminal's current offset can move the sampled trades. Reference dates for clock tests are illustrative civil dates, with no price data attached. For example, 10:00 New York on 5 March 2026 is 15:00 UTC, on 12 March it is 14:00 UTC.

**Date key.** Use the New York civil date of the opportunity, Tuesday through Friday. Require two regular scheduled weekdays in sequence, prior and current, a documented holiday and early-close schedule, continuous scheduled activity through the required intraday periods and known intervening closures. No Friday substitution for a missing Monday. A scheduled holiday or shortened session excludes that ICT opportunity day by calendar, determined in advance. An unexpected data outage on an otherwise included date is unresolved. Keep a calendar row for both and disclose different obligations for controls that can hold overnight.

For each strategy the reference day runs from 00:00 through 16:00 exclusive for the directional calculation. The prior evening is still needed to check whether T has already traded. Include every scheduled quote after 16:00, even before the D box. The ICT stop and time exits can remain obligations outside signal windows. A scheduled closure never implies the next executable price. [Account limits](EXECUTION.md) reset on UTC dates, which can bisect prior-evening research history.

## 2. Minimum source record

Maintain terms of use, permitted purpose, delivery method, coverage manifest, provider and symbol, price grid, contract revisions, session breaks, historical offset mapping, source timestamp and resolution, monotonic receipt sequence and reliable UTC mapping, bid, ask, changes of state, delivery duplicates, completeness evidence and corrections. Exclude account identifiers and credentials. No collection is required by this document.

- [MqlTick](https://www.mql5.com/en/docs/constants/structures/mqltick) includes bid, ask, update time and flags. A millisecond timestamp is not proof of when a participant could decide. Require an independent availability bound for a serious replay. A synthetic delay alone can support an explicitly hypothetical engineering exercise.
- Retain distinct updates at a common timestamp. Deduplicate only proven duplicate deliveries. Check positive, ordered, grid-valid bid and ask from one coherent source. Establish whether an unchanged side is a valid current state. Never splice the next ask onto the previous bid.
- Rebuild M5, M15 and H1 bid bars from ordered underlying records on their local grids. Include left endpoints and exclude right endpoints. First, maximum, minimum and last are over the actual eligible quotes. Reconcile all aggregates. A quote at 08:30 starts the new interval. It cannot set the 08:15 candle's close. A valid quote jumping across a level can prove a breach, not a trade at every skipped point.
- Define O in D or E as the bid of the first eligible source update on or after the named instant. Require it in the first scheduled M5 bucket and within the **separately qualified opening-lag bound**. No carry from the previous bar. Unverified schedule or missing initial coverage makes the opening unresolved. Use the first bid, not the first candidate that leaves the box intact.
- Before any performance study fix defensible maximum age, clock error, boundary uncertainty, opening delay, coverage gaps and publication lag from independent source evidence. The project has no verified universal numbers. Supplying invented bounds would give false precision. Preserve any intervals with timing uncertainty. If either admissible ordering changes the result, block certification.

## 3. Finality and decision order

An interval becomes available at the later of its boundary and the receipt of conclusive evidence that all messages for it have arrived. Preserve source and receipt times for this evidence. Never revise a published trade silently. Quarantine any material revision. No artificial candle in a closure or an unexplained gap.

At 08:30 the pivot set excludes anything requiring publication at or after that boundary. Quote integrity up to the boundary is a separate check. Before a candidate can be acted on, verify all intervening records from the older map to the trigger. If a pre-boundary quote arrives late, never upgrade a pivot. A newly revealed disqualifier cancels an uncommitted opportunity. Unresolved integrity at the required decision prevents certification. A price event can count as a crossing before the trader could act on it.

For D and E, publish the box after the last constituent is complete. O can appear before the box is final. The first boundary event must follow the availability of **both**. An earlier departure consumes the attempt. For strength, scheduled comparison bars are fixed first. Their values need only be final by the time the candidate is evaluated. In particular the immediately preceding bar may publish just after the candidate opens.

**Example.** N ends at 08:50:00, confirmed at 08:50:01.000. With the proposed two seconds, an update at 08:50:03.000 is too early. The first update with both times later than that threshold can activate an order only if no prohibited price has appeared since 08:50:00. The activating update cannot fill a passive order. An earlier return extinguishes the opportunity. The first bucket of the four ends at 08:55, the last at 09:10. Delay does not buy another bucket.

## 4. H requires two independently complete clocks

Match GBPUSD and EURUSD by the same UTC boundaries, never by candle row number or the nearest tick. Use the same timestamp conventions and documented coverage for both. A common venue or clock label does not prove equal delivery. Reject unexplained drift and late changes. Do not wait until a favorable peer update appears. Store the peer's own bar finality, extreme identity and the synchronization result.

| Peer situation at A's publication | Classification | Implication |
| --- | --- | --- |
| Complete by that instant, extension present | Timely positive | H proceeds exactly with A |
| Complete, no extension including equality | Timely negative | H declines |
| Independently evidenced delivery after A's publication | Too late | H misses, eligibility is never restored |
| Unproven completeness, outage, ambiguous tie or unreliable time | Unknown | Block the affected H comparison, never score the abstention as zero |
| New extreme after N | Outside the comparison | Preserve the existing decision |

For example, if A is final at 08:50:01.000 and the valid peer bar arrives at 08:50:01.100, H declines even though actual processing continues. This intentionally measures a strict information cutoff. A rule permitting two extra seconds for the peer is a different test. A cross-pair disagreement that exists only after forward-filling, smoothing or resampling across an outage has no standing here.

## 5. Specific project risks

Read [clock integrity](../trendline/RESULTS-246.md), [earlier timing work](../trendline/RESULTS-231.md), [prior exposure](../trendline/RESULTS-242.md) and the [existing opening-price proposal](../trendline/SOURCE-247-PLAN.md). A validated opening observation would still leave most of the tick sequence required here unknown. No part of this research assumes that a terminal's offset, WSL clock, archive label or observed agreement on one date authorizes a historical reconstruction. A replay without support for causal ordering cannot answer whether an apparent overlap was actually tradable.
