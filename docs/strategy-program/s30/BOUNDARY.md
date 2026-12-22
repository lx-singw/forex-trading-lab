# S30 · Artificial trial boundaries

[Gate requirements](../GATES.md) · [Trial register](../RECORDS.md) · [Exposure policy](../DATA.md) · [Assignment index](coverage.csv) · [Implementation](../../../src/forex_demo_lab/program23/eligibility.py) · [Tests](../../../tests/program23/test_s30_boundary.py)

**22 December 2026 · Seven cases, 26 variants, 13 tests.** The rehearsal uses synthetic descriptors, simulated opening states and fabricated ledgers. It grants no historical access, deployment or trading authority. All [S03 restrictions](../s03/ELIGIBILITY.md) remain in effect.

## What was sealed

The versioned fixture for these fault tests uses an abstract week clock. The protected interval is `[9, 10)`, the preload is `[10, 130)`, and the later funded span is `[130, 234)`. A week is seven fixed days for interval arithmetic. These metadata labels are independent of the limited [S29 execution paths](../s29/CONTRACT.md). They cannot establish coverage on a venue calendar.

- The manifest binds both synthetic source descriptors, a commitment to the pair, 42 [history summaries](../../../src/forex_demo_lab/program23/history.py), 84 opening states in policy and cost order, and the observation, confirmation, receipt and decision clocks for two features. It binds the spread threshold, ICT-C window starts and the ICT-H same-direction sign.
- The full [typed encoding](../../../src/forex_demo_lab/program23/evidence.py) has SHA-256 `699cdfd1f87453233bb46ca076ef97903c6be3d064fd3d18b9f4eddba76c0fca`. The source descriptor commitment is `4584f9093231035ee2cd48d21b5556035978dd78d0a38aa1fbcb31bec0b2497f`. There is no source body, external path or loader at this boundary.
- A trial starts with a receipt binding the seal and the supervisor's restrictions. Every attempt appends an immutable sequence number, previous digest, submitted digest when encodable, fixed reason and consumption status. Rejections are recorded before the exception reaches the caller. A failed preflight quarantines the trial. A successful one consumes the synthetic allowance immediately. The consumption flag records new use in this trial. Prior exposure is separately recorded by the restriction and rejection.
- The single-owner fixture keeps its receipt chain in memory. Starting a separate instance creates a separate invented experiment. This demonstrates state transitions and retention within a trial. Historical custody, durable one-use enforcement across process restarts and external signatures remain outside this exercise.

## Adversarial checks

| Source | Fault and expected response |
| --- | --- |
| [CL/V05](../../comlucro/VERIFICATION.md) | Extending either chunk one millisecond into protected preload blocks the proposal. Exclusions at either end of the funded interval block, while an exclusion beginning at the exclusive end does not intersect. A late feature, changed commitment or spread threshold fails. Separate threshold changes leave different receipts. Submitting the original request after a failure still fails. |
| [JEA/V05](../../jeafx/VERIFICATION.md) | Removing M10 or reducing its count from 120 to 119 fails separately for each JeaFx policy. A one-millisecond change to JEA-C's history start or the adverse funding clock fails. Changing either source revision fails even if the caller also recomputes the descriptor commitment. |
| [IE/V06](../../inter-equity/VERIFICATION.md) and [TM/V04](../../trader-mayne/VERIFICATION.md) | An adverse-cost simulator buys at 110015 or reserves a resting buy at 109995 one millisecond before the boundary. Both states fail at each new opening. An outstanding claim or inherited equity also fails. A fresh USD 10,000 state still requires continuous, eligible history. A missing week blocks the entire panel. |
| [ICT/V06](../../ict/VERIFICATION.md) | Prior exposure on EURUSD or GBPUSD during just one millisecond of preload or funding blocks the joint trial, including exposure through another archive. Filtering or renaming an archive cannot restore independence. |
| [ICT/V11](../../ict/VERIFICATION.md) | After one synthetic success, searching each individual hour, moving all three windows, requesting all 24 hours or reversing the peer sign fails. The original allowance stays consumed, even if the unchanged request is resubmitted. |

## A numerical pass under ICT/V12

The [release case](../../ict/VERIFICATION.md) uses 84 fabricated [S28 ledgers](../s28/OUTCOMES.md). The 522 weekday labels in 2001 and 2002 form a separate algebraic example. Only ICT-E trades. In each profile its daily net alternates between USD 1 and USD 2 after costs. Its 522 parents earn USD 783, or USD 781 after removing the best trade. These engineered amounts have no relationship to strategy performance.

For each adverse comparison of ICT-E with CASH or C00, the observed mean is 1.5. The resampled mean can be at most 2. Subtracting 1.5 from it gives at most 0.5, strictly below 1.5. Consequently no sequence of resampled indices can yield an exceedance for any block length. The exact add-one probability is 1/50,001. All other 55 differences are identically zero and remain in the [Holm family](../s28/INFERENCE.md) as untestable. Both adjusted probabilities equal 57/50,001. This bound supplies the two test decisions directly without another random run.

The [S28 screen](../../../src/forex_demo_lab/program23/study.py) gives only ICT-E `requires-independent-review`. Historical performance, sealed validation, demo and live mode requests still fail at the [S05 boundary](../../../src/forex_demo_lab/program23/runs.py). Three isolated perturbations demonstrate why review remains necessary. Other inputs stay fixed to identify the affected criterion.

| Review | Perturbation | Result |
| --- | --- | --- |
| Evidence | Remove C03 base | `incomplete-core` |
| Concentration | Supply adverse daily results of 521 losses of USD 1 and one gain of USD 522. Net stays positive but removing that gain leaves −521. | `winner-concentration` |
| Uncertainty | Withdraw agreement across blocks for ICT-E versus C00 | `unconfirmed-C00` |

Each perturbed screen becomes inconclusive. An independent reviewer would still need qualified data, complete evidence, concentration analysis and a defensible uncertainty assessment before any further research decision.
