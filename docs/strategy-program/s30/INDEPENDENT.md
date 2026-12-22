# S30 · Independent review of the synthetic study

22 December 2026 · Q review · [Clean protocol](PROTOCOL.md) · [Statistical rules](../s28/INFERENCE.md) · [Report contract](../s28/CONTRACT.md)

The [reviewer](independent.py) uses only the Python standard library. A separate Codex agent worked from the written rules and published S29 synthetic exports without reading or importing the statistical implementation. The [protocol](PROTOCOL.md) fixes **zero tolerance** before execution. All study calculations use integer or rational arithmetic. All corresponding exact JSON fields, nulls, types and array orders must agree.

## Inputs and separation

Call `check(folder)` once for each separately admitted S29 audit directory. The argument is a local `pathlib.Path`. The caller owns directory admission, publication checksums, comparison of complete canonical bytes, and independent event and ledger checks. The reviewer reads four fixed files in that directory. It takes no filename from their contents.

- `manifest.json` supplies the rehearsal identity, roles, grids, panel order and shared index receipts. The reviewer checks the pinned [account](../s27/accounts.csv) and [question](../s01/questions.csv) registers separately.
- `daily.csv` supplies the equity levels. Starting with USD 10,000 for every account, cost and partition, the reviewer subtracts consecutive levels and checks all 252 marks, their ordered UTC dates, carry-in equity, exact changes and ledger references.
- `development.json` and `validation.json` supply parent records, outcomes, cost sensitivities and the study fields under review. Every core account must settle on the fixed grid. The ten withheld labels stay out of the calculations. Development must retain 57 descriptive statuses and zero inferential runs.

The review is specific to the S29 calendars and paths. Both partitions lie in the first quarter of 2000. Neither covers a complete year. Each account has at most one filled parent and no partial exit. The reviewer checks parent totals, activity dates, winning-parent removal and the 10% drawdown screen against exported outcomes. Reconstructing intraday drawdown from the underlying postings belongs to the ledger review. The cost comparison checks the unfilled opportunities, matched fill timing, entry difference, sign and net change for the 84 profile pairs.

## Independent calculation

1. For each registered direction, subtract the right account's adverse validation changes from the left account's. Keep idle dates. Each USD 1 of change equals one basis point on the specified funding.
2. Start each block experiment from the published initialized PCG64 state and increment for seed 20261221. This verifies the stream from that state onward. It does not independently derive the initializer. Generate every draw, hashing each ordered index as four little-endian bytes. Group identical ordered paths only after accounting for each occurrence in the hash.
3. Use each path's multiplicity to accumulate the exact distribution of rational sample means. Count a centered mean equal to the observed mean in the upper tail. Read the two marginal endpoints by accumulating the mass to 1/40 and 39/40. Keep constant differences in the family with their observed mean, undefined tails and interval, and bookkeeping probability one.
4. Rank all 57 probabilities jointly with ascending question ID ties. Compare the running maximum of the Holm-scaled probabilities to 1/20. This preserves the first failure through all later ranks. Check every field of the 171 rows, the shared receipts in both publications, all question summaries, 46 policy screens and 22 incremental screens. The caller checks the whole-file bindings, including the serialized run digests.

## Reference findings and limits

The check on the previously published synthetic package reproduced the following receipts. The S30 release review records the independent clean attempts separately. Each attempt must regenerate these receipts from 150,000 draws containing 300,000 indices.

| Mean block | SHA-256 of the ordered indices |
| ---: | --- |
| 20 | `745d3d47aea2ca56f8949156d33d9ee6d1335ab815628583e687c55b968fbabe` |
| 5 | `3f0aa3f46ed3ae39b878d5366079eb62386ab59f9a795d41be42851b2afd1711` |
| 60 | `216fd7cb40b99c9c71bd87facb848423838a91c5cd7659119d62a7f81e58dddd` |

Each block has 34 constant differences and 23 varying differences. All 23 varying columns compare idle candidates with the same losing C00 fixture. They repeat the same two differences, 63/10 and 189/25 bp. The mean is 693/100 bp, with zero centered exceedances, raw probability 1/50001 and Holm value 19/16667. Repetition of this single artificial path provides no independent replication of an advantage. Every candidate remains inconclusive. Two partial dates cannot establish sample adequacy, stability or economic value.

The [six isolated tests](../../../tests/program23/test_s30_independent.py) require no generated reports. They cover the published first words and four-date example, two-date equality counts across all blocks, positive and constant columns, the Holm tie and stopping example, statuses and screen failures. Deliberately dropped slots, substituted marks, date swaps, altered receipts, tiny numeric changes and incorrect decisions must fail.

```sh
python3 -I -B tests/program23/test_s30_independent.py -v
```
