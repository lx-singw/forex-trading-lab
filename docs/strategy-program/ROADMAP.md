# Phases, sprints and dependencies

[Program](README.md) · [Release requirements](GATES.md) · [Work packets](STRATEGIES.md) · [Record templates](RECORDS.md)

**Proposed sequence.** S01–S36 are local to this plan. Use `P23-Snn` on records so there is no conflict with the paused lab sprint series. No prior sprint resumes. Each row is a reviewable increment with a named accountable role. Split a large one into lettered increments before starting it if needed. Its exit criteria and downstream dependencies stay intact.

| Code | Accountable role | Responsibility |
| --- | --- | --- |
| P | Research lead | Scope, source interpretations, decisions, trial register |
| E | Simulation engineer | Event engine, accounts, reproducible runs and controls |
| F | Family implementer | Signal logic, scenarios and trace to a rule |
| D | Data steward | Rights, provenance, clocks, exposure and sealed partitions |
| Q | Independent verifier | Expected outcomes, failure injection, reproducibility and gate review |
| A | Analyst | Paired statistics, evidence limitations and final comparison |

These are functions to assign, not assumed staff. Use a different reviewer for decisive gates. With one developer, work sequentially and arrange independent review before release. A recorded dependency refers to accepted work, including prerequisites inherited through it. Gate meanings and failure paths are in [GATES](GATES.md).

## Phase 0 · Scope and specifications

**Closed 21 December 2026.** [S01 inventory](s01/README.md), [S02 definition pass](s02/README.md) and [S03 desk review](s03/README.md) complete. S04 can proceed with invented records. No source qualified and GD remains pending.

| Sprint | Lead | Needs | Deliverable and demonstration |
| --- | --- | --- | --- |
| S01 | P | Owner commissions build | Freeze inventory, boundaries and source revisions. Recover 23 policies, eight families, 12 references, seven matched and ten conditional rows, without touching earlier work |
| S02 | P | S01 | Resolve specification conflicts, define common adaptations, metric units and hypothesis IDs. Independent recount yields 42 core rows and 57 questions. **G0** |
| S03 | D | S01 | Produce a metadata-only access and exposure matrix, including publication overlap, warmup, paired history and blocked intervals. Demonstrate rejection of a renamed excluded file. A reasoned no-source finding is acceptable here |

## Phase 1 · Common simulation foundations

**Closed 21 December 2026 at [Sprint 09](s09/README.md).** [G1 passed for invented simulation](s09/G1.md). All 100 interrupted writers recovered. All 78 postings across 22 [S04 ledger paths](s04/WITNESSES.md) matched under three replay schedules.

| Sprint | Lead | Needs | Deliverable and demonstration |
| --- | --- | --- | --- |
| S04 | Q | G0 | Author tiny invented tapes and expected ledgers independently. Index the 356 original cases by collection, identify shared cases and assign a future test or audit to each. Prove the harness catches a deliberately wrong total |
| S05 | E | S04 | Build immutable inputs, sequencer, watermarks, fingerprints, event keys and run modes. Reject contradictory redelivery, receipt inversion and prohibited paths before reading payloads |
| S06 | E | S05 | Produce causal calendars, bars and pivots. Verify time changes, shortened sessions, simultaneous publications, delayed evidence and a peer known too late |
| S07 | E | S05 | Implement exact money, margin, quantity, reservations, rollover, drawdown and pause. Reconcile long, short, zero-size and split-size hand calculations, including overnight loss |
| S08 | E | S06, S07 | Integrate market and passive attempts, partial exits, forced exits and settlement. A single OHLC shape with two ordered tapes gives two predicted outcomes. A through-stop fill is protected immediately |
| S09 | Q | S08 | Crash at each critical transition, recover from durable state, rerun with other chunk sizes and reconcile every event. Missing protection or a missing terminal quote blocks a completed result. **G1** |

## Phase 2 · First complete comparison

**Closed 21 December 2026 at [Sprint 11](s11/README.md).** [Sprint 10](s10/README.md) reconciled the [native and adapted controls](s10/RECONCILIATION.md). [G2 passed](s11/G2.md) with JEA-A and both controls under two costs. All six synthetic accounts reconciled through restart.

