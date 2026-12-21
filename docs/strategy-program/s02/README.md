# P23-S02 · Specification decisions and G0 receipt

[Program](../README.md) · [Sprint 01 inventory](../s01/README.md) · [Gate criteria](../GATES.md) · [Roadmap](../ROADMAP.md)

**21 December 2026 · Sprint 02 complete · G0 PASS for offline definitions P23-G0.1**

The 42 core accounts now have one comparison contract. All three reported conflicts have documented decisions and expected outcomes. G0 clears the prerequisite for S04 to author fixtures on invented inputs. S03 remains the next scheduled sprint, limited to desk review of permitted metadata. Neither has started. All subsequent gates are pending.

## Decisions

| Sprint 01 issue | Binding rule | How to detect a regression |
| --- | --- | --- |
| S01-01 · Daily loss reference | Freeze equity **before** the new UTC financing charge. Debit the elapsed day once, then test the pause before fresh risk. Preserve the original post-charge ICT calculation for native checks | [R01–R06](DEFINITIONS.md#numerical-witnesses) distinguish a changed pause, a Wednesday debit, residual exposure, equality, closure and a valid flat ICT day |
| S01-02 · Publication and activation | Expire scheduled obligations and honor active protection and fills first. Apply price vetoes. CL and JEA publish before evaluating an old attempt. IE, TM, ICT and active hourly controls evaluate it before publication | [P01–P12](PRIORITY.md#expected-traces-for-review) distinguish activation, fill, cancellation, confirmation, delayed readiness, slot release and deadlines. A new signal can never trade on its publishing quote |
| S01-03 · ICT/H08 | Keep the occupied-slot test under the original ID as a deliberately injected state. Exclude it from replay results. Preserve one attempt per map and mandatory same-day closure | [The two-day example](H08.md) starts both accounts flat on Wednesday. After Tuesday's missed loss, base sizes are 0.19 lot for A and 0.20 for H. At adverse costs both take 0.19. No invented second raid |

**Additional comparison decision.** A native hourly stop can be fractional. The common account rounds the positive distance up to whole points before computing the 2R target and size. C07/C08 use the next whole point toward profit for their cost-aware adjustment when needed. Preserve the native calculation and disclose any first difference. [Grid arithmetic](DEFINITIONS.md#hourly-grid-decisions)

## Gate record

| Required evidence | Disposition |
| --- | --- |
| Scope and prerequisite | Owner commissioned S02. [S01 at a3c7b41](https://github.com/lx-singw/forex-trading-lab/commit/a3c7b41c0f652fd8722a68990abaa19d7e0f5de2) binds the original research and program sources at 77e7d6a. All 138 source fingerprints reconcile. S01 is immutable |
| Account adaptations | [52-row ledger](adaptations.csv) and [definitions](DEFINITIONS.md) cover 23 proposals across eight families, 12 references, seven matched controls and ten expressly withheld extensions. Seven core rows publish first, 34 attempt first and CASH never acts |
| Questions and units | All [57 directed IDs](../s01/questions.csv) and orientations confirmed. Use adverse validation mean paired daily changes in basis points of original funding. Preserve a single family of 46 reference and 11 incremental questions. No inference performed |
| Comparison boundaries | Base and adverse costs × development and validation yield 168 planned core cells. The 208 ceiling is conditional only. The 253 candidate pairs, 276 comparisons with core references and up to 230 wider comparisons per panel remain descriptive apart from explicitly registered contrasts |
| Review | **P · Codex research lead** reconciled the inventories, assumptions and release scope. **Q · separate Codex reviewer S02 Independent** independently reconstructed membership, source hashes, case counts and directed questions from the committed sources. Q checked all ledger fields, the three resolutions and both H08 cost calculations against the four reviewed decision files. Both accept the definition scope on 21 December 2026. No unresolved decision identified for this release |
| Change control | [G0 manifest](G0.sha256) pins the four reviewed files and the offline checker. SHA-256 of the manifest is `3a46a472d9681ff1a609df963869994fd949160777806d5d7a52ab9be92f9f97`. A changed definition, input binding, threshold, timing, hypothesis, account membership or newly discovered ambiguity invalidates affected acceptance until reviewed again |
| Safety boundary | No terminal or market access, source acquisition, validation release, software acceptance, order capability, demo deployment or live activation. No additional trial or exposure. [Earlier work](../PARKED.md) stays parked, including local Sprint 247 |

## Reproduce the definition checks

Use a checkout containing the pinned Git revisions, from the repository root.

```sh
python3 -I -B docs/strategy-program/s01/verify.py
python3 -I -B docs/strategy-program/s02/verify.py
```

The first check verifies the frozen inputs and the 356 source obligations. The second verifies the definition manifest, each adaptation, the directed ID set, the planned core budget, numerical examples and trace inventory. Fourteen additional in-memory fault checks rejected altered day references, timing, H08 tagging, control parentage, amendments, exits, conditional admission, room, identity, contrast and manifest errors.

These are inventory, arithmetic and specification checks. The 356 cases, rollover transitions and event traces have **not** run against a simulator. S04 must supply independent expected paths, including rejection and restart. S07–S09 must prove account behavior and recovery. A defect must be reproduced on invented inputs before reopening any affected gate.

## Handoff

- **S03** retains the [written access constraints](../s01/ACCESS.md). Include the weekly TM-A sample ceiling and ICT-H peer availability in that review. No dates, data source or holdout were selected here.
- **S04** can use the definitions for offline fixture authoring. Capture the native and common outcomes separately. The H08 injection must never contribute to trade counts or P&L.
- **Protected scope** includes 14 modified and six untracked paths that predate S01. The starting aggregate fingerprint matched the S01 handoff. Review and commit only this sprint folder, program guidance and the repository handoff notices. The commit introducing this receipt identifies the sprint revision. Verify its remote copy and the protected files after push.
