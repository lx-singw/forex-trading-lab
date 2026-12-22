# S27 · Shared opportunities and repeat observations

Six [S04 cases](../s04/shared.csv) compare opportunities before drawing any conclusions from fills. All examples use invented inputs. The chapter examples supply already settled amounts. The separate engine checks replay prices through the earlier chart, admission, execution and funding code.

[The comparison](../../../src/forex_demo_lab/program23/opportunities.py) accepts two settled rows per shared key, one per account. Callers establish the common tape, profile and original population through the strategy-specific replay first. The comparison aligns keys in the left account's order and subtracts left from right. Retain the reason for every skip. A filled scratch has zero cash and counts as a fill. Missing rows, repeated keys, unavailable amounts and cash assigned to a skip fail the comparison. Empty denominators give undefined rates.

## Three chapter examples

[The tests](../../../tests/program23/test_s27_funnels.py) reproduce every row with exact rational arithmetic. Fill counts below run in the order both, left only, right only, neither. Units stop at each example.

| Case and source | Left / right | Contributions by original key | Fill counts | Net left / right | Difference on joint fills | Difference on all keys |
| --- | --- | --- | --- | --- | ---: | ---: |
| [JEA/V03](../../jeafx/BENCHMARKS.md#why-both-denominators-matter) | A / B | +20, −50, +10, 0 | 1, 2, 0, 1 | +40 / +20 | +10 | −20 |
| [IE/V04](../../inter-equity/BENCHMARKS.md#a-pencil-example-that-penalizes-missed-winners) | A / B | 0, +1, −6, 0, 0 | 3, 2, 0, 0 | +10 / +5 | 0 | −5 |
| IE/V04 | A / C | +2, 0, −6, +1, −3 | 2, 3, 0, 0 | +10 / +4 | +2 | −6 |
| [TM/V06](../../trader-mayne/BENCHMARKS.md#worked-accounting-with-missed-trades) | E0 / E | +1, −2, −3, 0, +2 | 2, 2, 1, 0 | +5 / +3 | −2 | −2 |

- JeaFx A earns 40/3 per fill against B's 20. The fourth base expires unvisited. Including all four changes the comparison to 10 against 5 per base.
- IE-B wins 2/3 against A's 3/5. Skipping one loss also misses a gain of six. IE-C leads by two on joint fills and misses eight net units elsewhere.
- Mayne E wins 2/3 against E0's 2/4. The early loss avoided and late-only gain leave a shortfall after the smaller joint gain and missed winner.

On separate base-cost replays, net differences agree with summed daily equity differences. [S13](../s13/README.md) gives B minus A +39.97 USD. [S16](../s16/README.md) gives B minus A zero and C minus A +132.50 USD. [S18](../s18/README.md) gives E minus E0 −42.10 USD. Each comparison uses only its own common inputs.

## CL/V04 · From parent to release

[The source check](../../comlucro/VERIFICATION.md) starts with the H4 parent before either account's spread or capacity test. Five [S14](../s14/README.md) variants share the same initial impulse. Each replay has exactly one decision in each account.

| Variant | Decision | Activated limit | Final evidence |
| --- | --- | --- | --- |
| Gap and valid block | A | A | Filled, split settlement |
| No gap and no return | B | B | Time expired |
| Objective reached before fill | A | A | Cancelled on spent target |
| Wide spread at admission | B | None | Spread veto, no switch to A |
| Missing block | Neither | None | No attempt |

For every transition into a reservation, the test matches the origin and signal to the later release. A fill consumes the reserved quantity. Cancellations and expiries have an explicit veto. Partial exits do not create more activations.

[CL-C](../s21/README.md) has its own H1 population. A close on J spends the level and counts as one failed excursion, with zero reservations. Two further variants each have one reclaimed excursion and one reservation. One fills and settles both halves, the other expires. The repeated suffix variants measure behavior and have no independent sampling interpretation.

## IE/V05 and TM/V07 · One episode can have many labels

The test indexes each observation by input digest and chart origin. Each link retains the event ID, description and a position identified by input digest, profile, policy and entry event. The exit and net posting belong to that position. A repeated identical link adds nothing. A contradictory posting for an existing position fails.

- **[IE/V05](../../inter-equity/VERIFICATION.md)**. S, A, B and C share one H4 block observation. U and W give two trigger events. Four accounts retain four separate postings. Repeating an invented interview description twice adds one reference and zero cash.
- **[TM/V07](../../trader-mayne/VERIFICATION.md)**. The [S22](../s22/README.md) H4 contact and B position receive four illustrative labels A, B, D and E. This still gives one observation and one B posting of +69.29 USD. The independently replayed D entry has its own +97.41 USD posting on the same observation. A and E are annotations here. Their weekly and London keys remain distinct and no simultaneous A or E signal is inferred.

The checks cover bookkeeping and attribution on specified paths. They provide no market sample, performance estimate, causal interpretation or evidence of independent trials.