| Sprint | Lead | Needs | Deliverable and demonstration |
| --- | --- | --- | --- |
| S10 | E | G1 | Add CASH and frozen C00 on invented inputs. Compare native reference behavior first, then account for every deliberate adaptation. Match flat cash and independently calculated C00 trades |
| S11 | F | S10 | Implement JEA-A end to end. Hand-trace H4 separation, daily target, a missed bid-only visit, a fill, gap and restart. Produce the three-account, two-cost demonstration with reconciled daily results. **G2** |

This is the first reviewable product. It exercises a genuine first-return rule before a second variation is built. If the explanation of one lost trade cannot be reconstructed, repair the shared system here.

## Phase 3 · Complete the eight families

**21 December 2026 · [S12 complete](s12/README.md).** ICT-C and its delayed comparator ran on the same synthetic observations under both costs. The [account record](s12/CONTRACT.md) explains New York cutoffs, remaining reward and settlement.

**22 December 2026 · [S13 complete](s13/README.md).** JEA-B and JEA-D passed synthetic policy checks. The [paired and weekly traces](s13/CONTRACT.md) cover the common H4 origin, an earlier A loss, the first hourly hold and weekend protection.

**22 December 2026 · [S14 complete](s14/README.md).** CL-A and CL-B passed synthetic policy checks. The [shared ledger and equal exits](s14/CONTRACT.md) preserve the gap and no-gap decisions through account rejection and partial settlement.

**22 December 2026 · [S15 complete](s15/README.md).** TM-D, ICT-B and B50-ICT passed the [gap, endpoint and price checks](s15/CONTRACT.md).

**22 December 2026 · [S16 complete](s16/README.md).** IE-A, IE-B, IE-C and IE-S passed the [shared recovery, defense, deeper contact and capacity checks](s16/CONTRACT.md).

**22 December 2026 · [S17 complete](s17/README.md).** ICT-G and G-return completed F3 on invented inputs. The [comparison](s17/CONTRACT.md) covers old gap freshness, contact timing and strict recovery.

**22 December 2026 · [S18 complete](s18/README.md).** TM-A, TM-E and E0 completed F4 on invented inputs. The [worked paths](s18/CONTRACT.md) cover the weekly opening exception, untouched targets and London exits across DST.

**22 December 2026 · [S19 complete](s19/README.md).** ICT-D completed F5 on invented inputs. [Worked decisions](s19/CONTRACT.md) verify the two breaches, recovery through New York midnight and disagreement with TM-E.

**22 December 2026 · [S20 complete](s20/README.md).** ICT-A, ICT-H and A0 began F6 on invented inputs. [Worked examples](s20/CONTRACT.md) verify independent peer timing, common signals and separate funding over two mornings.

**22 December 2026 · [S21 complete](s21/README.md).** ICT-F and CL-C bring F6 to four of five candidates. [Worked examples](s21/CONTRACT.md) verify the intervening candle, gap timing and the remaining protected half of a simulated sale.

**22 December 2026 · [S22 complete](s22/README.md).** TM-B and Mayne B50 complete the F6 build. [Worked comparisons](s22/CONTRACT.md) verify sweep depth separately from the breaker price and reconcile shared TM-D origins on invented quotes.

