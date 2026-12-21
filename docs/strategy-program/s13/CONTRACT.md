# JEA-B and JEA-D decision and accounting record

[Sprint receipt](README.md) · [G2](../s11/G2.md) · [Frozen definitions](../s02/DEFINITIONS.md) · [Priority](../s02/PRIORITY.md) · [Case map](coverage.csv) · [Checker](verify.py)

## Question and scope

P23-S13/invented/v1 implements P23-G0.1/JEA-B and P23-G0.1/JEA-D. The [directed question](../s01/questions.csv) is JEA-B minus JEA-A on the same observations, with a separate book for each. JEA-D has a weekly decision unit and its own tape. It contributes no observation to that paired difference. Comparisons to CASH, C00 and the full batch remain in the program register.

Use the original [A](../../jeafx/strategies/A.md), [B](../../jeafx/strategies/B.md), [D](../../jeafx/strategies/D.md), [chart rules](../../jeafx/RULES.md), [execution](../../jeafx/EXECUTION.md), [benchmarks](../../jeafx/BENCHMARKS.md), [verification](../../jeafx/VERIFICATION.md) and [study](../../jeafx/STUDY.md). The verifier checks these against the [S01 inventory](../s01/sources.sha256). The parent revision is `5ed4513cfff7ba04c9635e9db3197ba2238f8f51`. The S11 pilot remains unchanged.

Both demonstrations start each independent synthetic EURUSD account at USD 10,000. Prices below are integer offsets from 110000 points, with one point equal to 0.00001. Quoted times are UTC. Spread is ten points on the main examples. The two profiles use two and five points of market or stop slippage, respectively, with USD 7 and 10 per lot round trip. The S07 ledger uses exact fractions, including entry and exit commission, executable marks, financing, margin and size constraints. The 0.01 lot step is worth USD 0.01 per point here.

## Same H4 opportunity

The [A/B tape](../../../tests/program23/confirm_tapes.py) expands the invented S11 schedule to six weeks with complete M15 evidence. The main buy has 3,014 deliveries and input digest `8ba7c036e566722ea1ceb9517523d6d78dd913fe503b32779c62564fc053fed4`. It supplies raw quotes and proofs. Both policies reconstruct the H4 parent and D1 target using the same S11 definition. B separately aggregates M15. A fill or pause in one book cannot remove evidence or change capacity in the other.

| UTC time | Observed evidence | Decision |
| --- | --- | --- |
| Wednesday 16:00:00.100 | H4 demand [980,1080], K 1200, P 930, fresh D1 target 1600 | A may attempt a passive order after processing. B starts monitoring. |
| Thursday 06:00:11 | Bid 1080 touches the parent | Both books record the same contact key. B uses highs 1190 and 1140 known strictly before 06:00. |
| 06:00:13 | Ask 1080 | A fills at 1080 with protection at 979. B has no order. |
| 06:30–06:45 | First later close 1170 above 1140. Two preceding bars give [1030,1100]. | The 90-point body covers the 70-point base. Overlap with H4 is 50. |
| 06:45–07:00 | Next low 1120 remains above 1100 | No early limit. Finality arrives at 07:00:00.100. |
| 07:00:02.101 | Bid 1190 and ask 1200 | B reserves the new 1100 limit with stop 1029 and the original 1600 target. |
| 07:01 and 07:05 | Ask 1100 then bid 1600 | B fills and is immediately protected. Both exit at the common target. |

[Confirmation](../../../src/forex_demo_lab/program23/jea_b.py) consumes the first crossing close. A crossing on the contact bar fails. The next bar is too early for a two-bar base. Bars two through eight qualify, and separation may occur on bar nine. The base must overlap the H4 area by positive width and sit on the correct side of k. A late pre-contact close can defeat the [frozen pivot](../../../src/forex_demo_lab/program23/jea_turn.py). It cannot replace it.

Monitoring expires on supersession, lost direction, a target visit, adverse child close or the original deadline. Keep descriptive visits even after a supersession. An activated limit retains its place, subject to price and published invalidation. The child's fourth following quarter-hour end is exclusive and the earlier parent, closure and partition limits prevail. A bid-only touch followed by departure ends an unfilled first visit. An ask crossing an effective buy limit takes priority, including an executable gap with immediate protection.

