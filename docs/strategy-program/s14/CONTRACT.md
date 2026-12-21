# ComLucro chart decisions and split settlement

[Sprint record](README.md) · [Acceptance map](coverage.csv) · [Release checker](verify.py) · [Priority](../s02/PRIORITY.md) · [Account definitions](../s02/DEFINITIONS.md)

## Scope and identity

P23-S14/invented/v1 adds P23-G0.1/CL-A and P23-G0.1/CL-B on the synthetic engine accepted at [G2](../s11/G2.md). The preceding revision is `126992437fa544874eb752eef5ea9958d10385ba`. The checker validates [A](../../comlucro/strategies/A.md), [B](../../comlucro/strategies/B.md), [rules](../../comlucro/RULES.md), [execution](../../comlucro/EXECUTION.md), [verification](../../comlucro/VERIFICATION.md), [benchmarks](../../comlucro/BENCHMARKS.md) and [study](../../comlucro/STUDY.md) against the [S01 inventory](../s01/sources.sha256). CL-C belongs to S21.

This sprint asks whether the two policies agree on every H4 opportunity and choose at most one branch before inspecting the account. CL-A and CL-B enter different populations. Even identical targets cannot isolate the effect of entry price. The [registered questions](../s01/questions.csv) against CASH and C00 remain separate.

The [worked tape](../../../tests/program23/cl_tapes.py) supplies 3,064 observations and finality messages on each ordinary long example. It uses six invented weeks beginning in May 2000, UTC bid bars and synchronized asks. The first 150 full H4 bars and 2,492 M15 bars are available as warm-up history. Funding starts Monday 20:00 UTC in the final week. Every account starts at USD 10,000 with no prior exposure. The five funded UTC dates include the quiet days. Price offsets below are relative to 110000 points on the synthetic EURUSD grid, one point equal to 0.00001.

- CL-A long input digest `4282e9f0fac624a4344cec1b7e6d6604c4aacfba3dbfa89fb682bfa77301aac1`
- CL-B long input digest `7de5c244c8f3ccdb924ad1f8ac45c22dd7a35d8ab6f04c9e10dffeeb352a9588`
- Both have H4 origin `ad3f4cd145e557e8a5b186d65dc386d7fa998e5cf48fa20ff66c1be6ed9cc17e`

A full tape digest binds recovery. It is unavailable to decisions. The origin hashes the chart definition, instrument, grid, direction and two pivot times. Each book separately replays the same complete input for a comparison. Counterfactual edits to later quotes change the input digest while preserving the earlier H4 identity.

## Shared H4 and M15 chronology

The [context implementation](../../../src/forex_demo_lab/program23/cl_context.py) uses the S06 rolling 120-bar trend and strict five-bar pivots. Use contiguous full bars for each local pattern. Retain confirmed higher-timeframe context across scheduled closures. A late proof can reveal damage to a level without making a newly confirmed swing available earlier.

| Time or observation | Visible information | Consequence |
| --- | --- | --- |
| H4 bars 2, 5, 8 and 12 on the hand chart | Rising lows 790 and 850 alternate with highs 1190 and 1450. Bar 10 closes at 1240. | Establish the structural close above 1190. P is 850 and the fixed objective T is 1450. |
| Thursday 08:00:00.100 UTC, delivery 2754 | The second right neighbor of 1450 publishes. The newest bullish parent gap from bars 9–11 is [970,1050]. | Arm once. Both branches require this same untouched H4 gap. |
| 09:00:10, delivery 2763 | First return to the gap in the 09:00 quarter, at bid 1000 | Freeze the prior descending highs 1180 and K 1110, and the prior low J 1060. |
| 09:15:00.100 | Contact bar t closed at 1065 after trading below J | Record the sweep. A and B can also qualify without a sweep. No entry on t. |
| 09:30:00.100 | Second bar closed at 1100 | No closing break of K yet. |
| 09:45:00.100, delivery 2777 | Third bar c closed at 1140 through K | Freeze U, V, gaps, branch and any chart rejection. |
| 09:45:02.100 then .101 | The two-second processing threshold, then the first strictly later eligible quote | Only the latter can activate. Freeze spread and size once. |
| 09:45:03, :04, :05 | Three later quotes | Entry with protection, half at 2R, remainder at the frozen final objective. |

