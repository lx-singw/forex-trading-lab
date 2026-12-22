# S31 · Source and quality review

[Gate GD](GD.md) · [Route decisions](routes.csv) · [Evidence checklist](proofs.csv) · [Clock and grid rules](../DATA.md) · [Account coverage](ACCOUNTS.md)

**22 December 2026 · No permitted development input.** The first failure is A01, before any request. No P23 owner grant identifies a revision, purpose, accounts and dated retrieval envelope. No observation was inspected to reach that conclusion. Actual quote quality, continuity, earliest missing event, history sufficiency, supported charges and joint availability remain unknown.

## What changed after S03

D compared the [S03 review](../s03/README.md) at `d6d4bf079d09c5cd5fb6b92ff8a28d1b13123a87` with the [G4 baseline](../s30/G4.md) at `89fcfac01adf6a566570d4b462eeebe1c165e2da`. The 27 intervening commits cover P23 S04–30. The 489 changed paths comprise three handoffs, 184 program documentation or verification files, 118 program package files and 184 program tests. The SHA-256 of `git diff --no-renames --name-only -z` between those commits is `dd91e7d0e434a217e715b5f6f90e8931a17c0abb9b1f30d8c9ad3139df942979`. This identifies the review interval. The decision also uses the substance of the handoffs, program registers, [access limits](../s01/ACCESS.md), [conditional review](../s26/REVIEW.md), synthetic release and the current instruction.

- S26 added conditional dependencies. S27 fixed core dispatch. G4 supplied evidence of deterministic software behavior, including synthetic partition boundaries. These leave the S03 market evidence unchanged.
- The reviewed record contains no later P23 source submission, scoped acquisition permission, dated allocation, cleared peer or custodian appointment. There is no registration of a narrower exercise. A request to review eligibility does not grant rights to a product or protected period.
- No scan of parked inventories, private storage or ignored data, provider research, price request, content hash or preview was used. The finding is bounded to the available project evidence. It says nothing about unreviewed products or the quality of unsampled observations.

## Route reconciliation

Join `Snn` in [routes.csv](routes.csv) to `Snn-EUR` and `Snn-GBP` in the [source register](../s03/sources.csv) for exact product name, revision, clock, rights, remedy and provenance. IDs here refer to routes only. S01–S40 are documented leads or inventories. S41 and S42 reserve two possibilities, historical and prospective. Each row gives one decisive EURUSD limitation. The GBPUSD disposition is independent.

| Symbol | Missing proof | Insufficient as described | Parked | Admitted |
| --- | ---: | ---: | ---: | ---: |
| EURUSD | 21 | 13 | 8 | 0 |
| GBPUSD | 34 | 0 | 8 | 0 |
| Total | 55 | 13 | 16 | 0 |

All 84 rows remain `desk_review` with interval `UNASSIGNED`. The sole named product revision, S15-EUR 1.0.1, describes single-price ticks followed by hourly bars. The other 83 revisions are unverified. Changing the broker label or adding a modeled spread cannot supply missing sides or reception order. A parked row keeps that restriction regardless of apparent technical fitness.

S06 documents precise labels. S20 records time at a particular point. S21 concerns capture at a venue, S22 an engine send time, and S25 has study-specific dealer and receiver clocks. Each needs an applicable receiver, defensible order, continuity, dated scope and rights. In particular, the short restricted S25 period cannot meet the horizon. No path supplies an authorized GBPUSD schedule with proven finality. Joining two different providers would still require independent rights, matching intervals and common timing evidence. Neither the same route name nor a Cartesian product of leads establishes one usable pair.

## Quality decision by dependency

The [19 evidence rows](proofs.csv) apply to both instruments within their roles. `ABSENT` means that the required P23 grant, allocation or control is absent from this review. `UNVERIFIED` means that the reviewed descriptions cannot establish the requirement. A01–A06 are covered by [custody](CUSTODY.md) and [exposure](EXPOSURE.md). A07–A12 remain unverified. Q01–Q07 were **not run** on development. For validation all seven are **deferred to S35**, conditional on a future GV release. Even aggregate validation counts and gap summaries remain closed.

