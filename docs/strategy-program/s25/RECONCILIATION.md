# Native and common account reconciliation

[Sprint 25](README.md) · [Decision and funding contract](CONTRACT.md) · [Trace evidence](coverage.csv) · [Native checks](../../../tests/program23/test_s25_native.py) · [Account checks](../../../tests/program23/test_s25_accounts.py) · [Protection checks](../../../tests/program23/test_s25_protection.py)

**22 December 2026 · Invented quotes only.** Three calculations have separate jobs. The archived Python definitions show what the committed engines did. The exact native reconstruction expresses those rules in integer points, exact lot steps and rational USD. The common simulator applies the [approved changes](../s02/DEFINITIONS.md#hourly-grid-decisions). Equality between the last two cash balances does not establish equal timing or exposure.

## Matched paths

The [40 rows](coverage.csv) cover one buy and one sale for each of the ten policies under base and adverse costs. Each path starts fresh and uses 237 deliveries. The [generator](../../../tests/program23/challenger_tapes.py) supplies 201 warmup hours, then two funded hours. C03 uses a reversion. The other nine use a move that supports a crossover and a breakout. The second opening records an abstention. Separate negative scenarios exercise rejections and unresolved settlement.

| S05 order | Relative time | Evidence |
| --- | --- | --- |
| 1–229 | Before t | 187 single-price hours and 14 three-quote hours. True ranges sum to 700 points |
| 230 | t | Native opens at bid 111068, observed ask 111078. Adverse votes impose ask 111080 |
| 231 | t + 100 ms | A watermark publishes the complete source bar. Common claims one opportunity |
| 232 | t + 2,100 ms | Exact processing tie. No common fill |
| 233 | t + 2,101 ms | First common attempt at the original spread, with immediate protection |
| 234 | t + 3,000 ms | A 400-point move in the trade direction takes the target at its limit |
| 235–237 | Next opening to end | Flat account through UTC midnight, next publication and final proof |

Here t is the invented Wednesday funding boundary, 1210806000000 ms UTC. The 100-point distance and 200-point objective are identical in both accounts. Native timing is the first difference for ordinary profiles. For adverse votes the 12-point spread floor changes the first effective quote even before sizing. The native quote sequence is zero-based and counts admitted tradeable ticks. S05 order is one-based and also counts publication evidence.

| Matched purchase | Entry native / common | Entry mark USD native / common | Steps | Gross USD | Fees USD | End USD, both |
| --- | --- | --- | --- | --- | --- | --- |
| C01–C08 base and both votes base | 111080 / 111080 | 9996.59 / 9995.38 | 22 | 44 | 1.54 | 10042.46 |
| C01–C08 adverse | 111083 / 111083 | 9995.80 / 9993.70 | 21 | 42 | 2.10 | 10039.90 |
| UNANIMOUS and AGREE2 adverse | 111085 / 111083 | 9995.38 / 9993.70 | 21 | 42 | 2.10 | 10039.90 |

Sales enter at 111066 or 111063. The adverse voting floor affects the ask used for a sale's liquidation mark. Target capping and no financing on these short paths explain the equal net outcomes. Those values are arithmetic witnesses. The inputs deliberately hit the targets.

The verifier reconstructs each row from its plan, ordered input and committed definitions. It compares dispatch, member evidence, reasons, timestamps, quantities, stops, targets, cost flows, carry, marks, daily reference, drawdown, pause state and settlement. It restores archived checkpoints during the trade. Per-row hashes bind the input, plan and exact paired evidence including daily common marks and both closing books. The evidence column names the checker in [the native test module](../../../tests/program23/test_s25_native.py). A missing or mismatched row blocks release. `matched_fixture` applies only to that listed path.

## Discrete boundary differences

The archived code uses binary floating-point prices. The tests allow at most 10⁻⁹ absolute conversion residue in an archived numeric field's comparison unit. Sides, reasons, vote membership, lot steps, trigger sequence and exits have no tolerance. The following **separate counterexamples** reproduce differences on CPython 3.12.3. They are excluded from the matched counts. Exact S02 rules govern the new implementation. The [S10 exceptions](../s10/RECONCILIATION.md#classified-differences-in-the-archived-implementation) for C00 equality, spread and lot floors also remain recorded.

| Counterexample | Archived observation | Exact result |
| --- | --- | --- |
| C03 population z | The low is slightly below −2 in binary. The original misses reentry and can report it one close late | Four lows and sixteen highs put the low exactly at −2. Reentry counts there. Starting from equality does not qualify |
| C04 range endpoint | Twenty zero offsets then +8 and −4 give a computed ratio just above 0.20. The original chooses neutral | 4 / 20 selects the range branch |
| C04 trend endpoint | Net change 14 over path 40 gives slightly less than 0.35. C04, C05, C07 and UNANIMOUS stay out | 7 / 20 selects trend. The breakout and unanimous buy qualify |
| Slow average equality | Offsets `[0] + [4] × 150 + [0] × 49 + [200]` above 111000 make the stored SMA50 slightly exceed SMA200. C01, C06, C08 and UNANIMOUS buy | Both averages equal 111004. Those four abstain. AGREE2 still buys with C00 and C05 alone |
| Adverse C07 and C08 | At the exact half-risk quote the archived calculated net is fractionally low on each side. The next point arms protection | R is USD 21. Net USD 10.50 arms immediately, including a buy bid of 111148 or sale ask of 110998 |

The frozen source remains unchanged. A future comparison that encounters a new unexplained divergence must withhold the affected row.

## When timing and funding change the result

- **Voting evidence.** On one invented path C05 and C06 buy while C00 abstains. AGREE2 takes one 22-step position and UNANIMOUS stays flat. Replacing C00's abstention with a sale vetoes both. In another example the last high and close arrive at t even though their source times are t − 2 ms and t − 1 ms. The receipt-hour vote abstains. The proved source-hour AGREE2 buys. The audit checks both histories independently.
- **Selector.** C03 and C04 take an identical 22-step reversion. C05 retains the selector's range explanation and declines. C07 and C08 preserve the raw C05 and C06 readings even during occupancy.
- **One attempt.** A proof 500 ms late makes a source time of t + 2,500 ms too early even when receipt is later. The first eligible spread is 16 points. The common account rejects it and ignores a cheaper quote one millisecond later. Native had taken the earlier opening and nets USD 42.46. An empty next interval fails coverage unless a closure was declared.
- **Grid.** For C02, 694 points of true range give 694/7 points native and 100 common. A buy at 111080 permits 23 versus 22 steps. Bid 111279 reaches the native target and misses the common target by one point. A later gap fills the common stop at 110898 for a USD 41.58 loss.
- **Margin and financing.** At the deliberately high bid 500000, the adverse native vote takes 21 steps versus 19 common. Wednesday carry per lot is three times 4.5 versus 6 for a buy and three times 2.25 versus 3 for a sale. A sale pays USD 1.4175 native versus 1.71 common. The daily reference records the mark before the debit.
- **Loss limits.** A C01 gap leaves USD 9910.02 against the original 10000 reference. The next sale has a native budget of USD 24.77505 and common room of 10.02, giving 15 and six steps respectively. A deeper gap latches both pauses. If the opening itself closes an existing long, a delayed proof cannot use that opening to reverse.

## Protection and capacity

Base C07 buys 22 steps at 111080 with stop 110980 and target 111280. Initial gross R is USD 22. Bid 111138 gives USD 10.78 net. Bid 111139 gives USD 11 and amends the stop to 111089. That delivery has no exit. A later ordinary touch nets zero. A 120-point jump beyond the new level loses USD 26.40. A direct target on the first qualifying quote exits before any amendment.

On a base C08 sale, a normal overnight debit of USD 0.33 makes the required offset 10.5 points. Native moves to 111055.5 and common to 111055. Another debit leaves both stops unchanged. Ask 111055 closes the common sale. Ask 111056 closes the native sale one delivery later. Final net is −0.22 common and −0.44 native.

On the shared three-hour base tape both parent and child see buys at origins 201 and 203. C05 and C06 still hold the first trade at the second opening. Each ends with one USD 42.46 gain. C07 and C08 close the first at zero, then use the released capacity for a 19-step second trade. Its common grid produces USD 44.27 net versus 30951/700 native. This difference depends on the whole account path. It cannot be measured by replacing just one exit in the parent ledger.

## Remaining limits

The [S03 availability decision](../s03/coverage.csv) still blocks all 40 historical slots for these ten policies across two costs and two partitions. The 40 synthetic rows instead use two directions. S25 adds no participant, matched variant, formal hypothesis or S04 case. It qualifies the reconstructed accounts for subsequent synthetic integration. It supplies no historical estimate, ranking or approval to trade.
