# Simulation design and integration boundaries

[Program](README.md) · [Policy packets](STRATEGIES.md) · [Comparators](COMPARATORS.md) · [Data contract](DATA.md) · [Verification](GATES.md)

**Implementation status.** [Sprint 05](s05/README.md) introduced the [offline package](../../src/forex_demo_lab/program23/__init__.py), isolated tests and separate command for invented data. The [S05 input contract](s05/CONTRACT.md) governs synthetic delivery. [Sprint 06](s06/README.md) added the [calendar and publication contract](s06/CONTRACT.md) for bid bars, confirmed pivots and paired timing. [Sprint 07](s07/README.md) implemented the [synthetic funding book](s07/CONTRACT.md). [Sprint 08](s08/README.md) integrated [simulated execution and settlement](s08/CONTRACT.md). [Sprint 09](s09/README.md) added [durable recovery](s09/CONTRACT.md) and passed [G1](s09/G1.md) for invented inputs. [Sprint 10](s10/README.md) added the [CASH and C00 reference contract](s10/CONTRACT.md). [Sprint 11](s11/README.md) integrated [JEA-A and daily comparison](s11/CONTRACT.md) with both controls and passed [G2](s11/G2.md) on invented inputs. [Sprint 12](s12/README.md) introduced the [shared ICT daily plan and timed gap comparison](s12/CONTRACT.md). [Sprint 13](s13/README.md) added [paired H4 observations, M15 confirmation and weekly review](s13/CONTRACT.md) with separate funding and recovery. [Sprint 14](s14/README.md) added [common CL chart decisions and equal exits](s14/CONTRACT.md) with independent account reconciliation. [Sprint 15](s15/README.md) added separate [H4 and morning maps](s15/CONTRACT.md) and restart checks before and after commitment. [Sprint 16](s16/README.md) added [Inter Equity signal and account reconciliation](s16/CONTRACT.md#reconciliation-and-recovery), including different slot availability after a skip. [Sprint 17](s17/README.md) added [Turtle Soup and G-return replay](s17/CONTRACT.md#comparing-and-replaying), including recovery of the first contact before the comparator claims a slot. [Sprint 18](s18/README.md) added [weekly and London accounting and recovery](s18/CONTRACT.md#accounting-and-recovery) with separate New York and London clocks. [Sprint 19](s19/README.md) preserves the first New York opening bid and both [ordered excursions](s19/CONTRACT.md#breach-order-and-midnight-recovery) through restart. [Sprint 20](s20/README.md) evaluates [independent peer evidence](s20/CONTRACT.md#evidence-available-at-the-cutoff) at EURUSD publication and diagnoses late proof after settlement. Keep the existing CLI, settings, compiled artifacts and parked sources untouched. Pin libraries and runtime versions before qualification. Preserve the dependency-free runtime where possible. Isolate statistical dependencies in a reviewed analysis environment.

## 1. Separate the moving parts

| Proposed component | Owns | Required boundary |
| --- | --- | --- |
| Registry and run controller | Typed rule, control, cost, availability, trial and calendar manifests | Validate the whole request before opening inputs. Refuse unknown or extra keys, incompatible hashes and unsupported modes |
| Admission and clock | Allowed date spans, paired quotes, revisions, receipt order, scheduled events, watermarks | Emit an immutable prefix of what was known. Never pass a file handle, future index or final bar to a strategy |
| Grids and primitives | Causal bid and authorized midpoint bars, confirmed swings, candle geometry, true range, zones and projected levels | Cache by complete input and definition including price basis, timezone, boundary, lookback, lag and tie policy |
| Educator contexts | Each educator's bias, target, session, visit records, selected parents and deadlines | Publish immutable versioned facts with origin time, confirmation time, availability, reference keys and invalidation |
| Family transitions | F1–F8 ordered predicates for setup progress, rejection and expiry | Reuse transitions only with identical semantics. Each card chooses its actual event sequence, prices and exception handling |
| Individual policies | 23 decision modules, seven matched variants and separate adapters for admitted comparators | Emit intentions and reason codes, including independent abstentions. No access to peer accounts, future bars or broker functions |
| Risk and execution | One commitment, prices, remaining risk, margin, fill, protection and forced close | Operate only on an account-local state and supplied quote. No account or terminal API |
| Funding and journal | Exact cash, quantities, open liquidation value, charges, pause, peak, recovery and immutable evidence | Every delta carries the event and rule responsible. Replay must reconcile without duplicate effects |
| Analysis | Coverage, paired opportunity and daily panels, uncertainty, concentration and reports | Read sealed outputs only. No feedback into strategy selection, data access or fills |

Treat [existing lab engines](COMPARATORS.md) as separate reference implementations. Review pure functions for reuse with identical semantics. For example, hourly signal calculations might transfer while opening on an H1 boundary would violate a later publication clock. Preserve the original output, the adapted decision and the first reason they differ. Never use the new implementation to generate its own expected values.

## 2. Minimal interfaces to freeze in S02

| Record | Mandatory contents |
| --- | --- |
| Study manifest | Study, revision, purpose, previous trials, permitted partitions, participant IDs, assumption differences, configuration hashes, stop conditions, random generator, authorization and output allowlist |
| Observation | Instrument and source revision, sequence and identity, UTC source and receipt bounds, local order, quote sides and update flags, clock segment, tradeability, coverage and correction state |
| Published fact | Grid and definition, interval, dependencies, latest supporting event, confirmation and publication times, expiry, values, originating scope and validity |
| Opportunity | Parent and child IDs, direction, known references, location, eligibility steps, first veto, raw trigger, deadline, policy ID, unknown evidence and terminal disposition |
| Intent | Unique attempt ID, origin, readiness, validity interval, priority, market or limit, chart level and stop reference, objective, room, exit schedule and cancellation rules |
| Commitment and execution | Price side, frozen spread, actual executable price, consumed attempt, ordered quantity changes, exposure, reservation, margin, partial quantities, fees, reason and event links |
| Mark and checkpoint | Prior state digest, cursor, price facts, cash flows, liquidation equity, daily reference, latch, peak, financing cursor, pending liabilities and new digest |
| Result | Anonymous cell and trial IDs, qualified calendar, status, reconciliations, first discrepancy, evidence hashes, definitions, counts and precision of display |

A lineage key for an opportunity follows the actual chart origin across variants. An execution key includes the policy revision, account cell, origin and attempt. A redelivered event shares its original identity. Separate observations with the same timestamp remain separate. Exclude credentials, terminal locations and account identifiers from schemas, exceptions and logs.

## 3. Replay and state evolution

Apply [P23-G0.1](s02/DEFINITIONS.md) and the [per-account ledger](s02/adaptations.csv). They fix the comparison rules, including rollover, integer hourly levels and the meaning of the ICT/H08 injection. Phase 1 verified common simulation and replay. Family implementation and historical admission remain ahead.

1. **Admit and order.** Validate [coverage](DATA.md) and monotonic sequence. A scheduled break differs from a missing quote interval. Drop only exact redelivery of the same ID. Reject conflicting content, ambiguous material ordering or late changes that invalidate a published fact. A tie-breaking software sort cannot repair unknown market order.
2. **Process all due clock events.** Close entry windows, expire commitments and apply cutoffs before an equal-time quote. Advance every UTC rollover, even during closures. Capture the pre-charge reference, settle financing, test the loss latch and preserve remaining protection. Track session boundaries in their own clocks.
3. **Honor previous obligations.** On an executable observation, resolve existing protection and objectives before timed liquidation. An already active limit can fill before a newly learned price cancellation. Attach protection at the fill and check that very quote, including a jump through both prices. Book cash and quantity before the next decision. Revalue and check the pause after each material event.
4. **Apply price vetoes, then resolve waiting attempts in policy order.** Always check current touches against known levels first. For ComLucro and JeaFx apply step 5 and its invalidations before an old attempt. For Inter Equity, Mayne, ICT and the active hourly controls resolve that eligible attempt before step 5. See [P01–P12](s02/PRIORITY.md). Never re-enter on an event releasing an occupied slot.
5. **Publish new evidence causally.** Finalize bars when both the interval and receipt evidence permit. At simultaneous publications process larger grids first. Never count an earlier child range toward a newly available parent. A pivot belongs to the historical candle but becomes knowable only after the requisite subsequent observations. New actions require fresh quotes. Preserve all intervening touches.
6. **Commit atomically.** Append reasoned transitions, cash, marks, deadlines and the cursor together. No reconstruction may erase a spent first visit. A terminal obligation survives the end of an input chunk.

The common delay for the 23 is **two seconds after the last required availability**, including any triggering contact or peer observation needed by the rule. Both source and receipt of the new actionable quote must be strictly later, with supported clock bounds. The first eligible quote consumes the attempt, including a spread rejection. A new limit cannot fill on its activation quote. This processing allowance is hypothetical and never supplies missing receipt evidence. Explicitly record adaptations to control clocks. Source-specific exceptions such as the weekly opening and scheduled liquidations keep their own deadlines.

Keep a chart ledger independent of money. An origin can progress through eligibility, signal and expiry while a funded account is busy. A committed account can be waiting for a decision, resting, filled, partly exited, settling or closed. Permit at most one commitment and no automatic retry or reversal. Reconcile every consumed key with an outcome. Account state that is inconsistent or ambiguous halts fresh risk.

## 4. Execution and funding contract

Pin these proposed assumptions to [003 base](../../config/tick-pilot-003.json) and [003 adverse](../../config/tick-pilot-003-adverse.json). Verify each field at freeze. Price grid and allowed terms need source evidence. Assumptions do not establish broker terms.

| Parameter | Base | Adverse |
| --- | ---: | ---: |
| Initial USD per account | 10,000 | 10,000 |
| Planned fraction per entry / daily pause | 0.25% / 1% | 0.25% / 1% |
| Contract size / leverage | 100,000 / 10 to 1 | 100,000 / 10 to 1 |
| Minimum / step / maximum lots | 0.01 / 0.01 / 1 | 0.01 / 0.01 / 1 |
| Decision spread cap | 1.5 pips | 1.5 pips |
| Market and protective slippage | 2 points | 5 points |
| USD commission per lot round trip | 7 | 10 |
| Overnight USD per lot long / short | −3 / −1.5 | −6 / −3 |

- **Prices.** For the proposed EURUSD grid one point is 0.00001, ten points are a pip and one point per lot is USD 1. Use integer ticks and lot steps with exact cash arithmetic until display. Reject unrepresentable conversions. Market buys pay ask plus slippage and sells receive bid less slippage. On a later quote require ask ≤ L for a buy or bid ≥ L for a sell. Fill the whole educator limit exactly at L with no price improvement. ComLucro adds activation spread to the chart buy limit. The other passive educator rules use the chart limit itself. Follow each source's rounding and static short-side price translation.
- **Exits.** Long protection uses bid and short protection uses ask. Stop at the first executable side through the trigger with adverse slippage. No spread veto on exits. Cap favorable jumps at the target. A jump through both ComLucro objectives settles each half at its own price. A stop is never a guaranteed maximum loss. Preserve three split policies with the original stop on the residual and twenty full-exit policies. Enforce the nine daily time exits in local civil time. An ordinary 2R room requirement does not replace the actual objective.
- **Cash.** Charge half round-trip commission on entry and the remainder in proportion to each exit. Use actual spread once through the sides. Charge the elapsed weekday on remaining lots at UTC midnight, triple Wednesday, zero weekend. Keep all fractional fees. Mark open exposure to executable liquidation including slip and unpaid exit fee. No second fee when reconciling an earlier mark with cash settlement.
- **Budget.** For flat equity W and day reference D, allow at most `max(0, min(0.0025 W, W − 0.99 D))` while eligible. Reduce for any specified smaller risk weight. For the educator rows divide by ordinary per-lot loss of stop distance in points plus protective slippage in points plus round-trip commission in USD. Entry slip is already in the market price. Apply exposure limits and available margin including opening commission. Provisional margin is `100000 × entry × lots / 10` USD. Round down to the legal grid, then to even steps for ComLucro. Reject undersize, insufficient room or unknown constraints. Reserve at activation and recheck obligations on fill. Never discard an observed adverse fill.
- **Loss pause.** Start D at funding, then take the last supported executable mark before each UTC financing charge and reopening gap. At equity ≤ 0.99D latch the pause, cancel unfilled risk, keep active protection and block recovery sizing. Intraday recovery cannot clear it. Unresolved margin calls, incomplete day transitions, nonpositive equity or unsupported liquidation require an explicit incident disposition.
- **Boundaries.** Predeclare last new commitment, liquidation start and final usable close interval inside each partition. Prior protection takes precedence. Preserve unresolved liabilities when no valid price arrives. No next-partition close, position, pending plan, account transfer, pooled portfolio or martingale.

## 5. Operations for research

Use separate invented, metadata-review, development-count, development-performance, sealed-validation and report-only modes. The build starts with invented input only. Accept a scoped manifest rather than arbitrary paths. Forbid network, process launches, terminal access and credentials in replay. Keep generated data and reports in approved ignored storage with restricted access, bounded retention and redacted diagnostics. A Git ignore rule alone provides no isolation.

Stream the admitted prefix and share immutable facts across account cells only when hashes match. Checkpoint forming bars, history buffers, spent references, competing intents, protection and all funding state. Detect truncation and incompatible versions. Resume only verified contiguous journals within an authorized run. A one-use validation token cannot be reset to retry. Record resource limits and halt safely before publishing partial output as final. Require serial, chunked and worker-order equivalence before enabling parallelism.

No order adapter belongs in this build. Keep automation disabled. A separately approved future demo project would have to verify actual account type and reject real, contest, unknown or changed accounts on startup and again before submission, with duplicate, restart, stop and loss-limit tests. No server-name inference, live switch or operational work is part of this plan.
