# S28 · Paired statistical reference

[Joint protocol](../EVALUATION.md#5-the-57-confirmatory-slots) · [Directed IDs](../s01/questions.csv) · [Implementation](../../../src/forex_demo_lab/program23/inference.py) · [Independent checks](../../../tests/program23/test_s28_inference.py)

## Scope and units

This is a deterministic reference for invented daily differences. Only the adverse-cost validation panel can supply a column to the 57-slot procedure. The report layer joins the frozen questions to complete accounts on the same ordered calendar, retaining valid idle dates. One date supplies one observation across all columns, regardless of how many triggers, fills, campaign labels or shared accounts it contains. Positive favors the first policy in the registered ID. The signed difference uses fixed initial capital. A USD 1 change on USD 10,000 contributes one basis point.

The numerical interface requires all 57 keys. The caller supplies one exact integer or rational difference per date in each available column and an explicit missing value for an unavailable comparison. Unequal lengths, floats, booleans, missing individual observations and a smaller family are rejected. The numeric routine sees positions in the calendar. The report layer must reject swapped dates and substitutions before projecting amounts into these positions.

| Difference column | Mean | Interval and tail count | Probability and decision |
| --- | --- | --- | --- |
| Missing or invalid comparison | Undefined | Undefined | Bookkeeping 1, untestable |
| Constant, including one date or identical paths | Exact constant | Undefined | Bookkeeping 1, untestable |
| Varying | Exact mean | Computed | Tested, including when the measured probability equals 1 |

Constant CASH is expected. A varying candidate against CASH remains testable. A varying account minus an account that always differs by two basis points has a constant difference and remains untestable. Always retain the reason a comparison was unavailable and the distinction between an observed effect and a decision.

## Frozen resampling convention

The generator revision is `P23-PCG64-XSL-RR-v1`. Its Python implementation has no third-party dependency. [The tests](../../../tests/program23/test_s28_inference.py) pin the states and initial raw words for seeds 0, 42 and 20261221. Only the last seed is used by the reference. The exact uniform mapping and random-word consumption below are part of this revision.

1. Use the single 32-bit seed word with three zero words, four-word mixing and eight 32-bit output words as specified in `_seed`. Pair adjacent words low first. The first two pairs give a 128-bit starting value, high pair first. The last two form the stream selector in the same order. Double the selector and add one modulo 2¹²⁸. The resulting odd increment is `73243756881998895577771214811386004613`. The initialized state is `191736102045510426680552993915670791773`.
2. Advance the state modulo 2¹²⁸ by multiplying by `47026247687942121848144207491837523525` and adding the increment. Exclusive-or its high and low 64-bit halves. Rotate that word right by the new state's top six bits. The first three unsigned outputs are `15490591621757619443`, `3106278899235618634` and `14280691882723296224`.
3. For a uniform integer in `[0, m)`, discard words at or above `floor(2⁶⁴ / m) × m` and reduce the accepted word modulo m. For each draw, choose the initial date uniformly from the n dates. For every subsequent date choose a uniform integer below the mean block length. Zero consumes a fresh uniform date. Every other value advances one date with circular wrap. Stop at n indices, start a new draw with a fresh uniform date and continue on the same stream.
4. Generate 50,000 draws for mean block length 20. Repeat with a fresh generator at the same seed for each diagnostic length 5 and 60. Each draw supplies the same date indices to every comparison. Record the SHA-256 of all n × 50,000 zero-based indices, each encoded as a four-byte unsigned little-endian integer in draw order. Keep the generator revision, seed, date count, block length, draw count and calendar binding with the digest.
5. Keep all three results. Diagnostics can reveal sensitivity to block length. They cannot replace the primary result. Marginal intervals are descriptive and carry no simultaneous coverage guarantee.

## Exact tail and percentile checks

Lift each column to a common integer denominator s. Write S for its observed sum in integer units and B for a resampled sum. The observed mean is `S / (ns)`. Subtracting the observed mean from every sampled difference gives the centered mean `(B − S) / (ns)`. A draw reaches or exceeds the observed mean exactly when `B ≥ 2S`. Integer comparison includes equality without a floating tolerance. The upper tail is `(1 + number reaching the threshold) / 50001`.

Sort the 50,000 uncentered sums ascending. The empirical inverse CDF uses one-based ceiling ranks 1,250 and 48,750 at 2.5% and 97.5%. Divide both by ns. Identical integer columns may share computed sums. Each keeps its own scale, ID and place in the correction.

For differences `(0, 1)` the mean is 0.5 bp. Only indices `(1, 1)` reach the centered threshold and do so by equality. At the three block lengths 20, 5 and 60 the respective counts are 678, 2,608 and 250. The primary probability is 679/50,001. The primary interval collapses to [0.5, 0.5] even though the observed column varies. This tiny drawing checks the algorithm and offers no evidence of precision. With `(0, −1)` every draw reaches the threshold. With `(2, 1)` none do, giving a minimum probability of 1/50,001.

### Four-date receipt

The independent reference uses split-word arithmetic from the frozen starting state, encodes each index separately and counts the frequencies of four-date multiplicities. For each column it explicitly compares centered rational means and accumulates probability mass to each percentile. The implementation and this calculation agree on every tested column. For the sparse path `(0, 0, 0, 4)` the mean is 1 bp.

| Mean block | Hits | Marginal interval in bp | SHA-256 of all indices |
| ---: | ---: | --- | --- |
| 20 | 1,514 | [0, 2] | `c7fd3d6e87fec083e8ca01a5428ef52923459db42f2cacf7a24ae1ba3d45a165` |
| 5 | 5,275 | [0, 2] | `10e40c706c478adbd002df645b58809c7f0e332b1c802247434d1d5b06c8026d` |
| 60 | 538 | [1, 1] | `589312f449309b46a847254f584768397e131e3165e050cabc36650a43d2eafe` |

The first primary rows are `(3, 0, 1, 2)`, `(1, 2, 3, 0)` and `(3, 0, 1, 3)`. Moving the outlier to the first date gives 1,520 primary hits, and moving it to the third gives 1,500. These Monte Carlo counts use exactly the same dates in each draw. Permuting the account input order leaves results identical.

## One Holm family

Sort raw probabilities ascending, breaking ties by ascending ASCII question ID. At rank k starting at 1, reject only while the raw probability is at most `0.05 / (58 − k)`. The first failure ends rejection. The adjusted probability at rank k is the running maximum of `(58 − j) × p[j]` through k, capped at 1. Return records in ascending ID order, including ranks and thresholds. Arithmetic is rational throughout.

- Two ties at `1/1140` occupy ranks 1 and 2. Equality at rank 1 passes. Both adjusted values equal 0.05. The next two probabilities equal the midpoint of `1/1100` and `1/1080`. Rank 3 fails. Rank 4 falls below its own threshold yet remains unrejected because rank 3 failed.
- A correction-only stress gives 56 favorable columns and one missing ICT-H versus ICT-A column. All 21 ICT slots and all 57 joint slots remain visible. The absent test has rank 57 and probability 1 for bookkeeping. The other adjusted probabilities are 57/50,001. This stress supplies numeric columns directly and cannot be interpreted as a consistent set of account histories.
- Each block scenario has one correction across all five educators. Their subtotals of 6, 9, 9, 12 and 21 are coverage counts. No denominator shrinks after a missing comparison. A corrected rejection alone cannot pass sample, cost, fragility, economic or data-eligibility requirements.

No historical input, research claim, market operation or trading authorization follows from these software examples.
