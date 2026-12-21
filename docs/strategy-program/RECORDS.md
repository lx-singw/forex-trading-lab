# Delivery records and first sprint backlog

[Program index](README.md) · [Roadmap](ROADMAP.md) · [Acceptance gates](GATES.md) · [Decision log](DECISIONS.md)

These templates describe future evidence. Blank fields and example cases do not count as completed work. Track reviewed, sanitized definitions and decisions in version control. Keep generated market observations, account paths, reports, machine logs and large artifacts outside Git under the [existing ignore rules](../../.gitignore) and source permissions. An evidence reference should identify an approved artifact without disclosing private paths or identifiers.

## S01 ready backlog

Start only when the new build is commissioned. No legacy sprint needs to close first. S01 is a bounded specification and inventory increment, entirely offline.

| Ticket | Owner | Work | Acceptance evidence |
| --- | --- | --- | --- |
| P23-001 | Research lead | Confirm scope, [parked work](PARKED.md), read project guidance and inspect the existing worktree without altering it | Immutable baseline reference, prior-change disposition, named reviewers, intended path list and explicit exclusions |
| P23-002 | Family implementer | Index the five folders, each rule chapter, priority of shared rules, execution, pair questions, source cases and linked worked examples | 23 unique participant records, family counts 2/6/4/2/1/5/2/1 and traceable source digests |
| P23-003 | Simulation engineer | Enumerate frozen controls, matched variants, optional extensions and archived exclusions | One record per distinct policy, 12 + 7 + 10. Resolve every alias, especially B50 vs B50-ICT |
| P23-004 | Analyst | Rebuild the comparison inventory independently from the register | Two costs, two partitions, 168 planned core cells, 208 ceiling, 253 + 276 + 230 potential requested contrasts per panel and 57 directed test IDs |
| P23-005 | Verifier | Recompute counts from the source documents and identify unresolved interpretations with counterexamples | Signed discrepancies and owners for S02. Zero unexplained ID differences before S01 closes |
| P23-006 | Data steward | Identify written access constraints and information needed for the upcoming metadata review | List of blocked actions, evidence owners and scope for S03 without a market observation |
| P23-007 | Research lead | Review gate dependencies, intended changes and protected work | Handoff with current state, blockers, verification, review, commit and remote confirmation. No run or G0 pass inferred |

### Sprint record

Copy once per sprint or lettered increment. Preserve superseded entries.

```text
Program / sprint / revision / date
Owner / reviewer / eligible role separation
Objective and user-visible demonstration
Inputs / prerequisites / gate receipts / compatible revisions
Included issues / acceptance cases / exclusions and protected paths
Decisions made / open interpretations with owners and deadlines
Authorized mode / observations permitted / actual access or none
Changed files and dependencies / first behavior difference
Verification steps / environment / passed / failed / skipped with reasons
Adversarial example / independent calculation / recovery evidence
Residual risk / rollback or containment / gates invalidated
Outcome / permitted next action / prohibited actions
Reviewed diff / commit / pushed branch / verified remote revision
```

**Ready** means bounded purpose, known source, accepted dependencies, allowed input, measurable expected result and a reviewer. **Done** means all stated evidence reconciled, discrepancies classified, documentation current, intended files reviewed, verification recorded and the scoped commit pushed to main. A negative finding can be done with a closed gate. Unfinished work gets a named owner and a block reason.

### Per-strategy acceptance record

Use once per participant, including separate controls. Link to common evidence by hash rather than copying conclusions.

```text
Policy ID / version / family or control type / owner
Source chapters and hashes / verification rows and additional subcases
Clock / basis / lookback / originating level / direction / confirmation
Raw opportunity key / competition / priority / renewal / invalidation
Trigger / latest required evidence / readiness / first eligible quote
Order side and price / reservation / expiry / stop / target / time exit
Minimum room / sizing and costs / funding differences from native
Positive long and short / nearest failing cases / exact hand calculations
Unknown evidence / restart / interruption / conflicting orders / daily loss
Matched controls / subset and divergence proofs / both cost profiles
Expected vs observed trace / first differing event / disposition
Independent reviewer / remaining risks / attached gate receipt
```

