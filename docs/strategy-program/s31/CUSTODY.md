# S31 · Permission, separation and custody

[GD decision](GD.md) · [Evidence register](proofs.csv) · [Access rules](../s01/ACCESS.md) · [Release sequence](../GATES.md) · [Receipt fields](../RECORDS.md)

**22 December 2026 · A01–A06 unresolved.** Authorization for this sprint covers a review of existing P23 project metadata and invented verification. It selects no provider, account subset, source revision, historical period or retrieval method. No custodian appointment or enforceable separation of a historical holdout is established. Validation is closed and its eligibility unresolved. The review has spent no P23 market trial. All earlier exposure and consumption remain in force.

## Custody evidence and limitations

| Evidence | What can be relied upon | Open issue |
| --- | --- | --- |
| [S03 screening](../s03/screen.py) and [S31 overlap checks](EXPOSURE.md) | Invented renamed and spanning objects cannot bypass exclusions by label. Scope includes preload and tail on either instrument | No independent prior-knowledge attestation, exact vendor mapping, complete physical object inventory or approved dated span |
| [S29 worker](../s29/ACCESS.md) | The reviewed synthetic process rejects out-of-scope audited calls, unexpected input and file aliases under its trusted initialization assumptions | No historical reader, role-separated storage, independent key control, tested vendor access boundary or control of another process. Local Git, ignore rules and a Python audit hook cannot attest to those |
| [S30 trial](../s30/BOUNDARY.md) | A single invented instance binds a proposal, rejects altered scope and records failed attempts | The chain lives in memory. A new instance has no knowledge of an earlier spend. No durable, shared, independently controlled one-use ledger, exclusive lease or crash-proof release receipt is established |
| [G4 reproduction](../s30/G4.md) | Two clean local executions reproduced software outputs under the sealed synthetic protocol | Both ran on one host. Blind software reproduction offers no exclusivity over actual history. Hash agreement can show correspondence with a trusted index, never entitlement or exclusive custody |

The [custody counterexample](../../../tests/program23/test_s31_gate.py) reproduces the precise limit. One `Trial` accepts the fixed invented descriptor once, rejects a second request as consumed and records the rejection. Another instance accepts the identical descriptor with the same initial receipt. The tests also show that a forbidden mode quarantines its instance and an alternative archive intersecting one millisecond of GBPUSD preload remains blocked. No real authorization or trial transition occurred.

## Minimum evidence for reconsideration

Each item needs an accountable role, an opaque evidence reference, version, effective period, expiry or revocation terms and a second review. Keep restricted originals outside Git. Provide sanitized decisions only. Do not send credentials, account identifiers, trading records or holdout files.

| Owner | Required record before the relevant action |
| --- | --- |
| Research owner and protocol lead | P23-specific purpose, allowed operations, approved participant IDs and comparisons, version, budgets, dates, history and exit margins, exclusions and stop criteria. Declare any restricted panel before access. Separate qualification authority from counts, performance and validation |
| Data steward D | Provider and contributor, licensing for both symbols, storage, replay, retention, derived reporting and deletion. Bind exact revision, venue, aliases, contract, clocks, coverage promises and changes to the [quality requirements](QUALITY.md). Record exposure including the owner's knowledge |
| D and independent verifier Q | For each contiguous use, bind half-open civil and UTC limits, offsets and maximum uncertainty, storage chunk bounds, earliest retrieval and finality cutoff, allowed identity, operation and expiry. Include alternate identifiers, prior sessions and settlements. Independently reject a request capable of returning a barred byte before local filtering |
| Engineering and custodian | Demonstrate least-privilege separation, immutable scope, no ambient access, read-only inputs, allowlisted outputs, no account or order functions, enforced limits and auditable denial. Rehearse previews, automatic history, redirects, whole files, path aliases, caches, logs, retries and cross-role leakage with invented data. Include failure at the first read, process death and simultaneous requests |
| Custodian and Q | Bind validation **metadata only** to later untouched bounds and permitted context. Separate protected credentials, storage, process, ledger and release from development. Provide independent evidence that operators cannot read, replace, rewind or replay the holdout. Record spent and uncertain spans under all aliases. Prove safe recovery and capacity on invented inputs before GV |

### Order of operations

1. **Before a request**, confirm scope, rights, exposure and safe bounds. A licensed source alone grants no study authority. An ambiguous mapping, missing proof, changed revision or spanning object stops the request. A separately authorized development qualification must exclude validation, older protected intervals and unauthorized context at the source.
2. **Development only**, if newly authorized, let D reconcile allowed coverage, clocks, sides, schedules, warmup, mark support and exits. Q independently rebuilds that evidence. Record the exact cells admitted in a new GD decision. Preserve blocked rows. A count exercise still requires its own authority and GC review before performance. A development run requires separate approval.
3. **At GD**, validation metadata may describe proposed scope, license, source identity and declared version, isolation, exposure, bounds and custody. This review used only existing registers. No listing of private stores, object sampling, content hashing, schema inference from payloads, price-dependent completeness checks, quote summaries, signals or returns. An unassigned holdout cannot be asserted to be untouched.
4. **After GE and before GV**, freeze the exact candidate set, analysis, dependencies, prehistory, endpoint, cost profiles, limits and output policy. Only a separate GV release can permit S35 under that freeze. Require an independently durable single-use reservation before protected access. Concurrent readers and a new process must see the same closed state. Bind attempted and actual scope and disposition to the trial. Perform protected price qualification within that one execution. GR reviews integrity. A preflight rejection before access must remain distinguishable from a spent trial.
5. **On any incident**, stop, quarantine dependent results, retain the earliest divergence, last verified state, actual exposure and sanitized failure receipt. Treat an uncertain access as unavailable pending review. Already opened evidence remains spent. No retry, replacement interval, new provider, count, validation release or trading follows automatically.

This checklist documents missing evidence. It provisions no reader, credential store, capture, service, custodian or new authorization.
