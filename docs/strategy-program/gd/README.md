# Gate GD follow-up · EURUSD and GBPUSD

[Program](../README.md) · [S31 decision](../s31/GD.md) · [Qualification plan](PLAN.md) · [Supplier questions](REQUEST.md) · [Research index](GD-R1.sha256)

**22 December 2026 · P23-GD-R1 · GD remains blocked.** No reviewed product establishes permission, the required history, original delivery timing, paired availability and usable execution conditions together. This follow-up closes the source research and planning task. Phase 5 stays at GD. No development or validation input was admitted. **Databento credit used is USD 0.**

## The practical answer

**Aplus demonstrated scale.** Its [acquisition code](APLUS.md) used an easyMarkets MT5 bridge, time slices, multi-symbol batches and resumable files. The daily research design spans 82 markets including 46 currency pairs. The checked minute reader includes GBPUSD. The roadmap describes EURUSD as daily only. Its Databento downloader separately targets minute futures. These facts explain how it could download substantial history without establishing a common archive of individually timed spot quotes.

**Ask easyMarkets first.** [Demo and real-account data](BROKER.md) can be useful for bars and broker ticks. The standard tick record lacks an independent delivery timestamp. Ask whether a separate paired archive preserves original arrivals and can be supplied with safe physical boundaries. Nothing here requires a real login. Databento is a conditional fallback with an aggregate **USD 10 existing-credit ceiling**. Its spot instrument classification is worth distinguishing from its advertised upcoming wider offering. No qualifying request was identified.

**Two additional obstacles are now demonstrated.** The [current calendar and event limits](CAPACITY.md) are too small for the intended history. [Concurrent and interrupted reservations](CUSTODY.md) now survive process replacement in an isolated demonstration using an intact local database. Independent control of actual data, restoration and trial issuance remains missing. No existing simulator, terminal, account, strategy definition or reader was changed.

## Where to spend research effort

| Priority | Reason to consider it | Evidence that would change the decision |
| --- | --- | --- |
| 1 · [easyMarkets](BROKER.md) | Familiar broker and strong local evidence of bar access | A permitted two-symbol historical archive including independent arrival and order evidence outside ordinary MT5 records |
| 2 · [FXCM Pro](RETAIL.md) | Both symbols listed, general tick product advertised back to 2009 | Pair-specific early history, recorded original delivery, acceptable customer class, quote eligibility and rights. Keep the earlier public archive parked |
| 3 · [LSEG Raw or ICE](RECORDINGS.md) | Long archive claims and potential source and recording fields | Demonstrate one executable book, actual receive semantics and independent clock bounds through every revision. LMAX identifiers are leads only |
| 4 · [LMAX Exchange](RECORDINGS.md) or [LSEG Matching PCAP](VENUES.md) | Granular book or physical receipt evidence | Verify early paired availability, unfiltered publication, precise schedule, accessible sizes and rights. The published LMAX winter calendar conflicts with the frozen opening |
| Reserve · [other venues and recorders](ALTERNATIVES.md) and [prospective FIX](RETAIL.md) | Additional delivery models if earlier paths fail | Any new capture is a separately authorized, long-horizon study. It cannot recover historical receipts. Do not resume the older pilot |

This is an inquiry order, independent of trading results. A cheap product cannot offset a missing clock. No pricing or entitlement is assumed, and no paid alternative is proposed under the Databento allowance.

## Evidence and boundaries

The [32-row comparison](routes.csv) groups products and access methods by the decision they require. The count includes two broker account classes, product variants and some excluded alternatives. It is neither a count of independent feeds nor a replacement for the [42 earlier route records](../s31/routes.csv). The `Snn` references in this CSV are **source IDs** from [S03](../s03/sources.csv), unrelated to sprint numbers. `NEW` indicates a separately assessed route or access path. Unrevisited S03 routes retain their prior decisions. No row licenses a request.

R01 and R02 are P23 documentation inquiries. The earlier S05 easyMarkets H1 count exception stays parked. `BOTH_LISTED` means that both symbols are named publicly. It supplies no server-specific evidence or demo and real feed parity.

| Disposition | Rows | Meaning |
| --- | ---: | --- |
| ASK_BROKER / ASK_ARCHIVE | 2 / 5 | [Unsent documentation questions](REQUEST.md) with a specific decision to resolve |
| LIMITED / EXCLUDE | 10 / 9 | Missing evidence or an unsuitable product as documented |
| PARKED / NO_SPEND / PROSPECTIVE | 3 / 2 / 1 | Preserve old stops, hold both credit options and keep future collection separate |

D reconciled [all 19 requirements](proofs.csv) against the [S31 findings](../s31/proofs.csv). Q independently checked the negative decision, scope and arithmetic. These are separate review roles in this workspace. No provider or custodian approval is implied. All 12 admission requirements remain unresolved. The seven observation checks were not run on development and are deferred on validation. The [208 cell register](../s31/cells.csv) stays unchanged with 168 blocked and 40 withheld. All 57 questions remain in scope. No narrower panel or source-time proxy was adopted.

The review used public product and protocol documentation, tracked P23 materials and selected Aplus source and provenance records. It did not use private data files, terminal calls, protected payloads, validation summaries, derived holdout statistics, provider data APIs or performance as selection evidence. Prior restrictions, including the additional Aplus exposure questions, apply across products. Public references are a dated review and may change. The local index binds the written findings and tests, not remote pages.

## Reproduce offline

On the [S31 environment](../s31/README.md), from the repository root, run

```sh
sha256sum --strict --check docs/strategy-program/gd/GD-R1.sha256
python3 -I -B docs/strategy-program/gd/verify.py
```

The [verifier](verify.py) checks the prior gate and repeats its 45 checks. It reconciles the source and proof inventories, rejects three false upgrades and runs the [33 denial examples](screen.py), [calendar and capacity checks](capacity.py) and [custody tests](custody.py). The only writes needed by the synthetic custody check are in private temporary directories. A successful command reproduces **BLOCKED**. The earlier [synthetic release](../s30/G4.md) remains intact.

Reconsider only with a new dated submission against [the plan](PLAN.md). No supplier contact, acquisition, use of credentials, counting, backtest, protected access, order or resumption of [parked work](../PARKED.md) is released.