The latest H4 gap wins before freshness is checked. A spent or out-of-range latest gap exhausts the impulse. A touch while waiting for publication, contact in a quarter already underway, a complete jump over the zone or a failed first visit precludes another attempt. Check prior K integrity through t and J integrity up to t. Wicks and equal closes cannot break K. A crossing on t retires the watch. The first later crossing from t+1 through t+8 is eligible, subject to the parent, calendar and partition cutoffs.

The [detector](../../../src/forex_demo_lab/program23/comlucro.py) receives only chart evidence and the declared schedule. A parent loss or replacement takes effect before a child decision released on the same proof. A new parent cannot claim an already begun child. H4 invalidation still cancels an unfilled resting order. The M15 close-through rule ends at activation. A valid crossing of an effective limit on an earlier quote must settle, even when a later proof removes the parent. Filled positions keep their frozen protection.

## One branch or neither

The [leg calculation](../../../src/forex_demo_lab/program23/cl_leg.py) reconciles the ordered bids to bar evidence. Select the last occurrence of the adverse extreme U from t through c and compute V from that bar through c. Count every directional three-bar gap wholly inside that leg, including a gap completed on c or spent before c. No later bar can change the result.

| Evidence at c | Test applied | Recorded decision before account filters |
| --- | --- | --- |
| One or more directional gaps | Newest gap is fresh and has a valid, unspent opposing block | CL-A |
| A gap exists but fails freshness, position, departure or block selection | Retain the failed CL-A checks, including simultaneous failures | Neither |
| Zero directional gaps | Ordered extremes, positive distance, valid rounded price and no earlier return after V | CL-B |
| Zero gaps with unusable V, spent entry or invalid band | Retain the failed CL-B checks | Neither |
| Earlier parent or child failure | Retain the first terminal reason and available context | Neither |

A missing or corrupt observation prevents admission of the comparison. A known rejected opportunity contributes zero on the common denominator.

**CL-A.** The third low 1095 exceeds the first high 1085 after a bullish middle candle. The associated opposite candle is t, with range [1000,1085]. Search backward from the candle immediately preceding the gap's middle candle to U, skipping dojis. Require the whole block on the intended side of the gap, the middle close beyond it and no return from the third candle through c. Never substitute an older block or switch to B.

**CL-B.** The third low 1070 leaves no directional gap. U is 1000 and V is 1200. Require the first V strictly after the last U. Reject any revisit of the rounded chart level after that V, including inside c. A leg of one or two bars retains its length flag. It can qualify. Measure 70.2% back from V toward U with exact fractions. For a buy, 1200 − 0.702 × 200 = 1059.6 rounds down to 1059 inside [1042.8,1076.4]. The reflected sale rounds 1340.4 up to 1341 inside [1323.6,1357.2]. Reject a zero range, rounding outside the band or a price at U. Unknown ordering cannot be inferred from OHLC alone.

**One-point boundary.** Keep the same H4 key and modify only the third low on the B tape. At 1085 equality leaves zero gaps. At 1086 a one-point gap selects A. Both accounts retain identical chart decisions on each input. Neither a spread rejection nor insufficient size can send a decision to the other policy.

## Three keys on one tape

The [combined test](../../../tests/program23/test_s14_stream.py) runs both independent books through 3,986 deliveries over eight invented weeks with 19 aligned funded UTC dates. Input digest `09071f04069d7cd9f92b0ad0f1e89a5efb68541ef9d192fa72cf71a7e65ea2d1`.

| Local H4 key | Directional gaps | Chart decision | CL-A account | CL-B account |
| --- | ---: | --- | --- | --- |
| 176 | 1 | CL-A | Spread 16 exceeds cap 15 | Ineligible |
| 207 | 0 | CL-B | Ineligible | 0.30 lot filled and closed in equal halves |
| 238 | 1 | Neither | No valid opposing block | Gap prevents B |

Every key appears once. The shared counts are 1, 1 and 1 before admission. The A account remains at USD 10,000. B posts USD 78.15 gross less USD 2.10 fees on one date. The [ledger](../../../src/forex_demo_lab/program23/cl_ledger.py) verifies chart and clock equality, records exact touches versus crossings, separates unfilled reasons and reconciles per-key totals to exact daily equity. An unmatched date, altered event, missing receipt or inconsistent final state withholds the result.

## Execution and equal exits

