# P23-S22 · Sweep depth and the later breaker price

[Summary](README.md) · [Case map](coverage.csv) · [F6](../STRATEGIES.md#f6) · [S15 origin](../s15/CONTRACT.md#mayne-origin-and-gap-clock)

All events below are invented. Times are UTC. A price label is a number of EURUSD points above 1.10000, with one point equal to 0.00001. Every account begins with USD 10,000. Results use the S07–S09 execution, accounting and recovery conventions. They illustrate the frozen lab interpretation of the [Mayne B chapter](../../trader-mayne/strategies/B.md).

## Which number controls which decision?

The [shared rules](../../trader-mayne/RULES.md) and [B50 definition](../../trader-mayne/BENCHMARKS.md) determine the comparison. TM-B adds one filter to TM-B50. Both need the whole H4 block inside the proper open half of the range, the same first return and the same M15 failure and reversal. The [detector](../../../src/forex_demo_lab/program23/mayne_breaker.py) records both results before either account can impose a funding veto.

| Mark | Fixed when | Role |
| --- | --- | --- |
| R and T | H4 base confirmed before J, then first eligible H4 objective confirmed | Endpoints of the larger impulse |
| L and K | Both confirmed strictly before the M15 contact bucket starts | L must be penetrated in that bucket. The intervening pivot candle supplies K. |
| Y | S, the M15 contact candle, becomes final | Sweep depth for TM-B and protective reference for both |
| M | First later M15 closing break of K | Starts processing for each eligible account |
| K | Same frozen K throughout | Limit price, subject to executable-side contact |
| T | Same frozen T throughout | Final objective, translated to ask on sales |

For either direction calculate `(T − Y) / (T − R)` as an exact fraction. Reject zero width. For numerator n and positive denominator d, TM-B accepts `618d ≤ 1000n ≤ 786d`. There is no rounding of the thresholds. B50 omits only this last inequality. It retains the original half-range location test. The [ICT midpoint comparator](../s15/CONTRACT.md#exact-price-arithmetic) has a separate identifier and economics.

### Independent variations

The [chart tests](../../../tests/program23/test_s22_chart.py) change one observation at a time. With R 1000 and T 2000 the ordinary block is [1150,1380]. The depth of K 1460 itself would be 54%.

| Sweep Y | Depth | Later K | Result before funding |
| ---: | ---: | ---: | --- |
| 1290 | 71% | 1460 | Both propose 1460 |
| 1290 | 71% | 1470 | Changing only the M15 pivot high moves both limits to 1470 |
| 1214 | 78.6% | 1460 | Both pass at the inclusive deep boundary |
| 1213 | 78.7% | 1460 | B50 alone proceeds at 1460 |
| 1382 | 61.8% | 1460 | Numerically eligible, yet outside the original block |
| 1382 | 61.8% | 1460 | In a separate history with near edge 1382 the touch qualifies |

The reflected sale uses R 2000, T 1000 and a [1620,1850] block. Y 1710 gives the same 71% depth, with L 1600 and K 1540. For a non-integral threshold, R 1000 and T 2001 put 1214 just outside the band and 1215 inside. The tests also reject inexact floating-point input to the band comparison.

## From first return to order

1. Replay the [S15 H4 map](../../../src/forex_demo_lab/program23/mayne_map.py) independently in each account. Require the original rising or falling base, first crossing J and first valid T. A pre-confirmation return, exhausted objective, missed 48-hour visit deadline, scheduled closure or earlier entry cutoff retires the setup. The 48-hour clock is for the first visit. After contact use the branch clocks.
2. The M15 contact bucket must start at or after T's publication. Use the most recent intact K and preceding intact opposite L from the same 40-center search. For a buy require near edge < L < K < T. Reflect for a sale. Right neighbors must already be published before the bucket opens. Check raw quote visits including those from a candle awaiting finality. Earlier equality spends a reference. A first strict penetration of L can precede contact within S.
3. For a buy K must be bullish and the last bullish M15 candle before S. A later bullish predecessor, even one proved late, vetoes the choice. Never move K. Require S to open above L, stay below K, close below L and put its low Y inside the block. A wick with a closing recovery fails. Mirror colors, extremes and inequalities for sales. Preserve the failed candle for audit.
4. Classify depth at S publication. Follow the shared broad path even for a rejected TM-B. The first strictly qualifying close through K must arrive in the next four contiguous M15 candles. A wick or a close at K leaves the clock running. A fresh visit to Y, block failure or target visit before confirmation ends the opportunity. There is no M5 strength or gap requirement for B.
5. The earliest reservation needs a new quote with both clocks strictly more than two seconds after proof of M. Monitor bids from M's scheduled end. A pre-activation visit consumes the one attempt. A delayed proof cannot reuse the earlier return. A resting purchase then needs ask at or below K, a sale needs bid at or above K. Expire on the fourth following M15 end, subject to earlier common cutoffs. Deadline ties expire first.
6. Apply the [execution contract](../../trader-mayne/EXECUTION.md) at the sole activation. Require at least 2R from K to the executable objective. For B50 with Y 1191, K 1460 and T 2000 the 540 points of room exactly cover twice 270. At Y 1190 they fall short. The original location test and order affordability are separate decisions.

## One H4 origin and two clocks

The [first walkthrough](../../../tests/program23/breaker_tapes.py) reuses the S15 parent and one-second proofs. On 11 May 2000 the three accounts see the same 2,995 deliveries. The H4 origin has number 99. The key binds the common direction, H and J centers and original block identity. No common key combines balances.

| Delivery | UTC | Evidence and action |
| ---: | --- | --- |
| 2527 | 09:15:10 | First contact at bid 1370. K and L were frozen before 09:15. |
| 2541 | 09:30:01 | S closed at 1320 with Y 1290. Both depth decisions are known. No order yet. |
| — | 09:40:01 | D sees its first strong M5 break. Its confirming gap still needs the next candle. |
| 2557 | 09:45:01 | M15 close 1510 proves B's reversal. D independently finishes [1360,1480]. |
| 2558–2559 | 09:45:03 and 09:45:04 | Readiness equality waits. The next quote reserves separate orders. |
| 2560–2561 | 09:46:00 and 09:46:02 | 1460 / 1470 misses the purchase. 1450 / 1460 fills B and B50. |
| 2562–2563 | 09:47:00 and 09:47:04 | 1420 / 1430 misses D. 1410 / 1420 fills D. |
| 2564 | 09:48:00 | The target bid 2000 closes each account at its own full quantity. |

The common H4 contact feeds two different smaller pivots. Even when their prices coincide, the M15 center is 08:30 and the M5 center is 08:40. Unfilled B and B50 expire at 10:45. D expires at 10:15. Each limit gets only its own subsequent return.

| Policy and direction | Limit / stop / target | Base lots | Base net USD | Adverse lots | Adverse net USD |
| --- | --- | ---: | ---: | ---: | ---: |
| B and B50 buy | 1460 / 1289 / 2000 | 0.13 | 69.29 | 0.13 | 68.90 |
| D buy | 1420 / 1289 / 2000 | 0.17 | 97.41 | 0.17 | 96.90 |
| B and B50 sell | 1540 / 1721 / 1010 | 0.13 | 67.99 | 0.12 | 62.40 |
| D sell | 1580 / 1721 / 1010 | 0.16 | 90.08 | 0.16 | 89.60 |

The table combines the S15 D and S22 target checks. The [paired tests](../../../tests/program23/test_s22_pair.py) verify the base purchase and adverse sale directly across all three books. On the reflected path bid reaches the sale limits at 09:46:00 and 09:47:00 respectively. The earlier bid contact suffices for a sale.

### Where the paths separate

- Keep the shallowest returning bid at 1450 before T. Both M15 orders fill. D has a valid signal but never reaches an executable ask.
- Make the final pre-S quarter bullish by changing its last bid to 1440. This supersedes K. Only D qualifies, earning USD 97.41 on the designed target path.
- Put the third M5 low at 1360, exactly at the first candle's high. D loses the gap. B and B50 still receive the 1510 reversal close and earn USD 69.29 each.
- Visit the block before T is known. All three preserve the same rejected parent. Withhold the 09:45 proof on a path returning through both prices. All three record missed orders when proof arrives after the return. See the [origin tests](../../../tests/program23/test_s22_origins.py).

## The depth filter and later capacity

The [two-origin tape](../../../tests/program23/depth_tapes.py) produces two H4 breaks from synthetic quotes. Both [M15 accounts](../../../src/forex_demo_lab/program23/breaker.py) and the [S15 D account](../../../src/forex_demo_lab/program23/five_minute.py) use the same funding boundary and quote stream. No prior position is injected.

| UTC event | TM-B | TM-B50 | TM-D |
| --- | --- | --- | --- |
| Wed 10 May, 09:30:00.100, origin 87 | Reject Y 1213 at 787/1000 | Broad push qualifies | Use the M5 path |
| Wed, first reversal and return | Flat | Buy 0.09 at 1460, stop 1212, room 540 | Buy 0.11 at 1420 |
| Thu and Fri midnights | No carry | Base debits 0.81 then 0.27 | Base debits total 1.32 |
| Fri 12 May, origin 111 | R 1250, T 1960, Y 1410, depth 55/71 | Same raw signal at K 1580 | M5 signal at 1540 |
| Fri, reversal and return | Buy 0.13 at 1580, room 380 | Occupied by origin 87 | Occupied by origin 87 |
| Fri 09:48:00 and 09:48:01 | Second origin reaches 1960 | First reaches 2000 one second later | First reaches 2000 one second later |

| Net USD | B | B50 | D | B less B50 | B less D |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 48.49 | 46.89 | 61.71 | 1.60 | −13.22 |
| Adverse | 48.10 | 45.54 | 60.06 | 2.56 | −11.96 |

The first exclusion forgoes USD 46.89 at base costs and leaves the slot free for the later USD 48.49 trade. The complete daily B minus B50 amounts are 0, −21.69, −6.39, +29.68 under base assumptions and 0, −21.15, −5.58, +29.29 under adverse assumptions. Each sum agrees with the per-origin accounting. The two gains cannot be combined in either account.

[TM/V05](../../../tests/program23/test_s22_capacity.py) requires raw B signals to be a subset of B50. Removing the broad offer, moving its limit or changing the common funded terms at equal state fails the audit. Different exposure or a competing earlier-ranked opportunity can prevent the same fills. The [comparison](../../../src/forex_demo_lab/program23/breaker_review.py) checks the ordered H4 events and matches every origin, including rejections. It preserves both the original depth exclusion and subsequent capacity decisions. B minus B50 is the [registered question](../s01/questions.csv). B minus D is descriptive. Neither designed history tests trading performance.

## Execution and recovery

[Execution tests](../../../tests/program23/test_s22_execution.py) reconcile fees, protective levels, risk, financing and settlement.

- **X04.** A base purchase at 1460 reserves USD 23.40 at 0.13 lots. Margin is USD 1,448.98 and opening commission USD 0.455. At 2000 the gross gain of USD 70.20 less USD 0.91 total fees leaves USD 69.29.
- **X11.** A 1200 / 1210 gap fills both resting purchases at their limits. Immediate protection exits at 1198. B loses USD 34.97 and D loses USD 38.93. D has the larger size. Both losses exceed the ordinary stop estimates. A stop cannot guarantee a maximum loss.
- **X13.** A separate Wednesday trade has USD 10,004.03 marked before midnight. Financing is 0.13 × 3 × 3 = USD 1.17 once. The next executable stop at 1287 gives gross −22.49, commission 0.91 and net −24.57.
- A spread change with bid fixed at 1700 takes ask from 1710 to 1721. The original short protection triggers at that ask, with adverse slippage applied. A failed settlement retains the quantity and protective price with unknown equity.

[Replay](../../../src/forex_demo_lab/program23/breaker_replay.py) binds the panel, profile, policy, complete input stream, G0.1 and prior release. The [interruption tests](../../../tests/program23/test_s22_replay.py) reopen from the independently retained journal tip at S publication and immediately after the triple financing debit. An identical redelivery is inert. The original stop survives, the second B50 origin remains blocked and every receipt and final balance matches an uninterrupted run. A conflicting identity fails closed. A stale tip or changed input, policy or cost profile cannot resume that run.

## Reproduce the comparison

From the repository root on the reviewed Ubuntu runtime, inspect the two-origin accounts with exact USD fractions.

```bash
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from program23.depth_tapes import fixture
from forex_demo_lab.program23.breaker_review import compare

for profile in ("base", "adverse"):
    report = compare(*fixture(), profile)
    for m in report.matches:
        print(profile, m.origin.number, m.depth, m.raw, m.funded)
        for o in (m.b, m.b50, m.d):
            print(o.reason, o.net)
    print(report.b_minus_b50, sum(report.b_minus_b50))
PY
```

| Invented input | Deliveries | SHA-256 from S05 input_digest |
| --- | ---: | --- |
| Purchase with one-second proof | 2995 | `997f2e3a3f9c447d0b3d625f96038e24e899925bff7f95c6ea9bcabd69e9a6a5` |
| Purchase with 100 ms proof | 2995 | `38b151d827a652a403a704592f69e1c551d10195408ef101a6f719bbce5b1db6` |
| Reflected sale with 100 ms proof | 2995 | `6dfb811de8deb55df5888c71a1765b31b66aedc765d0aff4b5cb39bdaf931fac` |
| Purchase with Y 1213 | 2995 | `abe7cc60d1e783499fe0f3859b9ee875bb13c0dc22591306165265fdd3a31457` |
| Gap through protection | 2992 | `de5a802ca6023cfc3c85abde779ac53fdc2e5c12a8b5179393028010ceebb056` |
| Wednesday trade | 2992 | `13ff3014717a7cf6ff8c9dc08cd0f75050c806f3b08c54f7822ba45a7cd07bf7` |
| Two origins with overlapping commitments | 3106 | `c91d5a36f7cb616d182f50720103b243cd94453827ffcbeddda3817c88c9206c` |