**Example for S11, invented only.** Use the [JEA-A bid-only example](../jeafx/EXECUTION.md) with an active buy limit at 1080. On 1080/1090 the chart visits the boundary while ask misses. On 1081/1091 it leaves unfilled. A second visit cannot recover the spent opportunity. In another tape replace the bounce with 1070/1080 and expect a fill at 1080 subject to the pre-existing order. Verify the same prefix, different terminal reasons and identical outcomes across a checkpoint after the first visit. Add a separate gap through protection, short mirror, funding checks and the complete parent context before accepting the policy.

### Gate decision

| Required entry | What the reviewer must be able to establish |
| --- | --- |
| Identity | Gate ID, date, scope, versions, prerequisite receipts and expiry conditions |
| Evidence | Required checklist, artifact links and integrity digests, method of independent reproduction, observed counts, unsuccessful checks and exact exclusions |
| Decision | Pending, pass, blocked, failed or superseded, with rationale. A scoped exception receives a separate record and cannot silently alter the parent gate |
| Consequences | Exact action now permitted, unchanged restrictions, dependent approvals invalidated and stop criteria |
| Accountability | Responsible owner, independent reviewer, relevant authorization, remaining issues and next action |

### Trial, manifest and evidence records

| Record | Fields to preserve |
| --- | --- |
| Trial register | Parent and current IDs, protocol digest, hypothesis slots, options considered and rejected, change reason, prior exposures, count budget, permitted attempts and actual attempts |
| Source authorization | Opaque source reference, license scope, date and instrument bounds, clock evidence, feed revision, exclusions, prior use, retention and responsible party |
| Run manifest | Scope, revision, execution mode, eligible calendar, warmup, endpoint, input digests, account registry, adapters, costs, runtime, timezone revision, resource bounds, output allowlist, generator and analysis settings |
| Access receipt | Permission reference, preflight outcome, one-use state, actual range, attempted reads, observed exposure, failure, custody and closure |
| Cell ledger | Policy, cost, partition, status, calendar, marks, event and trade digests, economics, remaining obligations, first discrepancy, reconciliation and reviewer |
| Pair ledger | Left/right IDs, orientation, group, common dates, opportunity and exposure overlap, paired difference, uncertainty, applicable slot, concentration and missingness |
| Final decision | Every candidate and test slot, criterion-by-criterion result, validation consumption, counterevidence, limitations, permitted follow-up and unchanged safety boundary |

### Incident and change record

1. Stop affected activity. Preserve the earliest failure event and last verified state with a sanitized receipt. Prevent retries or new authorizations while impact is unclear.
2. Bound the effect by input revision, interval, policy, claim and shared dependency. Identify actual exposure, including any information revealed indirectly. Preserve consumed evidence status.
3. Reproduce on invented inputs. Record old and new behavior, expected counterexample, test protecting the fix and required rechecks. For a code rollback, restore only a known approved program revision in isolation. Never reset the shared working tree or overwrite parked work.
4. Review the new scope, trial budget and qualification gates. Correcting software does not restore an opened holdout. Reissue a release only after all affected gates have new evidence.

### End-of-sprint review

- Reconcile actual scope against the ticket and project instructions. Check protected paths, access history, user changes, ignored artifacts, secrets and identifiers.
- Review every intended diff. Verify the linked source and evidence records, test outcomes and limitations. Avoid broad staging in the shared worktree.
- Make a descriptive commit containing only reviewed paths and push to main. If the remote advanced, reconcile without force or loss of unrelated changes. Verify the remote revision and record it in the handoff.
- State what changed, what was checked, what remains blocked, which gate comes next and which work stays parked.