**22 December 2026 · [S23 complete](s23/README.md).** JEA-C and ICT-E complete F7. [Separate timing checks](s23/CONTRACT.md#during-the-wait) and the [three-account comparison](s23/CONTRACT.md#three-uses-of-the-far-edge) verify the different entry rules on invented quotes.

**22 December 2026 · [S24 and Phase 3 complete](s24/README.md).** TM-C completes F8. The [shared comparison](s24/CONTRACT.md#direction-and-opportunity-keys) preserves original H4 identities and opposite trade directions. All eight families have synthetic implementations. G3 remains scheduled for S27.

Open the [source-linked packets](STRATEGIES.md) for the detailed checks. Each member needs its own acceptance record, including both directions, invalidation, expiry, missed action and funded accounting. Passing one member cannot release a sibling.

| Sprint | Lead | Needs | Deliverable and demonstration |
| --- | --- | --- | --- |
| S12 | F | G2 | F1 ICT-C and delayed C+1h. Build ICT common bias and target. Prove hour boundaries and remaining reward after a missed gap |
| S13 | F | G2 | F2 JEA-B and JEA-D. Pair A/B at the same origin and show an A loss before B is ready. Test D's weekly change and market retest separately |
| S14 | F | G2 | F2 CL-A and CL-B. Resolve gap and no-gap branches before account filters. Demonstrate both rejecting and the two equal exits on a valid size |
| S15 | F | S12 | F2 TM-D and ICT-B with B50-ICT. Establish Mayne's H4 map and ICT morning map separately. Verify gap timing, endpoint path and different retracement rounding |
| S16 | F | G2 | F3 IE-A, IE-B, IE-C and S. Test common outer recovery, defense subset, deeper contact, no retry and changed capacity after a skip |
| S17 | F | S15 | F3 ICT-G and G-return. Contrast breach-time action with confirmed recovery, old gap freshness and the evidence delay on a contact quote |
| S18 | F | G2 | F4 TM-A, TM-E and E0. Prove weekly opening exception, untouched target and London exit across daylight changes |
| S19 | F | S12, S18 | F5 ICT-D. Require both sides in order and recovery through the correct midnight level. Reverse the breach order and check disagreement with TM-E |
| S20 | F | S15 | F6 ICT-A, ICT-H and A0. Test one raid with timely, absent, late and contradictory peer evidence. Compare raw A/H and separate funded paths |
| S21 | F | S14, S20 | F6 ICT-F and CL-C. Verify intervening candle vs gap and the gap already complete vs confirmed one candle later. Check short split protection |
| S22 | F | S15, S20 | F6 TM-B and Mayne B50. Isolate depth at the sweep from the eventual breaker price. Compare common origins with D |
| S23 | F | S13, S19 | F7 JEA-C and ICT-E. Check M10 slowing and the New York box independently. Demonstrate why the far edge has three different jobs across E, Judas and TM-E |
| S24 | F | S22 | F8 TM-C. Break the original block, test both sides on a retest and simultaneous competing origins. Reconcile TM-B/C/D direction and opportunity keys |

## Phase 4 · Controls, comparison and independent acceptance

**22 December 2026 · [S25 complete](s25/README.md).** The twelve incumbent accounts now have synthetic implementations. The [paired checks](s25/RECONCILIATION.md) distinguish native timing and costs from common execution. [S26](s26/README.md) records the [archive inventory](s26/ARCHIVE.md) and withholds all ten conditional references after [compatibility review](s26/REVIEW.md).

**22 December 2026 · [S27 complete](s27/README.md).** [G3 passed](s27/G3.md) for the 42 core accounts on invented paths. The [account review](s27/accounts.csv) retains each candidate, control and matched variant separately under both costs.

**22 December 2026 · [S28 complete](s28/README.md).** [Paired inference](s28/INFERENCE.md) and the [reports](s28/CONTRACT.md) retain all 57 questions, including constant and unavailable comparisons. The next two sprints cover rehearsal and independent acceptance.

**22 December 2026 · [S29 complete](s29/README.md).** Both artificial partitions reconciled across serial and sharded execution. The [audit contract](s29/CONTRACT.md) preserves all 40 withheld slots. Independent review followed in S30.

**22 December 2026 · [S30 complete](s30/README.md) · [G4 passed](s30/G4.md) · Phase 4 closed.** The two clean rehearsals matched on all 168 core cells. All 356 original cases and 1,062 variants are accounted for. Historical comparison remains blocked.

| Sprint | Lead | Needs | Deliverable and demonstration |
| --- | --- | --- | --- |
| S25 | E | G2 | Reconstruct C01–C08 and the two frozen voting rules. Reconcile indicators, abstentions, warmup, ties, timing, exits and funding against invented native traces |
| S26 | P | S03, S25 | Decide each of ten wider references and record the archive inventory. Use only metadata and invented paths for parity, capacity and calendar compatibility. GD decides actual development admission. Explain each exclusion. No legacy changes |
| S27 | Q | S16, S17, S21, S23, S24, S26 | Integrate 23 policies and seven diagnostics with 12 references. Prove cross-family isolation, all source checks applicable here, separate accounts, negative cases and control parity. **G3** |
| S28 | A | G2 | Build the statistical reference and report generator from invented account ledgers. Verify enumeration, common dates, known means, zero variance, Holm boundary and a missing comparator |
| S29 | E | S27, S28 | Run two artificial partitions end to end, all core rows and admitted extensions. Verify matrix completeness, deterministic sharding, forbidden-access tests, disk/time estimates and audit exports |
| S30 | Q | S29, S03 | Rebuild independently on clean inputs, exercise blind rerun and recovery, reconcile tests including all study-level cases, check leak and permission failures, and sign a release candidate. **G4** |

## Phase 5 · Qualify the study, then examine development only

**22 December 2026 · [S31 review complete](s31/README.md) · [GD blocked](s31/GD.md).** No source revision, dated scope, paired coverage or custody arrangement qualified. Validation stayed metadata-only. Phase 5 remains open. Do not begin S32.

| Sprint | Lead | Needs | Deliverable and demonstration |
| --- | --- | --- | --- |
| S31 | D | G4 and permitted source review | Qualify permitted development including paired coverage, clocks, warmup and exits. Check validation metadata and separation only. Defer price-dependent holdout checks to S35. **GD** for the full scope, or a separately authorized development-only subset, or stop |
| S32 | D | GD and count scope | Produce authorized development feasibility counts only. Reconcile event funnels and minimum plausible sample size. Keep blocked and rare policies. Do not change dates using observed results. **GC** |
| S33 | A | GC and development scope | Run the registered development cells only. Reconcile fills, rejections, paired outcomes and robustness. Log every issue and any new trial. **GE** or return to the affected build gate |

## Phase 6 · Freeze, validate once and decide

| Sprint | Lead | Needs | Deliverable and demonstration |
| --- | --- | --- | --- |
| S34 | P | GE | Reconcile full trial history, lock source, calendar, tests, runtime and outputs. Rehearse with a dummy holdout and obtain recorded release authorization independent of the analysis. **GV** |
| S35 | D | GV | Execute the sealed validation batch once, including price-dependent quality checks. Close access, account for every cell and attest output hashes before reporting. A failed or exposed run retains its evidence status. **GR** |
| S36 | A | S35 disposition | Report the complete comparison or a documented invalidation. Independent review reproduces summaries from sealed outputs. Decide reject, inconclusive or further independent research for each claim. **GF** |

## Scheduling and control of scope

- **Next work** — The [server review](gd-server/README.md) leaves the separate archive question open. Keep the [draft documentation questions](gd/REQUEST.md) unsent per the owner's decision. Use the [GD qualification plan](gd/PLAN.md) and hold at GD pending [new scoped evidence](s31/CUSTODY.md). No approved development subset exists. Keep validation metadata-only. Preserve the [ten conditional decisions](s26/coverage.csv). Serialize modifications to common timing and funding.
- **Critical dependency**. The strategy branches converged at S27. S29 reconciled the G3 accounts with the S28 reports. S30 reproduced the synthetic evidence. The [S31 review](s31/QUALITY.md) confirmed the [S03 source block](s03/README.md). The synthetic release does not resolve historical data eligibility.
- **Capacity**. Plan one reviewable increment per available owner at a time. Size by fixtures, state transitions, unresolved source decisions and integration risk. The [S11 capacity review](s11/G2.md#review-findings-and-capacity) measured about 521 in-memory account deliveries per second and 44 including a journal restart per cell. The [S27 reforecast](s27/G3.md#capacity) measures the broader in-memory check under concurrent load. The [S29 measurements](s29/README.md#capacity-under-concurrent-testing) separate in-memory sharding and reporting from [durable recovery](s29/CAPACITY.md). Do not promise a calendar completion date before source access and validation horizon are known.
- **Scope protection**. If capacity is constrained, defer optional parity beyond a documented S26 disposition and cosmetic reports first. Never drop a primary rule, case, cost, failure, partition check or multiplicity slot to recover time. An incomplete panel is labeled incomplete.
- **Closure**. Use [the sprint record](RECORDS.md) at every increment, including blocked work. Record review, issues, verification and residual risk, then commit intended changes and push to main under project rules. Preserve paused work at every step.
