# P23-S01 · Scope and source inventory

[Program](../README.md) · [Phase 0](../ROADMAP.md#phase-0--scope-and-specifications) · [Sprint tickets](../RECORDS.md) · [Parking decision](../PARKED.md)

**21 December 2026 · Sprint 01 complete · G0 pending**

The owner commissioned Phase 0, Sprint 01 only. This freezes the membership and source revisions for review. All 23 proposals are accounted for. The review found **three questions for S02** that can change behavior. No strategy, simulator, market access, study execution or deployment was activated.

## What is frozen

| Record | Contents | How to use it |
| --- | --- | --- |
| [Participants](participants.csv) | 23 unique IDs, chapters, worked examples, families, entry types, sweep obligations and case ranges | Start with the ID. Resolve the paths relative to the repository root at the pinned revision |
| [Controls](controls.csv) | 12 core, seven matched and ten conditional policies | Use the canonical ID for joins. The parent identifies the question each matched variant helps test |
| [Excluded work and aliases](exclusions.csv) | Five repeated definitions, five parked items, four exclusions and one alias decision | Never add these 15 records to the funded row count |
| [Directed questions](questions.csv) | 57 proposed comparison IDs, orientations, purpose and exact source lines | Read `X>Y` as the question whether X improves on Y. No observed result is encoded |
| [Source fingerprints](sources.sha256) | 138 unique Git blobs at [77e7d6a](https://github.com/lx-singw/forex-trading-lab/tree/77e7d6a7fde1f77d762700aa872e0bbdb05fd335) | Check the original bytes with [verify.py](verify.py). Local amendments and later handoffs cannot replace those definitions |
| [Access boundaries](ACCESS.md) | Blocked actions, prior exposure, outstanding evidence and accountable roles | Inputs to the S03 desk review. No source or date approved |

The baseline is `77e7d6a7fde1f77d762700aa872e0bbdb05fd335`. It includes the program plan added after the original comparison revision `343f1a0`. The manifest covers all 76 educator files, all 11 planning files and 51 additional referenced definitions, configurations and instructions. Fingerprints bind versions. They say nothing about the accuracy of a rule or its profitability.

### Reading a participant record

The chapter names the individual trigger and any express exception. Use the educator's `RULES.md` for shared conditions, `EXECUTION.md` for price, time and account events and `VERIFICATION.md` for expected examples. ICT also requires [its clock definitions](../../ict/CLOCKS.md). `BENCHMARKS.md` defines matched variations. `STUDY.md` supplies the original question. Use [the program register](../STRATEGIES.md) to locate implementation checks. An example illustrates a rule. It cannot override it. When sources disagree, preserve both and withhold the disputed choice for S02.

| Collection | IDs | Shared / entry / execution / study rows | Total | Directed questions |
| --- | --- | --- | ---: | ---: |
| [ComLucro](../../comlucro/README.md) | CL-A to CL-C | 12 / 12 / 13 / 7 | 44 | 6 |
| [JeaFx](../../jeafx/README.md) | JEA-A to JEA-D | 12 / 24 / 16 / 8 | 60 | 9 |
| [Inter Equity](../../inter-equity/README.md) | IE-A to IE-C | 12 / 26 / 18 / 8 | 64 | 9 |
| [Trader Mayne](../../trader-mayne/README.md) | TM-A to TM-E | 12 / 40 / 18 / 10 | 80 | 12 |
| [ICT](../../ict/README.md) | ICT-A to ICT-H | 12 / 64 / 20 / 12 | 108 | 21 |
| **Total** | **23** | **60 / 166 / 85 / 45** | **356** | **57** |

Case ranges are inclusive within the source collection. Count common rows once per collection. For example, CL/E01 covers execution and ICT/E01 covers an entry. All 356 are indexed obligations, with subcases and future tests still to implement. The inventory recovers F1 through F8 counts of **2, 6, 4, 2, 1, 5, 2, 1**, including 13 limit entries, 10 market attempts and 14 required sweeps.

For extra context use the original [Inter Equity](../../inter-equity/WALKTHROUGH.md), [Mayne](../../trader-mayne/WALKTHROUGH.md) and [ICT](../../ict/WALKTHROUGH.md) worked paths. The individual ComLucro and JeaFx chapters contain their examples. The CSV fields for multiple sources or aliases use a vertical bar between values.

### Reconstructed comparison budget

- One row per policy. The 23 candidates plus 12 references and seven matches make **42 core rows**. For base and adverse costs in development and validation the ceiling is **168 core cells**. Ten conditional comparisons bring the total to **208** only if compatible. All counts are planned.
- The unordered candidate pairs number **253**, with 34 within a family and 219 between families. Cross each candidate with 12 core references for **276** more, and at most ten optional rows for **230** more per cost and partition. These pairs are summaries of the same accounts.
- Each candidate has two primary questions against CASH and adapted C00. Eleven further questions bring the proposed total to **57**. S02 must confirm the IDs, adverse-cost daily measure and [joint test plan](../EVALUATION.md). No statistical tests have run.
- Mayne `B50` removes a sweep-depth restriction. ICT `B50-ICT` replaces a retracement price. They resolve to `TM-B50` and `ICT-B50-ICT` respectively. `ICT-B50` is only an alias for the latter. The review also corrected the G-return summary to [allow exit through the near edge](../../ict/BENCHMARKS.md) while waiting for recovery.

## Open issues for S02

| Issue and owner | Counterexample | Decision needed before G0 |
| --- | --- | --- |
| S01-01 · Research lead and account engineer | With USD 10,000 before financing, a USD 10 charge and a later mark of USD 9,895, the 1% pause fires against USD 10,000 but stays clear against USD 9,990 | Compare [ICT](../../ict/EXECUTION.md) with [the other collections](../DECISIONS.md). Decide and label the common day reference. Preserve native checks for overnight controls |
| S01-02 · Family implementer and verifier | The first quote eligible to activate an intent also publishes a parent invalidation. Acting first can open a position that publishing first would forbid | Enumerate reachable ties per source. Distinguish an unactivated attempt from a resting obligation. Pin publication, invalidation and activation priority with expected traces |
| S01-03 · ICT implementer and verifier | [ICT/H08](../../ict/VERIFICATION.md) assumes H can skip an A opportunity and enter a later one while A is occupied. The [daily map and no-retry rule](../../ict/RULES.md) and [mandatory afternoon exit](../../ict/EXECUTION.md) appear to exclude that path | Retain H08. Decide whether it belongs in an injected account-state test. Require a separate reachable account-divergence case. Do not invent a second daily attempt or introduce overnight exposure |

**Illustration for S01-03.** On day one A loses USD 23.80 while H abstains. On day two both start flat. With USD 9,976.20 and USD 10,000, the 0.25% budgets are USD 24.9405 and USD 25. An invented 116-point stop plus two points of slippage and USD 7 commission gives USD 125 per lot. Assuming adequate room and margin, the same shared signal allows 0.19 lot for A and 0.20 for H. This illustrates a sizing difference without a second signal that day. It leaves H08's precise acceptance treatment open.

**S03 feasibility flag.** [TM-A](../../trader-mayne/strategies/A.md) needs an in-partition testing week followed by the next regular weekly opening. Two full calendar years can include at most 105 weekly starts, hence at most 104 adjacent pairs. Losing five pairs would cap possible entries at 99, below the proposed 100 completed trades. Ask the data steward to check eligible pairs from permitted schedule metadata before any outcomes. No dates or longer horizon selected here.

## Review and handoff

| Ticket | Work and disposition |
| --- | --- |
| P23-001 | Codex research lead reviewed project guidance, [context](../../CONTEXT.md), [plan](../../PLAN.md) and parked boundaries. One lead coordinated three separate Codex review tasks. Work confined to this folder and program or repository handoff pages |
| P23-002 | Research lead matched individual chapters and examples to the eight-family register and the five original case catalogues |
| P23-003 | S01 Controls assembled the 29 noncandidate rows and 15 archived dispositions. Checked 51 unique names and aliases |
| P23-004 | Research lead rebuilt the directed questions from the five study definitions and enumerated the cells and pair groups independently of the headline totals |
| P23-005 | **S01 Verification · independent Codex reviewer · accepted 21 December 2026**. Recounted from the original sources, compared all ID sets, parent links, source lines, ranges and example anchors, checked the corrected controls and independently recomputed all 138 digests. Zero unexplained ID differences. Inventory acceptance only |
| P23-006 | S01 Data steward reviewed written scope and recorded the S03 requirements without beginning that review |
| P23-007 | Research lead reviewed the intended changes, verification and outstanding issues. See the commit introducing this record for its revision. The sprint handoff reports remote confirmation separately |

Run from a checkout containing the pinned Git objects with Python 3.11 or newer and Git available.

```sh
python3 -I -B docs/strategy-program/s01/verify.py
```

The checker reads the four CSVs, their frozen fingerprints, the source manifest and committed text. It does not import a lab engine. Independent controls and case, family and question checks passed. Seventeen additional in-memory fault checks rejected changed artifacts, missing or mismatched cases, labels, parents, references, scope and membership. These were review checks on the inventory only. No strategy suite, historical runs or account operations were performed.

**Protected work.** Fourteen modified and six untracked paths predated this sprint. Their content and paths were checked against the original combined SHA-256 fingerprint `5a721aed07bc6743125d594d1157306262ad9c55e0e9b9f617e4f4a6c362f683`. They remain local and outside the sprint commit. Prior data restrictions stay in force.

**Next** is S02 specification review. S03 can proceed separately as a metadata-only review. Neither has started. All gates remain pending, including G0. The earlier projects remain parked.
