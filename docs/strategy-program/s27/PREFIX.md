# S27 · Evidence available at each decision

[The trade witnesses](../../../tests/program23/g3_tapes.py) give each of the 23 candidates and seven matched accounts an invented path that reaches a funded entry. Each matched pair uses the same EURUSD observations. ICT-H has a separate timely GBPUSD witness. A and B at JeaFx also share an input, as do B and D at Mayne. Across these individual paths each profile has 32 entries. Both Silver Bullet clocks enter twice and the other 28 accounts enter once each. The charts have different invented calendars and warmups. Counts here test the mechanics of each account and cannot support a performance comparison.

## Prefix checks

[The tests](../../../tests/program23/test_s27_prefix.py) run at base cost. The comparison starts with the same immutable pre-funding history. An uninterrupted branch supplies the reference. A second branch stops after each signal, ticket transition, veto, rejection, fill and financing posting. Each path has at least three such cutoffs. At each cutoff the current account and ticket must match the reference before any further deliveries. An exact redelivery produces no second receipt.

One continuation from each cutoff receives a different future. Every subsequent EURUSD bid and ask moves 2,000 points against the first signal, except that the final quote moves up 5,000 points from the original. The stream retains its timestamps, spreads, source identities and watermark schedule. Each substitution changes the final evidence digest. At least one substitution per path must change settled cash, so a completely unresponsive account fails. The original continuation still settles to the uninterrupted result.

The test retains each earlier receipt as the changed future runs. It compares the [canonical encoding](../../../src/forex_demo_lab/program23/evidence.py) of the retained receipts with the reference by delivery order, including chart evidence, account state, intents, fills and exact postings. Pre-funding receipts are compared with their bytes saved before branching. Truncation leaves a pending order or open position intact. Only complete continuations call settlement.

| Source | Accounts | Additional check |
| --- | --- | --- |
| [CL/S10](../../comlucro/VERIFICATION.md) | A, B, C | Includes reservation, entry and both half exits on each path, including a sale for B. |
| [JEA/G12](../../jeafx/VERIFICATION.md) | A, B, C, D | Change A's H4 after its first two hours and B's M15 after its opening quote. Each bar remains unpublished at the cutoff. Its opening and publication time agree while its final prices change. [The common-start test](../../../tests/program23/test_s27_history.py) separately withholds eligibility at 119 of 120 weeks. |
| [IE/V01](../../inter-equity/VERIFICATION.md) | A, B, C, S | Compare the same outer setup through each policy's own trigger and execution clock. |
| [TM/V01](../../trader-mayne/VERIFICATION.md) | A, B, C, D, E, B50, E0 | Repeat A with exposure through another weekend and nonzero financing before a gap exit. |
| [ICT/V01](../../ict/VERIFICATION.md) | A through H, A0, B50-ICT, C+1h, G-return | Require a newly published high above every original bid on each replacement. Hold the peer evidence fixed. [S20](../s20/README.md) separately changes that evidence. |

## ICT/Q12 · Same candles, different eligibility

Two [Turtle Soup](../s17/README.md) bids arrive at the same millisecond in the raid candle, each with its own source sequence and delivery order. Prices below are point offsets from the fixture base of 110,000. The breach level J is 1,220.

| Proven order | Consequence |
| --- | --- |
| 1,225 then 1,219 | The second update breaches J. Later gap contact leads to an entry and target exit. |
| 1,219 then 1,225 | The first update breaches J. The second returns before contact and retires the opportunity. No signal or fill follows. |

Every published bar has the same time, frame, open, high, low, close and observation count across these paths. The event prefixes differ at the first swapped update. Overlapping receipt intervals, conflicting reuse of a source identity and a missing sequence each halt the account and prevent completion. A separate actionable quote nominally clears the processing delay by one millisecond. Its earliest possible source time equals the deadline, so the account halts before entry.

These [verification cases](../../ict/VERIFICATION.md) establish behavior for the prescribed invented mutations. They do not establish the ordering quality of any historical stream or authorize access to one.
