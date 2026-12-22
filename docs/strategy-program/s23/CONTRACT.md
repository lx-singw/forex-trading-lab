# P23-S23 · Two F7 entries and three uses of the far edge

[Sprint overview](README.md) · [Strategy cards](../STRATEGIES.md#f7) · [Priority rules](../s02/PRIORITY.md) · [Verification map](coverage.csv)

## What the comparison measures

F7 requires a failed push into one side of a range, recovery and a separate closing break through the other side. [JEA-C](../../jeafx/strategies/C.md) derives its range from a slowing approach to a preselected location. [ICT-E](../../ict/strategies/E.md) derives it from four scheduled New York bars. Each has a separate detector, clock and population of opportunities. The exact thresholds belong to the lab's P23-G0.1 hypotheses.

The experiments below use invented EURUSD bid and ask events. Prices are integer points above 1.10000, with one point equal to 0.00001. An independent USD 10,000 account runs each policy and cost profile. No historical quotes, performance estimates or order connections enter this release.

## Seven M10 closes

The [JEA-C detector](../../../src/forex_demo_lab/program23/jea_slow.py) uses the [JeaFx rules](../../jeafx/RULES.md) on H1. It freezes the alternating confirmed pivots before departure, requires the first breaking close through K and waits for separation. It checks the original protected swing P and trend on each H1 publication, including intermediate bars in a batch. Older uncommitted watches can be superseded. A rejected first visit cannot be retried.

On Friday 12 May 2000 the [constructed sale](../../../tests/program23/slow_tapes.py) has P at 1500 and K at 1170. Supply spans 1300–1430. Departure begins at 11:00 UTC and the separation hour ends at 13:00. The unique M10 base starts at 10:40 and 10:50, followed by departure at 11:00 and separation at 11:10. Its 1320–1360 range is inside the parent. The nearest untouched opposing H4 demand starts at 800. Selection freezes that objective before any reward or cost check.

| Observation in UTC | Evidence | Consequence |
| --- | --- | --- |
| 13:30 through 14:30 bar starts | Seven closes 1120, 1170, 1220, 1260, 1270, 1275, 1280 | Early progress E = 140 and later progress F = 20 |
| Last three bars | Highs 1290, 1292, 1291 and lowest low 1250 | J = 1292, k = 1250, width W = 42. Three highs within two points |
| 14:40 bar t | High 1348, low 1270, close 1284 | First hourly visit reaches the child and reclaims the shelf without crossing k |
| 14:50 bar c | Open 1284, high 1290, close 1232 | First close below k. Directional body 52 covers W |
| 15:00:00.100 | Publication of c | Start a two-second processing delay |
| 15:00:02.100 and 15:00:02.101 | A tie followed by 1230/1240 | Wait on the tie. The later quote supplies the sale |

For a sale use signed progress in the rising direction. For a purchase reverse the sign and recompute the edges from the reflected bids. Require E positive, 0 ≤ 2F ≤ E, positive W, 2W ≤ E, at least two qualifying extremes and a shelf outside the parent. The seven bars cover 70 minutes. The detector retains all spreads, the range sum and 160 points of absolute close movement as diagnostics. Neither the sweep nor c enters those calculations.

The [chart tests](../../../tests/program23/test_s23_slow.py) move each numerical boundary independently. The last scheduled predecessor may publish alongside t. Its identity stays fixed. A nested formation first published alongside the H1 parent is too late because H1 runs first. A concurrent loss of H1 direction vetoes the M10 turn. A first visit reaching only 1319, a jump over the nested interval, a double-sided sweep, a fresh adverse extreme, a failed reclaim or a weak first break ends the attempt. The third later bar can confirm. The fourth cannot. A close equal to k does not confirm.

Two malformed C03 inputs exercise the nesting validator directly. A contained pair of M10 candles cannot protrude outside the H1 high and low on consistent quotes. The second injection shifts separation into the wrong hour. Actual quote sequences test missing separation, spending and first contact. The short synthetic warm-up requires 201 H1, 120 M10 and at least four H4 bars through funding. Historical eligibility would require the full common history, including 120 completed weeks.

## Four New York quarters

The [ICT-E detector](../../../src/forex_demo_lab/program23/ict_box.py) shares the [New York reference](../s19/CONTRACT.md) and date exclusions with ICT-D. It uses the [ICT clock](../../ict/CLOCKS.md) and [strength rule](../../ict/RULES.md) on its own quarters. The [constructed purchase](../../../tests/program23/box_tapes.py) on Tuesday 6 June 2000 has a prior range of 800–2000, prior close 1700 and target 2000.

| New York time | Evidence | Consequence |
| --- | --- | --- |
| 07:30 to 08:30, end excluded | Four full M15 bars give 1200–1350 | Width 150 is within the 300 limit. T lies strictly above 1350 |
| 08:30 | First bid O = 1280 | Inside the box, assigned to the next bar. The box proof arrives one second later |
| 08:31 | First strict adverse breach to 1150 | Freeze the excursion bar S. Its low Y supplies protection |
| 08:45 | S closes 1300 | Recovery past O inside the range. The high edge remains untouched through S |
| 08:45 to 09:00 | M opens 1300, low 1290, high 1410, close 1400 | Body 100 exceeds twice the ten-bar median of 40. Close is in the top quarter |
| 09:00:01 to 09:00:04 | Proof, two-second delay, then 1400/1410 | Wait at 09:00:03. Buy on the next quote at 09:00:04 |

The [box tests](../../../tests/program23/test_s23_box.py) isolate the 08:30 opening from the box proof. The baseline requires a quote exactly at the reference. A declared lag bound only admits a supported first opening in the first M5 interval. Unknown or ambiguous support fails closed. A breach before both facts are available is spent. A later favorable quote cannot repair it.

Touching the far edge before or during S disqualifies the day. S must end by 10:00. After S an intervening wick beyond the far edge is allowed. Only the first crossing close among the next four scheduled M15 bars can establish expansion. It must open at or behind the boundary and pass both strength tests. A zero median, weak first break, open already through the edge, return to the adverse edge or earlier target visit ends the opportunity. A 10:00 recovery can qualify. A crossing ending at 11:00 leaves no eligible time. Sale paths mirror bids around 3000 and recompute their own candles.

## During the wait

[Market execution](../../../src/forex_demo_lab/program23/expansion.py) follows [S08](../s08/README.md). Both source and receipt must clear readiness. Use only the first eligible quote within the next contiguous bar, subject to the earlier strategy and account cutoffs. No reservations or retries. The [timing tests](../../../tests/program23/test_s23_timing.py) separate two easily confused rules.

- **JEA-C** checks k at the attempt. A return to 1250 during the delay followed by 1230 in time is eligible. Equality at the attempt rejects the sale. From c's end, 1360 remains inside protection and 1361 cancels. A touch at 800 before publication retires the watch. A touch after publication cancels the waiting order. Unfilled work also expires at loss of the H1 conditions, the eighth hourly deadline or a scheduled break.
- **ICT-E** requires every bid from M's end through the decision to stay strictly beyond the far edge. Even a single bid at 1350 before proof or during the delay cancels the purchase despite a later return to 1400. The target and adverse-edge vetoes still apply. The market window ends no later than 11:00.

Both experiments reject a 16-point spread on the sole attempt even if the next spread is 10. A 15-point spread passes on these paths.

## Account arithmetic and recovery

The [account tests](../../../tests/program23/test_s23_accounts.py) exercise both directions under each profile. The base model uses two points of adverse market slippage and USD 7 per lot round trip. The adverse model uses five points and USD 10. Sales translate the buffered chart stop and chart objective to ask once using the entry spread. Purchases enter on ask and protect on bid. Each fill receives immediate protection.

| Profile | Policy | Purchase entry / stop / target | Sale entry / stop / target | Lots | Planned risk USD | Fees USD | Net at target USD |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Base | JEA-C | 1182 / 1039 / 1600 | 1228 / 1371 / 810 | 0.16 | 24.32 | 1.12 | 65.76 |
| Adverse | JEA-C | 1185 / 1039 / 1600 | 1225 / 1371 / 810 | 0.15 | 24.15 | 1.50 | 60.75 |
| Base | ICT-E | 1412 / 1149 / 2000 | 1598 / 1861 / 1010 | 0.09 | 24.48 | 0.63 | 52.29 |
| Adverse | ICT-E | 1415 / 1149 / 2000 | 1595 / 1861 / 1010 | 0.08 | 22.48 | 0.80 | 46.00 |

At a JEA-C sale bid of 1186, base slippage gives 1184. Reward 374 equals twice 187. One point worse misses the minimum by three points. For ICT-E, changing only the decision quote to 1428/1438 gives a modeled buy at 1440, stop 1149 and target 2000. The 560 available points fall short of 582 by 22. Both rejections leave the account flat and incur zero fees, even when the later market reaches the objective.

| Base path | Ordinary stop | Gap through protection | Forced exit on the surviving path |
| --- | --- | --- | --- |
| JEA-C sale | 1373, −24.32 USD | Ask 1560, cover at 1562, −54.56 USD | Partition liquidation at 1242, −3.36 USD |
| ICT-E purchase | 1147, −24.48 USD | Bid 1000, sell at 998, −37.89 USD | New York 16:00 at 1498, +7.11 USD |

Both gap losses exceed planned risk. Missing the final executable quote leaves the JEA-C account unresolved with protection and quantity retained. [Replay](../../../src/forex_demo_lab/program23/expansion_replay.py) binds the S22 release, policy, calendar, opening tolerance, profile and full input. The [restart tests](../../../tests/program23/test_s23_replay.py) interrupt after t publishes and on the protected ICT-E entry. Each duplicate delivery is inert. Reconstructed rows and final accounts match uninterrupted execution. Changed plans, inputs, lag bounds, costs, conflicting identities and stale journal tips fail closed.

## Three uses of the far edge

The [shared tape](../../../tests/program23/edge_tapes.py) and [three-account comparison](../../../src/forex_demo_lab/program23/expansion_review.py) implement the [integration exercise](../STRATEGIES.md) with a wider price scale to leave room for spread and the minimum reward. The three policies see the same 639 funded deliveries. London has 1,843 earlier deliveries for its history. [S19](../s19/README.md) verifies calendars, partition, quotes, timing, proofs and duplicate identities after adjusting only local ordinals. Changing one funded ask or proof invalidates the comparison.

On 6 June 2000 all three boxes happen to be 1300–1500. [TM-E](../../trader-mayne/strategies/E.md) observes 00:00–07:00 London. [ICT-D](../../ict/strategies/D.md) observes 19:00–00:00 New York. ICT-E observes 07:30–08:30 New York. The two New York opening bids are both 1310 and their daily target is 2050. Their windows differ, so the tape repeats the same 14 quotes at 07:15 London and 08:30 New York. The first occurrence serves London and Judas. The second serves ICT-E. These are two occurrences of the same pattern on one tape.

Each excursion starts at 1310, reaches 1290 two minutes later and closes at 1330. Change the one-minute bid or the following close and the quotes holding that close through the decision. The [comparison tests](../../../tests/program23/test_s23_edges.py) check the exact observation that admits or retires each path.

| Variation | ICT-E | ICT-D | TM-E | Only funded trade, base costs |
| --- | --- | --- | --- | --- |
| First bid after open 1320, later close 1340 | No expansion | Low breached first | Target available | TM-E buys 1352, exits 1500, +47.94 USD |
| First bid after open 1501 | Far edge spent | High then low, recovery past midnight | Target spent | ICT-D buys 1342, exits 2050, +280.40 USD |
| First bid after open exactly 1500 | Far edge spent | Equality leaves the low as first strict breach | Target spent | None |
| First bid after open 1320, later close 1510 | Separate strong close and hold | Low breached first | Target spent before entry | ICT-E buys 1522, exits 2050, +52.10 USD |

The reflected expansion on 13 March 2012 uses the four-hour London–New York offset during the daylight-saving mismatch. The box becomes 1500–1700, the far edge is still 1500 and only ICT-E sells. Adverse modeled prices are 1485 / 1721 / 960 for entry, stop and target. The 0.09-lot sale nets USD 46.35.

The review checks equal funded dates, separate accounts, the common ICT plan and the independently reconstructed prices. It reconciles each outcome against gross, fees and carry and both ICT-E daily differences against the corresponding net totals. No-trade dates remain present. These comparisons demonstrate different entry conditions on chosen examples. They cannot establish which strategy performs better or how often their opportunities coincide.

## Reproducible inputs

[Verification](verify.py) rebuilds each ordered input digest. Both New York policies share the shorter sequence in the edge comparisons. The London digest includes its extra history. The digest covers event contents and ordering. The replay record separately binds the plan and costs.

| Example | Deliveries | S05 input digest |
| --- | ---: | --- |
| JEA-C sale | 1559 | `be081e6eb8254501d4811784bc02c287346e1e429e46a1863e4e144cacbf9915` |
| JEA-C purchase | 1559 | `eccec88ab628f10a3707809cfcbafb16b49af896e59954eaf3a533397161746a` |
| ICT-E purchase | 612 | `4851452b5ddb96adb10714fc5709dd9c2c47b7b0e2babaf380fcec3fed63eb24` |
| ICT-E sale | 612 | `0729c54f701dce2e623f290a7d12a31750d02e365064da49224030902d400b9d` |
| ICT-E room rejection | 612 | `3f304f1c906b80eb1b750f4491f230b8a98bc2400f593fc80c88de999d58cb77` |
| Untouched NY | 639 | `56bc3768a744adb73d8618cde17c9cab12ec4fbb2fc9d5230589c28386713b96` |
| Untouched London | 2482 | `ce073e785867cb9740432006b0bbfa1a93855106c6d536c3dbd3ac95aabe2e81` |
| Strict first NY | 639 | `0f2f3042354b4f72da2a397cee2948364aa567aedf7249bdc9db7df9611fc696` |
| Strict first London | 2482 | `5c3cf566088a85e2f8ed5f27f029600cb5a27daabe3262d18cce0216e8bc6076` |
| Equality NY | 639 | `8930ba8f4aadd269c0a3e968935fe7857dbbf00471a7a3a010af95325561970c` |
| Equality London | 2482 | `06c192da4784b4d5a8dc42f172741d26a55e863feaf361521fa35a417fe94cfd` |
| Expansion NY | 639 | `9305b54a29d537aabd428d90cc40a7d14beaa76ba9d69c6b9722d32664826aa1` |
| Expansion London | 2482 | `adac0aa77876a1586ef97f982c32d11971c1cfa2a775cea0b6cdc1a8576f5e60` |
| Reflected expansion NY | 639 | `1b95f43d6edafaf6351e0ca6744d19f00d0a2a938c50081b713f086d0524277b` |
| Reflected expansion London | 2482 | `f3efe5b93cbcbfc1ec96bcc4d8070f62e6c2a4e5bba6860a02514d1299268a8a` |
