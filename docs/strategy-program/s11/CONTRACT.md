# JEA-A first return and six-account reconciliation

[Scope and results](README.md) · [Gate review](G2.md) · [Test map](coverage.csv) · [Six expected paths](cells.csv)

## Registration and limits

P23-G0.1/JEA-A belongs to family F1. This is its first implementation, `P23-S11/invented/v1`. The two other participants are P23-G0.1/CASH and P23-G0.1/C00. Each has an independent base and adverse book. No additional policy, variant, parameter search or statistical test was opened. The two JEA-A contrasts retain the orientation in the [frozen register](../s01/questions.csv).

The [S01 source inventory](../s01/sources.sha256) binds the [JEA-A chapter](../../jeafx/strategies/A.md), [chart rules](../../jeafx/RULES.md), [order rules](../../jeafx/EXECUTION.md), [case catalogue](../../jeafx/VERIFICATION.md) and [study design](../../jeafx/STUDY.md). The release checker rehashes those five files. [G0 definitions](../s02/DEFINITIONS.md), [priority](../s02/PRIORITY.md) and the [adaptation register](../s02/adaptations.csv) govern the common accounts. Native CASH and C00 retain the [S10 reference contract](../s10/CONTRACT.md).

**Separate smaller panel declaration.** This is a finite software witness under the smaller-panel provision in the JeaFx chart rules. All observations are [integer constructions](../../../tests/program23/jea_tapes.py). Calendar dates label an invented clock. There are no imported market observations, prebuilt chart levels or supplied trade decisions. No feed delay or maximum observed gap is certified. There is no historical reader.

- Six simulated New York venue weeks from the week labelled 1 May 2000, 30 complete D1 sessions, 720 H1 buckets. Funding begins Wednesday 7 June at 00:00 UTC. The final new-risk cutoff and liquidation start coincide at Friday 9 June 20:59:59 UTC. The final watermark at 21:00 UTC is exclusive for prices.
- At first funded quote 668, 26 D1, 156 H4 and 647 H1 bars have published. Proof 669 at +100 ms increases the completed pre-funding totals to 27, 157 and 651. H1 opens for all 69 funded hours have observations. The detector requires at least four D1 and 120 H4 already proven at funding. C00 requires its 201 H1 history. All four bars of a funded parent must start in the partition. Earlier D1 targets and all their prior visits remain visible. No funded order or position crosses into the comparison.
- This witness uses the H4 and D1 consumers of A and the H1 control. It does not cover 120 weeks, 120 D1 bars or the lower grids. The [full warmup and evidence requirements](../DATA.md) remain binding before scoring. Sparse invented quotes cannot establish real execution quality.
- The 879 deliveries have S05 input digest `3d81626567cacb2d1c501d2068bc81c503d930b2cea5cf760a9e14432f8acce3`. The S09 encoding of the panel has SHA-256 `c31316d8b9a2021e0aec2f6cf84ef53c789d3f23680f6d7576b9559c902bcfff`. These identify the full fixture for replay. Chart decisions see only the admitted prefix.

## Reconstruct the long from bids

Subtract 110000 from the integer EURUSD prices below. The chart uses bids. Each point is 0.00001. S06 constructs the daily bars from the underlying quotes across the New York close. A single watermark publishes the following daily formation at delivery 605.

| D1 close label | Open | High | Low | Close |
| --- | ---: | ---: | ---: | ---: |
| 29 May | 1630 | 1660 | 1600 | 1630 |
| 30 May | 1630 | 1680 | 1610 | 1640 |
| 31 May | 1640 | 1650 | 1230 | 1260 |
| 1 June | 1260 | 1300 | 1000 | 1080 |

Supply spans 1600 to 1680. The departure body is 380 and the separation high of 1300 clears 1600. No intervening bid reaches 1600. Daily selection considers the closest fresh opposing edge strictly beyond both bid and parent. Equal edges prefer later separation then ascending full key. Room is checked afterwards. A nearer failure cannot promote a farther target.

