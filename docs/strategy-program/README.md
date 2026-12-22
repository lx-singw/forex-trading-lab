# Forex Demo Lab · the 23-strategy program

**22 December 2026 · Phase 5 · 31 of 36 sprints reviewed · GD blocked**

[Sprint 01 froze the inventory](s01/README.md). [Sprint 02 resolved all three conflicts](s02/README.md) and approved the offline definitions for 42 core accounts and 57 directed questions. The [adaptation ledger](s02/adaptations.csv) keeps the ten conditional accounts withheld.

[Sprint 03 reviewed availability, eligibility and exposure](s03/README.md). No source or interval met the evidence requirements. The [coverage matrix](s03/coverage.csv) records 168 blocked core cells and 40 withheld conditional cells. No historical comparison ran.

[Sprint 04 established 50 synthetic scenarios](s04/README.md), including [hand-posted account ledgers](s04/WITNESSES.md). All 356 source cases have test or audit assignments. The harness detected a deliberately wrong cash balance.

[Sprint 05 implemented the offline sequencer](s05/README.md). The [input contract](s05/CONTRACT.md) defines event identities, clock order, finality and replay fingerprints. Only the built-in invented demonstration is admitted.

[Sprint 06 added causal calendars, bars and pivots](s06/README.md). All 50 synthetic tests passed. The [verification map](s06/coverage.csv) links the 19 assigned source cases and their 66 variants to named tests.

[Sprint 07 implemented exact accounting and funding](s07/README.md). All 78 postings matched the independent Sprint 04 ledgers. The [funding contract](s07/CONTRACT.md) describes sizing, margin, reservations, rollover, drawdown and loss pauses. The [verification map](s07/coverage.csv) covers 10 source cases and 45 variants.

[Sprint 08 integrated simulated execution](s08/README.md). The [execution contract](s08/CONTRACT.md) covers market and limit orders, immediate protection, exits and settlement. All 78 synthetic postings matched. The [verification map](s08/coverage.csv) covers 38 source cases and 114 variants.

[Sprint 09 closed Phase 1](s09/README.md). The [G1 review](s09/G1.md) confirmed recovery across 100 process interruptions and exact agreement across three replay schedules for all 78 postings. The [recovery contract](s09/CONTRACT.md) and [verification map](s09/coverage.csv) cover 17 cases and 93 variants.

[Sprint 10 implemented CASH and C00](s10/README.md). The [reference contract](s10/CONTRACT.md) and [reconciliation](s10/RECONCILIATION.md) document the frozen tick behaviour, four invented cells, common adaptations and binary arithmetic exceptions.

[Sprint 11 closed Phase 2](s11/README.md). The [G2 review](s11/G2.md) accepted JEA-A, CASH and C00 under both costs on the same invented inputs. The [hand trace](s11/CONTRACT.md) reconciles a bid-only miss, a gap loss, 18 daily closes and recovery. The [verification map](s11/coverage.csv) covers 13 source cases and 41 variants.

[Sprint 12 implemented ICT-C Silver Bullet and delayed C+1h](s12/README.md). The [timing and price trace](s12/CONTRACT.md) follows an early miss, a 149-point rejection and an exact 2R activation through the two New York schedules. The [verification map](s12/coverage.csv) covers 12 cases and 28 variants.

[Sprint 13 implemented JEA-B and JEA-D](s13/README.md). The [worked examples](s13/CONTRACT.md) compare JEA-B with JEA-A at the same H4 origin and follow JEA-D from weekly review through a market retest and weekend gap. The [verification map](s13/coverage.csv) covers 13 cases and 45 variants.