### Independent funding and missed trades

The [paired report](../../../src/forex_demo_lab/program23/jea_pair.py) verifies the same input digest, delivery steps, daily zones, complete original parents, visit observations and aligned funded days. It retains every origin including unvisited, jumped-through, vetoed and blocked keys. The visited subset requires an in-zone return. Both, A only, B only and neither are separate counts. One-sided outcomes retain win, flat or loss and the other branch's reason. A valid abstention contributes zero. Corrupt, incomplete, unmatched or unsettled evidence withholds the comparison.

| Invented path | A base | B base | B − A | A adverse | B adverse | B − A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Worked buy | +112.86 | +152.83 | +39.97 | +107.10 | +142.10 | +35.00 |
| Reflected sale | +100.60 | +130.41 | +29.81 | +95.00 | +124.80 | +29.80 |
| A stopped before B is ready | −26.18 | +152.83 | +179.01 | −26.25 | +142.10 | +168.35 |

The amounts are net USD changes. Each row is an independent alternative. In the base buy, A earns (520 − 7) × 0.22 and B earns (500 − 7) × 0.31. B enters 3,647 seconds later and pays 20 more points. Its smaller stop distance raises the relative spread from 10/101 to 10/71 and permits a larger size. The reflected sale uses k 1260, entry 1300, ask stop 1381 and ask target 810. The distance changes from 111 to 81 and entry is 3,649 seconds later.

In the loss path, bid 970 stops A at 968 or 965 during the contact bar. The next two quarters supply B's clean base. Separation is only known at 07:15:00.100. B cannot retroactively cancel A's loss. In a different path the objective is reached before confirmation and B misses A's USD 112.86 gain. Excessive A activation spread can instead leave B as the only fill. A second H4 origin can supersede B monitoring while A retains its first order. The two contacts then arrive in reverse order. A carries 0.22 lots through Thursday midnight for USD 0.66, leaving USD 112.20. The B minus A daily changes of 0, +4.18 and −116.38 reconcile to −112.20.

## Weekly change and market retest

The [weekly tape](../../../tests/program23/weekly_tapes.py) supplies 16 venue weeks and 2,064 deliveries on the ordinary buy, input digest `0c1475dc9e72f1cf30fae96527865fbe0074f5ae42cb7cade04956af92d53bbb`. Twelve completed weeks precede funding. The [weekly selector](../../../src/forex_demo_lab/program23/jea_week.py) requires the completed W1 and its final D1 to agree on the last observation, closing bid and scheduled end. Use the later proof, strictly before reopening. An unresolved week cannot authorize a watch. A changed observation invalidates the run.

- Four alternating swings at 1750, 850, 2180 and 950 establish rising highs and lows. The weekly close of 1500 stands above P at 950. Select the highest fresh demand wholly between P and the close and nearest untouched supply above the close. Resolve ties by latest formation and stable identity. Reverse the geometry for a sale. Use the full raw touch history and only four-bar formations in the last 120 published daily bars.
- Funded reviews 13 and 14 have different decision keys, one underlying D1 [1050,1160] and one target 2100. The unused first watch ends. Contact in week 15 spends the origin even if entry fails. Review 15 has no eligible location and the final proof has no following week. The ordinary path has two selected reviews, one distinct selected location and one trade. An alternative closer demand at 1290 takes priority and its failed contact allows no fallback.
- The [weekly strategy](../../../src/forex_demo_lab/program23/jea_d.py) observes reopening through week end. A jump through, truncated H4 contact, target visit, confirmed loss of P or adverse H4 close can end unfilled work. Each review keeps one choice. An existing position remains protected on its original terms through later reviews.