| Dependency | Evidence needed from a permitted development revision |
| --- | --- |
| A07, Q04 · Instrument and calendar | Identify venue, alias, tick grid, digits, currencies, contract, stop and lot rules, holidays, breaks, Sunday opening, shortened sessions and revisions. Record civil labels, offset, pinned zone version, UTC bounds and publication times. Build half-open bars from original updates. Establish availability after close and finality. A schedule alone cannot confirm first contact or an opening price |
| A08, Q01–02 · Clocks and sides | Identify source, recording and receiving points, timestamp convention, precision, independent uncertainty bounds and drift monitors. Fix tolerable age, transport, opening lag, gaps and finality before viewing outcomes. Reconcile snapshots, flags, both executable sides, exact duplicates, conflicting identities, same-time sequence and reconnects. Preserve corrections at arrival. Stop if the adapter cannot represent them or material order is ambiguous |
| Q03 · Completeness | Per revision, instrument and expected session reconcile source totals with unique updates, duplicate counts, first and last eligible times, longest gap, every quiet interval and outages. A sequence gap, absent end proof, loss or unexplained reset is unknown. A verified quiet interval can still lack a required executable mark |
| A09, Q06 · Contract and economics | Require effective conversion, leverage and margin rules, executable spread support, dated fee units, commission basis, cutoffs and carry multipliers. Reconcile active orders and liability through gaps, daily marks, local deadlines and the final in-scope quote. Preserve unsupported terms as unresolved |
| A10, Q05 · Paired coverage | Verify GBPUSD separately through each scheduled M5 boundary needed by ICT-H, including preload and first eligible day. Reconcile finality on both feeds at the primary cutoff using a common order or strictly disjoint supported time bounds |
| A11 · Sufficiency | Prove the [complete calendar](EXPOSURE.md) and [policy minima](ACCOUNTS.md) including earlier visits, longer lookbacks and exits. Require three contiguous funded development years and two later untouched validation years at minimum. Calendar length alone cannot establish trade frequency or power |
| A12, Q07 · Repeatability | Bind source, software, definition, calendar, dependency and configuration revisions. Independently rebuild coverage, ordered bars, publication and restart evidence. Compare counts and digests and retain the first divergence. No measured historical event envelope or resource reserve exists. [S29](../s29/CAPACITY.md) had at most 123 deliveries per measured shape and inherited ceilings of 4,096 deliveries, 8 MiB per record and 128 MiB per journal |

### Cost and settlement consequences

The [frozen simulation](../ENGINEERING.md#4-execution-and-funding-contract) uses USD 10,000 per account, 100,000 units per lot, 10:1 leverage, 0.01 lots minimum and step, 1 lot maximum, a 1.5 pip decision spread cap and EURUSD 0.00001 points. It assumes 2 or 5 points of market and protective slippage, USD 7 or 10 per lot round trip and long/short daily debits of USD 3/1.50 or 6/3. These are declared base and adverse scenarios. No route proved historical applicability. Use actual bid and ask once, never substitute the cap for measured spread or add it twice.

Require exit-side marks before UTC financing, Wednesday triple and weekend zero under the [common convention](../s02/DEFINITIONS.md), protection on reopening, partial exits, cash marks and permitted final settlement. A gap can exceed planned loss. A missing mark or unresolved final liability blocks every dependent comparison. No next-partition close, substituted provider, fabricated quiet day, imputed return or selective denominator is available.

### ICT-H and the cutoff

Keep ICT-A's EURUSD raid S, confirmation N, publication and instruction fixed. Recover both markets' original extremes in S. Use every complete, identical UTC M5 interval **after S through N**. On a buy EURUSD must hold strictly above its raid low while GBPUSD breaks its own low. Mirror at highs for a sale. A timely tie or non-extension declines the trade. Proven lateness is a miss. Missing bars, uncertain ordering, drift or unsupported revision leave the result unresolved. The two-second processing delay gives no extra time for the peer. No nearest bar, forward fill, replacement pair or GBPUSD position is allowed. See [S20](../s20/README.md).

## Invented checks

The [short session](quality.py) uses abstract milliseconds. Four unique updates, one redelivery and one finality proof give M5 counts 2, 0 and 2. A quiet middle interval requires continuity, a control total and positive finality. The first and last updates are at 0 and 899,900 with a 300,100 gap between the middle updates. The 5 ms transport limit, opening strictly before 600,005, 100 ms age bound at marks 300,000 and 900,000 and finality by 900,010 are fixture constants only.

The [quality tests](../../../tests/program23/test_s31_quality.py) remove the final quote and renumber the proof, inject duplicates and conflicts, stale sides, timing errors and unannounced breaks. Joint-clock examples remove S, an intervening bar and N in turn, shift a boundary and distinguish a proven late arrival by one millisecond from uncertain ties. These checks interrogate existing synthetic components. They neither choose historical tolerances nor certify any source.
