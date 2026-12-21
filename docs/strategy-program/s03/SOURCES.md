# S03 · What the existing source records establish

[Program](../README.md) · [Source register](sources.csv) · [Admission contract](../DATA.md) · [Boundaries](../s01/ACCESS.md)

**21 December 2026 · No historical input established for P23.** The committed records establish neither a qualified EURUSD history nor a synchronized GBPUSD peer. They leave open whether an appropriate product exists elsewhere. No market file, quote endpoint, chart, provider or terminal was accessed for this review.

## Reading the register

The [CSV](sources.csv) maps 40 documented products, leads and prior inventories plus two unassigned P23 routes to both required instruments. These 42 route IDs are local to this register and unrelated to the number of strategy accounts. A route can share an upstream source with another. No route count measures independent feeds or usable observations.

| Instrument | Blocked by missing proof | Demonstrably insufficient as described | Parked | Admitted |
| --- | ---: | ---: | ---: | ---: |
| EURUSD | 21 | 13 | 8 | 0 |
| GBPUSD | 34 | 0 | 8 | 0 |

Each row identifies its instrument, revision status, scope, decision, owner D (data steward), review role Q (independent verifier), required evidence and repository paths separated by a vertical bar. Read those paths at [4d29b44](https://github.com/lx-singw/forex-trading-lab/tree/4d29b44171d281dac3d1266d31a1219faa32d571). Revision refers to the source product where known. A URL, a historical advertising date and a Git revision cannot establish a delivered feed revision.

- **BLOCKED** means that a required entitlement, fit, clock, coverage or other fact is unresolved. The GBPUSD rows flag missing peer evidence in the reviewed material. No EURUSD product characteristic was used to infer GBPUSD availability.
- **INSUFFICIENT** identifies a documented limitation, such as a single price per bar, an irrecoverably sampled stream or a short research extract. Another product would need its own review.
- **PARKED** preserves a stopped route or a scope belonging to another study. Even complete old material would require its own admission. No next-proof field authorizes a retry.

All records have desk-review scope and an unassigned interval. No start, end, source time zone, retrieval margin, retention term, expiry or storage chunk was approved. The historical dates in the supporting records describe earlier knowledge only. If a new proposal becomes eligible for review, split each unchanged source revision by instrument, intended purpose and contiguous original/UTC bounds before any access. Include physical file boundaries and all lookback, receipt and liquidation tails.

## Why the distinctions matter

1. **Sides and sequence.** [Exness archive evidence](../../trendline/RESULTS-235.md) concerns a particular EURUSD product. A source timestamp cannot by itself establish reception. [Bar catalogues](../../trendline/RESULTS-206.md) cannot recover intrabar ordering. The [SWFX gap review](../../trendline/RESULTS-240.md) can inform calendar questions without proving that another archive preserved every executable update.
2. **Recording point.** [LSEG Raw](../../trendline/RESULTS-241.md) describes a recording clock that could matter for a replay at that server. [Packet capture](../../trendline/RESULTS-228.md) describes arrival at a specific capture point. Neither supplies a receiver timestamp for another feed. [Entitled inventory](../../trendline/RESULTS-242.md), contributor, revisions, precision, side updates, losses, corrections and licensed local use remain unverified. An extraction date cannot stand in for the original receipt.
3. **The peer deadline.** To test ICT-H, GBPUSD needs the same UTC M5 raid interval and all subsequent complete intervals through confirmation. Its evidence must be ordered by ICT-A's EURUSD publication. The two-second processing allowance never extends that deadline. Missing coverage is unresolved. A verified late arrival is a miss. A timely non-extension is a valid decline. A second symbol in a catalogue proves none of these.
4. **Authority and costs.** The [H1 count exception](../../trendline/SOURCE-247-PLAN.md), [earlier captures](../../COVERAGE-137-RESULTS.md) and [paused relay](../../trendline/RESULTS-244.md) stay separate. Verify research, retention and reporting terms for the exact upstream and product. Establish effective contracts, calendar and cost evidence independently. [G0 assumptions](../s02/DEFINITIONS.md) specify a comparison and cannot certify historical charges or fills.

## Disposition of new work

Both unassigned routes stay closed. A historical proposal would need revision-specific coverage across eligible warmup, development, validation and settlement, including a reliable view of what was known at each decision. A prospective proposal would require separate scope, rights and independently bounded clocks before collection could begin. Neither route inherits a legacy trial or a date window.

S03 is complete at the level of written source evidence. S31 remains responsible for authorized development qualification after G4. Keep validation observations sealed through GV, with value-dependent checks inside S35. No incomplete source can support a positive or negative strategy conclusion.
