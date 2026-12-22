# P23-S21 · Which return can fill?

[Summary](README.md) · [Case map](coverage.csv) · [Entry family F6](../STRATEGIES.md#f6) · [S14](../s14/CONTRACT.md) · [S20](../s20/CONTRACT.md)

All prices below are invented EURUSD points above 1.10000. One point is 0.00001. The lab uses integer prices, lots in 0.01 increments and exact USD fractions. Each account starts with USD 10,000. Net amounts include the executed spread, fees, applicable slippage and carry. The examples settle before any financing charge. A positive result on a designed path says nothing about future returns.

## The intervening candle

[ICT-F](../../ict/strategies/F.md) uses the [same daily reference and frozen morning pivots as ICT-A](../s20/CONTRACT.md). The [detector](../../../src/forex_demo_lab/program23/ict_breaker.py) specializes that chart at two points.

1. At the morning map, use the actual M5 pivot candle K after the intact pivot J and before its raid S. For a purchase the candle must close up, have positive range and lie wholly above J. Its high supplies K. For a sale require a down close entirely below J and use its low. An equal opposite edge, doji, wrong body, ambiguous pivot or missing intervening swing is fatal. Never borrow a neighbor. A full H4 block failure alone cannot qualify.
2. Preserve the first strict raid, the veto on any K touch in S and the extreme Y. In the next four M5 bars accept the first closing crossing M with an open on or inside K. Reaching Y again or spending T ends the attempt. Keep the strength measurement for comparison. F can proceed with a modest body and no gap. Stop the chart decision at M, even when the same proof releases its successor N. An earlier K visit inside M supplies no fill.

Track the level from the scheduled end of M. A visit through activation consumes the attempt, including a visit before the finality message. Wait for the first eligible new quote strictly more than two seconds after publication. Reserve once and permit fills only on subsequent quotes. Expiry wins ties at the earliest of the fourth following M5 close, 11:00 New York and the entry cutoff. Require at least 2R to T. Protect beyond Y. The entire position seeks T.

### A shared raid on 6 June 2000

[The S20 fixture](../../../tests/program23/raid_tapes.py) changes the 08:52 bid to 1310 before reflecting sale bids around 3000. Times here are New York. J is 1220, the intervening candle spans 1250–1320 and Y is 1180. The sale has J 1780, candle 1680–1750 and Y 1820.

| Delivery | Time | What the evidence permits |
| ---: | --- | --- |
| 553 | 08:45:01 | Proof of M. F can schedule its order. A needs N. |
| 554–555 | 08:45:03 and 08:45:04 | The readiness tie waits. The next quote reserves F. |
| 560–562 | 08:50:01 to 08:50:04 | N proves the gap for A. Its own wait and reservation follow. |
| 563 | 08:51 | Ask 1348 misses both purchases. Reflected bid 1662 fills only A's sale. |
| 564 | 08:52 | Ask 1320 fills both purchases. Reflected bid 1690 reaches F's sale. Limits receive no price improvement. |

| Direction | F entry / stop / final | F lots | A entry / lots | F net base / adverse | A net base / adverse | F less A base / adverse |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Buy | 1320 / 1179 / 2000 | 0.16 | 1340 / 0.14 | 107.68 / 107.20 | 91.42 / 91.00 | 16.26 / 16.20 |
| Sell | 1680 / 1831 / 1010 | 0.15 | 1660 / 0.13 | 99.45 / 99.00 | 83.59 / 83.20 | 15.86 / 15.80 |

The [paired review](../../../src/forex_demo_lab/program23/turn_review.py) joins every scheduled date, including abstentions. It checks the common morning, raid and M where both reach them. A wrong-body rejection can precede S. The separate accounts keep different sizes. Their daily USD differences reconcile to the opportunity totals. A and F change selection, timing and price together.

- Moving the 08:52 ask to 1330 fills only A at 1340. F expires.
- An 08:46 ask of 1320 can fill F before N completes. A later proposes 1310 and misses.
- A visit 500 ms after M ends, before proof, can leave both accounts flat. The [pair tests](../../../tests/program23/test_s21_pair.py) also preserve dates with no setup.

## A gap complete at the break

[CL-C](../../comlucro/strategies/C.md) is the lab's H1 and M5 synthesis. Its [detector](../../../src/forex_demo_lab/program23/cameron.py) uses the [ComLucro structure rules](../../comlucro/RULES.md) and S14 gap geometry on independent hourly impulses.

1. Require 201 H1 and 120 M5 bars before funding. Track the rolling 120-bar structure with two neighbors on each side. Arm on a newly confirmed trend and continuation break. Freeze the protected pivot P and the terminal pivot T. No H1 gap is required. A return to T during proof delay spends it. End at the earliest applicable context loss, replacement, target visit, eighth further H1 end, session break or entry cutoff.
2. Take only full M5 bars starting strictly after the parent was known. Select pivots proved strictly before that bar starts. For a buy J is the latest low, K the second of two descending highs. Reverse for a sale. An equal J touch is neutral. A strict pierce closing on J or outside consumes J. A new confirmed reference can still qualify. On the first strict pierce and reclaim t, reject two opposing sweeps, missing pullback, a prior closing break or a closing break on t.
3. Freeze J and K. Through the eighth subsequent M5 bar, reject a close back on or through J. Wicks may extend the extreme. The first close through K is c. Use the last actual occurrence of the adverse extreme U from t through c. Take consecutive directional triples from U's bar through c inclusive. A fresh newest gap must already exist. A spent newest gap, a gap only after c or no gap retires the key. There is no search for a surviving older gap or CL-B entry.
4. Take the exact midpoint and round toward the deeper edge, down for buys and up for sales. A one-point gap uses that edge. Watch the bid from c's end through activation. Apply the same strict processing delay, one attempt and fourth-bucket expiry. A buy adds the frozen activation spread. A sale keeps the bid limit and translates the protective stop and final objective to ask. The final distance must exceed 2R. Require two equal legal halves.

On the [12 May fixture](../../../tests/program23/cameron_tapes.py), H1 confirms at 08:00:00.100 UTC with P 850 and T 1450. At 09:10 J is 1008 and K 1110. The sweep trades at 1000 and closes at 1010. The following bar wicks below J but closes at 1100. The 09:20 bar closes at 1140, completing [1085,1095] by 09:25. The reflected sale uses 2400 minus each bid, with an independent ask. Its gap is [1305,1315].

| Delivery | UTC relative to 09:25 | Buy | Sale |
| ---: | --- | --- | --- |
| 2797 | +100 ms | Midpoint 1090 known | Midpoint 1310 known |
| 2798–2799 | +2100 and +2101 ms | Wait, then reserve 1100 | Wait, then reserve 1310 |
| 2800 | +2500 ms | Ask 1101 misses | Bid 1309 misses |
| 2801 | +3000 ms | At 1100 protect at 999 | At 1310 protect at 1411 |
| 2802 | +4000 ms | Half at 1302 | Half at 1108 |
| 2803 | +5000 ms | Remainder at 1450 | Remainder at 960 |

Both directions give 101 points of initial distance. With base costs the account reserves USD 24.20 for 0.22 lots. Two 0.11 exits earn gross USD 60.72 and cost USD 1.54 in fees. Under adverse costs it reserves USD 23.20 for 0.20 lots, with gross USD 55.20 and fees USD 2.00.

## The same 09:00 break

The [shared quotes](../../../tests/program23/turn_tapes.py) use a separate 12 May history. All times here are New York. CL-C, ICT-F and ICT-A see the same 3,387 deliveries in each run. Each has a fresh account. The common sweep has J 1220, K 1320 and U or Y 1180. The H1 objective is 1900. The prior daily objective is 2000.

| Evidence | CL-C | ICT-F | ICT-A |
| --- | --- | --- | --- |
| 09:00:01 proof, delivery 3189 | Gap [1300,1310] already complete, chart midpoint 1305 | K candle edge 1320 | M known, N still open |
| 09:00:04, delivery 3191 | Reserve at ask 1315 | Reserve at ask 1320 | No order |
| 09:02, bid / ask 1305 / 1315 | Fill 0.16 at 1315 | Fill 0.16 at 1320 | The low prevents a gap at N |
| 09:10, bid 2000 | Half at 1587 and half at 1900 | Full at 2000 | Flat |
| Net USD, base costs | 67.44 | 107.68 | 0.00 |

Changing **only** the 09:02 quote to 1340 / 1350 leaves the earlier orders waiting. N establishes [1310,1340] at 09:05:01. A reserves at 09:05:04 and fills at ask 1340 at 09:07. The earlier orders retire on the target visit. The same three net amounts become 0.00, 0.00 and 91.42. In a third path the low of M equals 1300. The later gap cannot rescue CL-C. A concurrent H1 context loss also vetoes c before the M5 decision.

The [TM-D check](../../../tests/program23/test_s21_mayne.py) supplies its own valid H4 approach and copies the shallower path's quotes from 08:45 onward. Both TM-D and A need N. Their three M5 bars match exactly. TM-D proposes the midpoint 1325 while A proposes the near edge 1340. This comparison concerns chart timing and prices only. TM-D has no ledger in the three-account table.

## Split sale protection

The [execution checks](../../../tests/program23/test_s21_split.py) use the [frozen quote rules](../../comlucro/EXECUTION.md). An activated spread of ten fixes 1411 ask throughout. At +2R the remaining risk still depends on that stop. The remaining margin halves. No break-even adjustment occurs. Changing the activation spread to twelve gives stop 1413 and exits 1104 and 962. Subsequent spreads affect trigger timing only.

| Invented sale path | Base cover and size | Adverse cover and size | Net USD base / adverse |
| --- | --- | --- | ---: |
| Normal first and final limits | 1108 and 960, 0.11 each | 1108 and 960, 0.10 each | 59.18 / 53.20 |
| First exit, then bid stays 1390 while ask widens from 1400 to 1411 | 1413 on 0.11 | 1416 on 0.10 | 9.35 / 7.60 |
| First exit, then ask jumps to 1620 | 1622 on 0.11 | 1625 on 0.10 | −13.64 / −13.30 |
| Entry jumps through protection at ask 1510 | 1512 on 0.22 | 1515 on 0.20 | −45.98 / −43.00 |

The last row exceeds planned risk. A stop cannot guarantee the exit price. At a favorable jump through both targets, the two separate limits each close half. A forced close covers only the outstanding amount. Without an executable settlement quote the simulator retains the liability, leaves equity unresolved and refuses a completed account.

## Publication and recovery

The [simulation cursor](../../../src/forex_demo_lab/program23/turn.py) reconciles the independent chart and execution publications on each event. It passes a new hourly veto to the existing simulator only for a waiting CL-C claim. A resting buy can survive a low bid if the ask remains above its limit, then lose the reservation at H1 proof. A previously filled buy processes the same bid as a stop. On the test path it exits at 847, losing USD 51.48 before the later proof.

The [restart journal](../../../src/forex_demo_lab/program23/turn_replay.py) binds policy, calendar, partition, profile, exact delivery stream and the S20 release. Reopen with an independently retained tip. [Interruption tests](../../../tests/program23/test_s21_replay.py) compare every receipt and final account against uninterrupted execution. Duplicate raid, reservation and half-exit deliveries are inert. After a restart the sale covers just 0.11 at 1622. Conflicting identities fault the run. A changed calendar, profile or tape and a stale journal tip fail recovery.

## Reproduce the comparison

Run from the repository root in the reviewed environment. This example uses the in-memory [account review](../../../src/forex_demo_lab/program23/turn_review.py).

```bash
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from program23.turn_tapes import fixture
from forex_demo_lab.program23.turn_review import compare, run

for early in (True, False):
    panel, study, tape = fixture(early=early)
    c = run(panel, tape, "CL-C", "base")
    pair = compare(study, tape, "base")
    for book in (c, pair.f, pair.a):
        last = book.outcomes[-1]
        print(early, book.policy, last.reason, last.net, book.state.cash)
PY
```

| Input | Deliveries | SHA-256 from S05 input_digest |
| --- | ---: | --- |
| ICT purchase, 08:52 bid 1310 | 688 | `5dc12acbb2a9eda4be239901c28068e4e849b4aed84bb25f968be8c7a2962cd8` |
| ICT sale reflected from that bid path | 688 | `e8a101e9b4be90bca08f7b88fd97136b5b08dd65f63b6e3c0de64efeed65f75c` |
| CL purchase | 3081 | `cd6953af474f24eb99598e2c149422dd12fadcb9b4cdf2f85f0059a75b89ba41` |
| CL sale | 3081 | `95736458301efa3217ff88eab03c4c5c1c01d76299d4b2e7beff2d87ab314310` |
| Shared early return | 3387 | `5973a84485661dc5cf422eb2d32a1a31df128c8a88c5d3df88234405cb0a7b07` |
| Shared shallower return | 3387 | `30b10406adb8bf25d65de891d6a19fe1dae987adc96c6d7e4954a93557393761` |
| Earlier gap reduced to equality | 3387 | `97990196f55c0870cbfcf90b90b2f76985fb494326a3ba20cbaeeebe7bfd1c75` |