| Wednesday UTC | Evidence | Decision |
| --- | --- | --- |
| 04:00–08:00 | First contact at 06:00, low 1080, close 1170 | Freeze the two prior confirmed H4 highs 1370 and 1240. The contact close has not crossed k. |
| 08:00–12:00 | Close 1265 through 1240 | The first strict close in six later complete H4 bars qualifies. Its proof arrives at 12:00:01. |
| 12:00–13:00 | Low 1250 | Already in progress at publication. A return to 1240 in this interval would have spent the attempt. |
| 13:00–14:00 | Low 1230, close 1270 | First return holds above k. Publish at 14:00:01. |
| 14:00:03.000 and .001 | Two 1270/1280 quotes | The tie cannot enter. At .001 the base buy fills at 1282 including slippage and immediately protects at 1049. |

A wick or equal H4 close cannot confirm. Count complete scheduled buckets across a shortened session. Exact H4 publication at the hour can admit that hour. The first of four eligible H1 bars touching k must close strictly back on the intended side. A missed or failed retest exhausts the watch. Require the next contiguous hour for entry. The earliest cutoff among that hour's end, weekly close, closure and account deadlines wins, even if quote readiness would otherwise be ambiguous.

From the retest bar's end, the unslipped bid stop boundary is one point beyond the D1 far edge. Equality at the far edge itself is allowed during processing. At the first eligible market attempt require the bid strictly back beyond k. S08 applies spread, slippage and the room floor once. The D-specific signal inside scheduling preserves the original daily anchor for pricing. Filled positions use the frozen executable sides. A reflected sale has P 2050, supply [1840,1950], k 1760, bid target 900, entry 1728, ask stop 1961 and ask target 910.

### Reward and settlement

At 1282 the distance is 233. A target of 1981 supplies exactly 699 and passes. A target of 1980 fails by one. Adverse entry 1285 needs 708 and has only 696 to 1981. With the original target 2100, trading through 1981 leaves the position open. There is no automatic 3R exit.

| Independent Wednesday trade | Lots | Fees | Triple debit | Net at target | Net at ordinary stop |
| --- | ---: | ---: | ---: | ---: | ---: |
| Buy, base | 0.10 | 0.70 | 0.90 | +80.20 | −25.10 |
| Sell, base | 0.10 | 0.70 | 0.45 | +80.65 | −24.65 |
| Buy, adverse | 0.09 | 0.90 | 1.62 | +70.83 | −24.21 |
| Sell, adverse | 0.09 | 0.90 | 0.81 | +71.64 | −23.40 |

The base buy earns 818 × 0.10 − 0.70 − 0.90. Its ordinary stop settles at 1047, for −235 × 0.10 − 0.70 − 0.90. The weekend example retains the same position through a new review. Financing is 0.90 + 0.30 + 0.30. A reopening bid of 900 settles at 898, for −384 × 0.10 − 0.70 − 1.50 = **−40.60**. Planned risk was 24.20. The stop cannot cap a gap loss. All settled D paths used for the accounting comparisons reconcile 27 funded UTC dates.

## Reproduction and limitations

The [journal adapter](../../../src/forex_demo_lab/program23/jea_replay.py) binds the declared plan, entire raw tape, predecessor release and policy revision. The complete tape digest is a recovery check only. A strategy sees one delivery at a time. Every result enters the chain. Full private fingerprints accompany decision and exposure transitions, financing, failures and the seal. Resume reconstructs input prefixes and checks bytes against the caller's retained tip. The [recovery tests](../../../tests/program23/test_s13_replay.py) compare every receipt and final balance with an uninterrupted path. They also check stale tips, unequal costs, changed future inputs, duplicate identities and durable terminal faults.

| Durable restart on base costs | Stop after delivery | Uninterrupted and resumed seal |
| --- | --- | --- |
| B, child limit reserved | 2855 | `8bbd556a79a8d4b9c82f34dc077174c1108f37e878b8fcd1d26ef6dc412fdf78` |
| D, pending retest then weekend exposure | 1821 and 1942 | `aa74458facda17ec74f4656e2279ce83132be99d280213e21d8939f435a3c1ee` |

These are short, deliberately constructed witnesses. Neither panel meets the [common history requirement](../../jeafx/RULES.md) of 120 completed weeks and the other common grids. The tapes provide no independent historical blocks, latency estimate, statistical comparison or evidence of an edge. They cannot rank the policies. The remaining [data restrictions](../s03/README.md) still apply.