Before departure the last alternating H4 pivots are high 1150, low 850, high **K = 1200**, low **P = 930**. Each needs two full neighbors on either side within the preceding 120 published bars. A pivot proven exactly at departure is too late. The first completed close beyond K must be the departure. A wick or equal close leaves K available.

| H4 start UTC on 7 June | Proof order | Open | High | Low | Close |
| --- | ---: | ---: | ---: | ---: | ---: |
| 00:00 | 681 | 1060 | 1080 | 990 | 1010 |
| 04:00 | 693 | 1010 | 1060 | 980 | 1030 |
| 08:00 | 705 | 1030 | 1280 | 1010 | 1240 |
| 12:00 | 717 | 1240 | 1340 | 1130 | 1280 |

The shared width is 70. Demand runs from 980 to 1080. The departure opens inside, its body of 210 covers width 100 and it closes above 1200. The separation low is 50 above demand. The [geometry code](../../../src/forex_demo_lab/program23/jea_zones.py) retains the four source bars, their publication proofs and the four pivot windows. The parent key is `e122283367c2395e960f7f1033968a3eaad9a86dd6b243aa87d480e880767580` and the D1 key is `7bebb9453cb3f738c4f885cb241f628c89d77f95bc75545d2c9310dd45477c89`. Both are invariant across cost profiles.

## One opportunity and its alternatives

The [direct policy](../../../src/forex_demo_lab/program23/jea_a.py) observes every eligible formation before target or funding filters. It records all vetoes and follows first bid contact through the original chart deadline even when the funded account is blocked, retired or closed. A future B account can reuse this descriptive key. A has no uncommitted monitoring interval once eligible. A waiting intent owns the sole slot. Other origins remain visible and cannot displace it. Simultaneous origins are numbered in lexical key order for S08. A failed winner gives no second attempt.

| Order | Offset from 16:00 UTC | Input | Common JEA-A consequence |
| ---: | ---: | --- | --- |
| 716 | 0 ms | 1280/1290 | Separation has ended. Proof is still missing. This quote can consume freshness |
| 717 | 100 ms | Watermark | Publish H4, verify direction and P, freeze target 1600, claim slot. Ready at +2100 ms |
| 718 | 2101 ms | 1280/1290 | Both clocks strictly later. Reserve at 1080 with protection at 979 and target 1600 |
| 719 | 3000 ms | 1080/1090 | First bid contact, ask misses. Keep the same reservation and persist the visit |
| 720 | 4000 ms | 1070/1080 | Fill at the resting price, protect immediately. Executable equity is 9995.82 base or 9994.75 adverse |
| 721 | 5000 ms | 900/915 | The stop is crossed. Sell at 898 base or 895 adverse. Release exposure |
| 878–879 | Friday close window | Last quote then watermark | Settle remaining obligations across the six books. Require final proof and flat accounts |

- **Miss.** Substitute 1081/1091 at 720. The first visit ends and 1050/1060 at 721 cannot fill. The account closes at 10000. The entire receipt prefix through 719 matches the fill path. A bid of 1072 with ask 1082 instead stays in the first visit. A touch during processing consumes the setup.
- **Through-gap.** Substitute 900/915 immediately after activation. The resting buy fills at 1080 and stops on that same quote. If bid falls past 980 while ask stays above 1080, the unexecuted order retires. Equality at 980 stays inside. An executable crossing always takes priority over a prospective cancellation.
- **Loss of context.** Check each newly published H4 prefix for lost or mixed direction and closes strictly past the original P. A pre-fill bid visit to T retires the pending idea. Expire before a quote at the eighth following H4 end, an earlier venue break or new-risk cutoff. The eighth end here is Friday 00:00 UTC. The target cannot move. Filled positions retain their executable protection through later chart changes and rollover.
- **Short.** Reflect bids around 1200 and add a fresh ten-point spread. Sell at 1320 bid. The ask stop is 1420 + 10 + 1 = 1431 and ask target is 800 + 10 = 810. Risk distance is 111, gross reward 510. At 800/811 the target still misses. At 800/810 the 20 base or 19 adverse steps earn 100.60 or 95.00 after commission. The reflected gap instead stops at 1517 or 1520.