Use a later passive quote, source and receipt strictly after readiness. Watch the bid level from c's end through activation, including proof delay. Buy limit is the chart price plus the frozen spread. Short stop and both short targets settle on ask. The stop is one point outside U on the chart, plus the frozen spread on a sale. The first exit is exactly twice the initial gross distance from entry. The final objective must be strictly farther. Reject equality. Expire unfilled work at the earliest of four following M15 bars, eight following H4 bars, a session break or the partition cap. The deadline wins a tie.

| Worked trade, ten-point spread | Bid level | Limit | Stop | Distance | First exit | Final exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A buy | 1085 | 1095 | 999 | 96 | 1287 | 1450 |
| A sell | 1315 | 1315 | 1411 | 96 | 1123 | 960 |
| B buy | 1059 | 1069 | 999 | 70 | 1209 | 1450 |
| B sell | 1341 | 1341 | 1411 | 70 | 1201 | 960 |

The accounts use S07 sizing and S08 fills. The ordinary risk allowance is USD 25. One point is USD 1 per lot here. Base stop slippage is two points and commission is USD 7 per lot round trip. Adverse uses five and USD 10. Floor to 0.01-lot steps and then to an even count. Each exit pays its own proportional fee. Leave the remainder protected at the original stop. The normal examples close before rollover.

| Policy and costs, either direction | Lots | Each half | Planned risk | Gross | Fees | Net USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CL-A base | 0.22 | 0.11 | 23.10 | 60.17 | 1.54 | 58.63 |
| CL-A adverse | 0.22 | 0.11 | 24.42 | 60.17 | 2.20 | 57.97 |
| CL-B base | 0.30 | 0.15 | 23.70 | 78.15 | 2.10 | 76.05 |
| CL-B adverse | 0.28 | 0.14 | 23.80 | 72.94 | 2.80 | 70.14 |

For A base, 25 ÷ (96 + 2 + 7) supports 0.23 lots before the equal split and 0.22 after. Gross is (192 + 355) × 0.11. For B base the same budget supports 0.31 before the split and 0.30 after. Gross is (140 + 381) × 0.15. A one-step allowance is insufficient. No order is enlarged to meet a minimum.

### Adversarial checks

- Entry 1096 and stop 919 put 2R exactly at 1450. The account stays flat. Entry 1097 and stop 921 put the first exit at 1449 and preserve one point of room.
- An overshoot settles each half at its own level. With the first half already paid, a subsequent normal stop leaves A base at +8.80 and B base at +8.10. Carrying only the 0.11 A remainder through Thursday midnight costs 0.33, leaving +58.30 when the target fills.
- With a working A limit, bid 900 and ask 960 fill the full order at 1095 and immediately stop it at 898 after slippage. The loss is USD 44.88 against USD 23.10 of planned risk. The stop cannot guarantee a loss ceiling.
- A delayed proof can release c and a later adverse M15 close together. With U 850, V 1200 and rounded B price 954, a 965 close breaches the H4 far edge 970 without touching the entry. Preserve the original B classification and cancel before claim. Releasing the same close separately before activation also leaves zero exposure.
- An earlier H4 proof and child proof can arrive together. The [priority tests](../../../tests/program23/test_s14_priority.py) check parent vetoes and the opposite ordering where an effective fill preceded the proof.

## Recovery and limits

The [S09 adapter](../../../src/forex_demo_lab/program23/cl_replay.py) binds the full fixture, plan, policy, costs and release revision. Reconstruct with the externally retained journal tip and original events. Compare each result byte for byte, including transition fingerprints on the first profit even if the ticket appears unchanged. The [recovery tests](../../../tests/program23/test_s14_replay.py) deliberately redeliver the boundary observation on restart. Both 3,065-delivery runs match uninterrupted journals with one inert duplicate. A changed suffix, cost, policy or stale tip is rejected. Conflicting identity remains a terminal fault.

| Base recovery case | Prefix deliveries | Uninterrupted and recovered seal |
| --- | ---: | --- |
| A long after first profit, then stop at 997 | 2781 | `338792ef71269e2dfbd188b599ebd4c0612ea934991875c07ea25b4eda9a019a` |
| B sale after reservation, then both targets | 2779 | `c2844d7c0be753020e1731c5951c338576108a4305b0125b2409b4ed2f41affc` |

These fixtures qualify only the H4/M15 software paths. They supply neither the M5 evidence needed by CL-C nor a common study history for the full program. There is no estimate of queue priority, market liquidity, observed latency or strategy performance. The [historical eligibility review](../s03/README.md) remains in force.