[Sprint 14 implemented CL-A and CL-B](s14/README.md). The [shared H4 ledger](s14/CONTRACT.md#three-keys-on-one-tape) records the gap decision before account checks. The [worked exits](s14/CONTRACT.md#execution-and-equal-exits) reconcile both halves and the [verification map](s14/coverage.csv) covers 13 cases and 41 variants.

[Sprint 15 implemented TM-D, ICT-B and B50-ICT](s15/README.md). The [Mayne gap clock](s15/CONTRACT.md#mayne-origin-and-gap-clock) waits for the next candle. The [ICT price comparison](s15/CONTRACT.md#four-independent-fill-outcomes) covers all four fill outcomes. The [verification map](s15/coverage.csv) covers 30 cases and 72 variants. Both F1 and F2 now have synthetic implementations.

[Sprint 16 implemented IE-A, IE-B, IE-C and IE-S](s16/README.md). The [shared recovery](s16/CONTRACT.md#shared-recovery) feeds four separate books. [An earlier skip](s16/CONTRACT.md#capacity-after-a-skip) leaves IE-B free to act while IE-A is still occupied. The [verification map](s16/coverage.csv) covers 44 cases and 103 variants.

[Sprint 17 implemented ICT-G Turtle Soup and G-return](s17/README.md), completing F3 on invented inputs. The [worked sequence](s17/CONTRACT.md#worked-sequence) separates first breach, gap contact and strict recovery. The [verification map](s17/coverage.csv) covers eight cases and 16 variants.

[Sprint 18 implemented TM-A, TM-E and E0](s18/README.md), completing F4 on invented inputs. The [weekly opening](s18/CONTRACT.md#weekly-opening-exception) and [London settlement](s18/CONTRACT.md#london-settlement-across-dst) follow separate local calendars. The [verification map](s18/coverage.csv) covers 17 cases and 42 variants.

[Sprint 19 implemented ICT-D](s19/README.md), completing F5 on invented inputs. [Reversing the two breaches](s19/CONTRACT.md#disagreement-with-tm-e) changed which account entered even with identical range edges. The [verification map](s19/coverage.csv) covers eight cases and 17 variants.

[Sprint 20 implemented ICT-A, ICT-H and A0](s20/README.md), starting F6 on invented inputs. [Four peer histories](s20/CONTRACT.md#four-peer-histories-on-the-same-raid) leave A unchanged. The [two-day comparison](s20/CONTRACT.md#two-independent-mornings) preserves each account's capital. The [verification map](s20/coverage.csv) covers 21 cases and 55 variants.

[Sprint 21 implemented ICT-F and CL-C](s21/README.md). On the [same 09:00 break](s21/CONTRACT.md#the-same-0900-break) an early return can fill both before ICT-A has a gap. [Split sale checks](s21/CONTRACT.md#split-sale-protection) preserve the original stop on the remaining half through restart. The [verification map](s21/coverage.csv) covers 12 cases and 31 variants.

[Sprint 22 implemented TM-B and Mayne B50](s22/README.md), completing F6. The [shared TM-D origin](s22/CONTRACT.md#one-h4-origin-and-two-clocks) shows where the M15 breaker and M5 gap diverge. [Two H4 origins](s22/CONTRACT.md#the-depth-filter-and-later-capacity) distinguish a depth rejection from a busy account. The [verification map](s22/coverage.csv) covers 12 cases and 30 variants.

[Sprint 23 implemented JEA-C and ICT-E](s23/README.md), completing F7. Separate tests verify the M10 slowdown and New York box. [Three accounts on the same quotes](s23/CONTRACT.md#three-uses-of-the-far-edge) distinguish an untouched target, a prior breach and a later expansion. The [verification map](s23/coverage.csv) covers 14 cases and 40 variants.

[Sprint 24 implemented TM-C](s24/README.md) and completed Phase 3. [Both retests](s24/CONTRACT.md#both-retests) and [competing origins](s24/CONTRACT.md#simultaneous-and-staggered-origins) passed on invented quotes. The [shared H4 comparison](s24/CONTRACT.md#direction-and-opportunity-keys) preserves earlier TM-B and TM-D exposure. The [entry inventory](s24/README.md#phase-3-coverage) covers 23 candidates and eight families.

[Sprint 25 reconstructed C01–C08 and both voting rules](s25/README.md). The [40 paired traces](s25/coverage.csv) cover purchases and sales under both costs. The [reconciliation](s25/RECONCILIATION.md) records native clock differences, archived rounding exceptions and capacity after a protective exit.

[Sprint 26 reviewed all ten conditional references](s26/README.md). The [archive inventory](s26/ARCHIVE.md) separates 52 policies from 15 earlier dispositions. All [40 conditional slots](s26/coverage.csv) remain withheld after [component checks](s26/REVIEW.md) on invented paths.

[Sprint 27 integrated all 42 core accounts](s27/README.md) on one invented funded interval at both costs. [G3 passed](s27/G3.md) with 333 cases and 975 variants due through strategy acceptance. At G3, 23 study cases remained.

[Sprint 28 built the statistical reference and reports](s28/README.md) on invented ledgers. The [joint correction](s28/INFERENCE.md) retains all 57 slots. The [report contract](s28/CONTRACT.md) covers 1,326 unordered slots per cost, including withheld rows. Twelve study cases remained at S28.

[Sprint 29 rehearsed two artificial partitions](s29/README.md). [Serial and sharded replay](s29/CONTRACT.md) matched for all 168 core cells. The [original study views](s29/MATRIX.md), [worker restrictions](s29/ACCESS.md) and [checkpoint probes](s29/CAPACITY.md) support the next review. Nine study cases and 33 variants remained at S29.

[Sprint 30 closed Phase 4](s30/README.md). Two clean rehearsals reproduced the canonical records. [Independent calculations](s30/INDEPENDENT.md), [recovery](s30/REHEARSAL.md), [fault injection](s30/FAULTS.md) and [trial controls](s30/BOUNDARY.md) completed the [G4 synthetic release](s30/G4.md). The full map covers 356 cases and 1,062 variants.

[Sprint 31 reviewed data admission](s31/README.md). [Gate GD is blocked](s31/GD.md). No development input qualified. The [208 decisions](s31/cells.csv) keep 168 core cells blocked and 40 conditional cells withheld. Validation stayed metadata-only.

[The GD follow-up](gd/README.md) compares 32 products and access routes, including [Aplus acquisition](gd/APLUS.md), [easyMarkets and Databento](gd/BROKER.md). The [qualification plan](gd/PLAN.md) retains every S31 block. No credit was spent.

[GD-R2 checked easyMarkets demo and real sessions](gd-mt5/README.md). The shared cache did not establish paired tick coverage or original receipt timing. [Seven invented cases](gd-mt5/TIMING.md) show why this affects ICT-H. The [project rule](../../AGENTS.md) prohibits automated trades even on demo pending an after-cost edge on untouched validation and explicit subsequent approval.

[GD-R3 reviewed server retrieval and Aplus](gd-server/README.md). Demo and real tick depth remain unknown on both pairs. Aplus records GBPUSD minute bars and EURUSD daily bars. Its tick volume and last quote cannot reconstruct the path inside a candle.

**Current priority** is this program. [All earlier work is parked](PARKED.md), including Tori and unfinished Sprint 247. No data window, historical run, demo deployment or order is authorized by this document.

## One program, eight entry families, 23 independent decisions

Build **one comparison system**. Give each family a workstream and each policy its own linked specification, fixtures, release decision and account. A change to the meaning of a quote, a fee or a calendar must apply consistently across the comparison. A change to Marco's extra defense must be detectable in IE-B alone.

Twenty-three separate projects would repeat the hardest accounting and timing work. Eight generic strategy implementations would obscure genuine differences. Even two rules that submit identical orders on shared signals can end up holding different trades. [The original comparison](../STRATEGY-COMPARISON-23.md) explains why. The five research folders remain the sources for the lab interpretations. Results would concern these precise interpretations.

| Question | Working document | Output required |
| --- | --- | --- |
| What has stopped? | [Parked work](PARKED.md) | Boundary, preservation and restart rule |
| What do we build next? | [Phases and 36 sprints](ROADMAP.md) | Dependencies, deliverables, owners and milestones |
| What exactly counts as each strategy? | [23 strategy work packets](STRATEGIES.md) | Per-rule behavior, contrasts and source cases |
| How will it work? | [Engineering design](ENGINEERING.md) | Interfaces, clocks, order lifecycle, funding and restart |
| What can represent the old lab? | [Comparator register](COMPARATORS.md) | Frozen control definitions, adaptations and exclusions |
| Which history can we use? | [Data qualification](DATA.md) | Permission, exposure, time coverage, warmup and partitions |
| How do we compare everything? | [Experiment and reporting plan](EVALUATION.md) | Cell schedule, pairwise matrices, 57 test slots and decision rules |
| When do we stop? | [Quality and release gates](GATES.md) | Independent checks and evidence required for every transition |
| What must still be agreed? | [Decisions and risks](DECISIONS.md) | Proposed defaults, open choices, deadlines and failure handling |
| How will we record progress? | [Delivery records](RECORDS.md) | Copyable tickets, manifests, review and closing checklists |

## Delivery map

| Phase | Sprints | Review point | What can proceed |
| --- | --- | --- | --- |
| 0 · Scope | S01–03 | G0 | Resolve rule conflicts and inventory access limits |
| 1 · Simulator | S04–09 | G1 | Verify money, event ordering and recovery on invented paths |
| 2 · First comparison | S10–11 | G2 | Review a complete three-account demonstration |
| 3 · Family builds | S12–24 | Per-policy acceptance | Require individual decisions for every rule and matched control |
| 4 · Integration | S25–30 | G3, G4 | Prove the whole comparison works on invented data |
| 5 · Development | S31–33 | GD, GC, GE | Qualify development inputs, count opportunities, then measure outcomes |
| 6 · Validation | S34–36 | GV, GR, GF | Authorize one sealed run, check integrity and decide each claim |

**S01–30 can proceed without market observations.** The last six sprints depend on qualified evidence and scoped authorization. The [roadmap](ROADMAP.md) shows which activities can run concurrently and [the gate register](GATES.md) spells out when to stop.

## Strategy coverage

| Entry decision | Count | Policies | Implementation sprints |
| --- | ---: | --- | --- |
| F1 · First return | 2 | JEA-A, ICT-C | S11–12 |
| F2 · Directional break and pullback | 6 | JEA-B, JEA-D, CL-A, CL-B, TM-D, ICT-B | S13–15 |
| F3 · During the breach | 4 | IE-A, IE-B, IE-C, ICT-G | S16–17 |
| F4 · Recover toward the unvisited side | 2 | TM-A, TM-E | S18 |
| F5 · Ordered breach of both sides | 1 | ICT-D | S19 |
| F6 · Sweep, shift and passive retest | 5 | ICT-A, ICT-H, ICT-F, CL-C, TM-B | S20–22 |
| F7 · Expansion after recovery | 2 | JEA-C, ICT-E | S23 |
| F8 · Failed larger area and opposite retest | 1 | TM-C | S24 |

The [first demonstration](s11/README.md) covers JEA-A, CASH and C00 on an invented tape. [S23](s23/CONTRACT.md#three-uses-of-the-far-edge) shows when TM-E, ICT-D and ICT-E disagree on the same quotes. [S24](s24/CONTRACT.md#direction-and-opportunity-keys) shows how TM-B, TM-C and TM-D can share a setup and trade in opposite directions. Historical selection remains blocked.

## What success looks like

- **Software**. Reproduce every source case, every funded path and every rejection from original inputs. Pass an independent audit of timing, units and restart behavior. This can progress with synthetic data.
- **Evidence**. Qualify history independently. Compare 23 new policies, 12 core references and seven matched controls in separate accounts. With two cost profiles and two partitions that makes **168 planned cells**. Ten conditional frozen references bring the ceiling on one compatible calendar to **208**. Preserve unavailable cells and their reasons.
- **Decision**. Deliver all **253** candidate pairs, **276** core candidate-to-reference comparisons and up to **230** wider comparisons per cost and partition. Show how many trades, losses and periods of risk genuinely overlap. A valid conclusion that none pass is a successful study.
- **Boundary**. No new feed has been qualified here. Full validation needs an untouched common interval and synchronized GBPUSD evidence for ICT-H. A software pass never opens restricted dates or enables trading. Only a separately approved future project could consider demo operations.

[Phase 5](ROADMAP.md#phase-5--qualify-the-study-then-examine-development-only) stops before S32. Revisit [GD](s31/GD.md#consequences-and-reopening) only with new scoped evidence. Counts require separate authority. Later gates remain pending. The sprint identifiers belong only to this program.