## Funding and paired days

Each USD 10000 account starts with a planned allowance of 25. The buy has 101 points to the stop and 520 to the objective. The spread is 10 and room clears 2R. No spread is charged twice. Reserve margin and half commission at activation. Post commission on entry and exit. The initial mark includes the prospective slipped exit and its fee.

| Long calculation in USD unless stated | Base | Adverse |
| --- | ---: | ---: |
| Ordinary loss per lot including slip and round trip | 101 + 2 + 7 = 110 | 101 + 5 + 10 = 116 |
| Lots after flooring to hundredths | 0.22 | 0.21 |
| Margin and reserved opening fee | 2443.76 + 0.77 | 2332.68 + 1.05 |
| Planned ordinary loss | 24.20 | 24.36 |
| Gross gap loss | 182 × 0.22 = 40.04 | 185 × 0.21 = 38.85 |
| Commission and carry | 1.54 + 0 | 2.10 + 0 |
| Net gap loss | **41.58** | **40.95** |

Both losses exceed the plan. Adverse costs reduce this particular loss because they reduce the quantity. In the held alternative a Wednesday triple debit and Thursday single debit total 2.64 base. The forced exit at 1048 leaves 9988.78. If the last usable quote is absent the position stays outstanding, equity is unknown and sealing fails.

[The common comparison](../../../src/forex_demo_lab/program23/pilot.py) rebuilds every mark, fee, gross posting, quantity and overnight debit from receipts, then checks each UTC close against the next pre-charge reference. It includes idle dates. [Expected daily equity](cells.csv) uses USD. Daily differences subtract the right account's change from the left account's change. At fixed initial capital USD 1 equals 1 basis point.

| Contrast | Wednesday | Thursday | Friday | Sum |
| --- | ---: | ---: | ---: | ---: |
| JEA-A minus CASH base | −41.58 | 0 | 0 | −41.58 |
| JEA-A minus C00 base | +31.45 | +2.52 | −2.22 | +31.75 |
| JEA-A minus CASH adverse | −40.95 | 0 | 0 | −40.95 |
| JEA-A minus C00 adverse | +30.55 | +3.30 | −1.87 | +31.98 |

### C00 bridge to the frozen reference

The S10 checker compares native openings, decisions, fractional stops, holdings and balances against committed 019B. CASH always abstains. All three C00 crossings reached an attempt, fill and exit under both costs. The common lane acts two deliveries later on the same opening prices after publication and delay. It rounds stop distances up, includes prospective exit costs in marks and uses an explicit liquidation window. All common entries and exits below are price offsets. Sizes are hundredths of a lot.

| UTC opening | Native → common order | Distance → grid | Base entry → exit, steps, net USD | Adverse entry → exit, steps, net USD |
| --- | --- | --- | --- | --- |
| Wed 05 short | 683 → 685 | 780/7 → 112 | 1058 → 1292, 20, −48.20 | 1055 → 1295, 19, −47.50 |
| Wed 12 buy | 704 → 706 | 1270/7 → 182 | 1252 → 1068, 13, −24.83 | 1255 → 1065, 12, −24.00 |
| Thu 00 short | 743 → 745 | 1340/7 → 192 | 898 → 892, 12, −0.30 | 895 → 895, 11, −1.43 |

The first two positions stop on 695 and 720. The third spans Thursday midnight and closes on 878. Native uses end of sample while common uses the scheduled clock. Base totals agree. The adverse third allowance is 9928.50 / 400 = 24.82125. Twelve steps cost 24.771428… at the fractional distance and 24.84 at the common distance. Eleven steps fit. Common fees fall by 0.10 and carry by 0.03. The resulting 9927.07 differs from native 9926.94 by exactly 0.13. The [S10 floating-point limitations](../s10/RECONCILIATION.md) still apply outside these witnesses.
