# ICT-D · Judas Swing on ordered quotes

[Sprint 19](README.md) · [Frozen interpretation](../../ict/strategies/D.md) · [ICT clocks](../../ict/CLOCKS.md) · [Execution rules](../../ict/EXECUTION.md) · [Assigned checks](coverage.csv)

The lab requires a break of **both** Asian boundaries, then a close through the first New York midnight bid. This is a strict, testable reading of the lesson. All quotes, proofs, account balances and fills below are invented. Prices omit a constant 110000 points. Dates exercise the pinned civil calendars.

## From prior close to midnight

[Register](../../../src/forex_demo_lab/program23/judas_path.py) reads only the admitted chart prefix. It uses the [S15 calendar](../../../src/forex_demo_lab/program23/ote.py) for date eligibility and the [S12 reference](../../../src/forex_demo_lab/program23/ict_plan.py) for direction and target. Each scheduled date keeps an outcome, including exclusions.

1. On a regular Tuesday through Friday, require the preceding New York weekday's complete 192 M5 bars from 00:00 to 16:00, excluding 16:00. A close strictly in the top third targets its high H. A close strictly in the bottom third targets its low L. The middle and the two dividing lines are neutral. The reference must be available before 19:00. Check whether the original target T has already traded from 16:00 onward, including any delay in publishing the reference.
2. Freeze exactly 20 consecutive M15 bars from 19:00 to midnight, excluding midnight. For the low a and high b require `0 < 4 × (b − a) ≤ H − L`. With H = 2000 and L = 800 a width of 300 qualifies. A width of 301 fails. Missing open buckets cannot borrow the last bid.
3. Set O once, from the first eligible bid at or after 00:00 New York in the first M5 bucket. Apply the declared source lag to its latest possible timestamp, inclusive. The invented default `opening_lag_ms=0` requires the exact instant. An explicit 1250 ms allowance accepts a first update at +1250 ms. An unsupported bound, absent coverage or a later first update leaves the opening unresolved. No historical tolerance has been qualified. An observed O on or outside either edge consumes the date even if the next bid is inside.
4. Quotes may arrive while the last quarter awaits proof. Keep the entire observed sequence. Both source and receipt of the first excursion must clear availability of O and of that bar. A crossing during the wait spends the opportunity. An uncertain ordering that could change admission stops the run.

## Breach order and midnight recovery

| Test | Purchase | Sale |
| --- | --- | --- |
| First strict breach | Above b | Below a |
| First later breach of the other side | Below a | Above b |
| Close of that second breach's M15 bar S | O < close < b | a < close < O |
| Every bid from S end through the delayed decision | O < bid < b | a < bid < O |
| Stop anchor | Actual low of S | Actual high of S |
| Daily objective | H | L |

Touching an edge exactly leaves the order undecided. Repeated excursions on the first side preserve the first witness. A wrong first breach ends the date. Both breaches may occur in one M15 bar when source identities establish their order, including two ordered updates with the same millisecond stamp.

**Hold the entire candle fixed.** The [chart tests](../../../tests/program23/test_s19_chart.py) put 1451 then 1260 into S, with opening 1380 and closing 1390. The purchase qualifies. Swap just those prints. The same open, high, low and close produce `wrong-first`. A candle summary cannot determine the decision.

**Hold the closing bid fixed.** With S closing at 1390, a first midnight bid of 1389 permits recovery. A midnight bid of 1390 fails. Later inside bids and S's own opening bid cannot replace O. A close of 1379 with O = 1380 has crossed back over 1300 but still fails. A later candle cannot repair S. The [account tests](../../../tests/program23/test_s19_accounts.py) take price back to O or to the far edge before proof, during the delay and at decision. A return one millisecond later never revives the claim.

## Worked decision

The [main tape](../../../tests/program23/judas_tapes.py) uses Tuesday 6 June 2000. Times are New York local. Delivery numbers include watermarks.

| Delivery | Time | Evidence available at this point |
| ---: | --- | --- |
| 278 | Monday 16:00:00.100 | Prior range [800, 2000], close 1700. Purchase direction with T = 2000 |
| 314 | Monday 19:00 | First bid 1300 of the Asian range |
| 374–375 | 00:00:00 and 00:00:01 | O = 1380, then proof of [1300, 1450] |
| 385 | 00:42 | 1451 breaks the high first |
| 422, 424, 426 | 03:00, 03:01, 03:14 | S opens at 1380, reaches 1260, last bid 1390 |
| 427–428 | 03:15:00 and 03:15:01 | 1390 belongs to the next quarter. Proof finalizes S and permits a claim |
| 429–430 | 03:15:03 and 03:15:04 | First quote ties the two-second delay. Next 1390/1400 can execute |
| 470 | 06:00 | Bid reaches 2000. Close at T |

[Candidate](../../../src/forex_demo_lab/program23/judas.py) sends a single market proposal to S08. The exclusive deadline is the earliest of the end of the next scheduled M15 bucket, 05:00 New York and the partition's last entry time. Publication cannot extend it. An update tied with expiry cannot change the reason for a still unpublished S. A receipt interval straddling the deadline leaves ordering unresolved.

For S ending at 04:45, publish 2002 ms before 05:00. The 04:59:59.999 quote clears processing by one millisecond. Publish 2001 ms before 05:00 instead and that quote ties processing. The next quote at 05:00 is too late. A proof first received at 05:00 also fails. [Timing checks](../../../tests/program23/test_s19_timing.py) include an earlier partition cutoff and an unchanged prefix through entry when a later target becomes a gap loss.

## Accounting and recovery

[Review](../../../src/forex_demo_lab/program23/judas_review.py) reconciles every decision and fill to an independent USD 10000 account, including flat days and the S11 UTC day ledger. The sale mirrors bids around 1500 with ten points of spread. Its chart target of 1000 becomes an executable ask of 1010. The already breached Asian boundary cannot supply T.

| Profile | Purchase entry / stop / T | Sale entry / stop / T | Lots | Planned loss USD | Fees USD | Net at T USD |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Base | 1402 / 1259 / 2000 | 1608 / 1751 / 1010 | 0.16 | 24.32 | 1.12 | +94.56 |
| Adverse | 1405 / 1259 / 2000 | 1605 / 1751 / 1010 | 0.15 | 24.15 | 1.50 | +87.75 |

Base gross room is 598 / 143. Moving the daily target to 1688 leaves exactly 286 points of reward and passes 2R. At 1687 the account declines. Spread rejection also spends the decision. Protection attaches on the entry delivery. A bid gap to 1200 exits the purchase at 1198 under base costs for a loss of USD 33.76, beyond the planned USD 24.32. The adverse loss is USD 33.00 at the smaller size. An unchanged bid with a wider ask can stop the sale.

Stops and targets take priority over the New York 16:00 exit. A surviving base purchase at 1500/1510 exits at 1498 for +14.24. Both source and receipt must qualify before 16:15. Missing the window leaves the position unresolved with no final valuation.

[Replay](../../../src/forex_demo_lab/program23/judas_replay.py) binds the policy, calendar, opening tolerance, profile, input sequence and S18 release to the S09 journal. [Restart checks](../../../tests/program23/test_s19_replay.py) interrupt after O before range proof, after the first breach, inside S after the second breach, while waiting for entry and with a protected sale. Duplicate delivery creates no further claim. Receipts, checkpoint digests, final balances and seals match an uninterrupted calculation. Conflicting identities, a stale tip and changed inputs cannot silently continue a run.

## Disagreement with TM-E

The [comparison fixture](../../../tests/program23/judas_london_tapes.py) gives TM-E its 20 regular London weekdays of history and starts both funded accounts at the same New York weekly opening. S05's bounded tapes use separate local ordinals. After adjusting only those ordinal offsets, `contrast` requires every funded event to agree, including bid, ask, source and receipt bounds, finality and duplicates. It checks the common calendar, funding time, partition, gap policy and known time. Only a pre-funding London prefix is allowed. [Comparison tests](../../../tests/program23/test_s19_contrast.py) reject mismatched prices, timestamps and cutoffs.

On 6 June both ranges happen to be [1300, 1600]. New York uses 19:00–00:00 and O = 1310. London uses 00:00–07:00 and its preceding close of 1550. Both favor a purchase. ICT-D aims for the prior New York high of 2000. TM-E aims for the London range high of 1600. Swap only the two bid/ask pairs at 07:16 and 07:46 London.

| London time | High first | Low first |
| --- | --- | --- |
| 07:16 | 1601 satisfies ICT-D's first condition and spends TM-E's target | 1290 invalidates ICT-D and starts the TM-E failure |
| 07:30 then 07:45 | 1330 then 1340 cannot restore TM-E | 1330 reclaims the range, then 1340 confirms the turn |
| 07:45:04 | Both flat | TM-E enters at 1352 with stop 1289 and target 1600 |
| 07:46 | 1290 completes ICT-D's breach sequence | 1601 exits TM-E at 1600. ICT-D remains retired |
| 08:00 then 08:00:04 | 1330 clears O. ICT-D buys at 1342 with stop 1289 | Both flat |
| 09:00 | ICT-D exits at 2000 | Both flat |

Each row below represents two independent accounts. Differences use ICT-D minus TM-E. The first two UTC day changes are zero for all four scenarios. The last change reconciles to the difference in net fills.

| Tuesday and profile | First side | Account entering | Entry / stop / objective | Lots | Net difference USD |
| --- | --- | --- | --- | ---: | ---: |
| 6 June 2000, base purchase | High | ICT-D | 1342 / 1289 / 2000 | 0.40 | +260.40 |
| 6 June 2000, base purchase | Low | TM-E | 1352 / 1289 / 1600 | 0.34 | −81.94 |
| 13 March 2012, adverse sale | Low | ICT-D | 1665 / 1721 / 1010 | 0.35 | +225.75 |
| 13 March 2012, adverse sale | High | TM-E | 1655 / 1721 / 1410 | 0.30 | −70.50 |

The mirrored sale uses a week when the US and UK daylight changes differ. London 07:16 maps to New York 03:16 in March and 02:16 in June. Each policy retains its own local clock. The examples establish two possible disagreements. They give no estimate of frequency or relative performance and add no formal test to the [evaluation plan](../EVALUATION.md).

## Reproduce the comparison

From the repository root, print both orderings with the base profile. The program reads only invented inputs.

```bash
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from program23.judas_london_tapes import fixture
from forex_demo_lab.program23.judas_review import contrast
for high_first in (True, False):
    result = contrast(*fixture(high_first=high_first), "base")
    day = result.matches[-1]
    print(day.day, day.funded, day.judas.reason, day.london.reason,
          f"{float(day.contribution):+.2f}")
PY
```

The S05 `input_digest` values below cover the complete delivered sequences before any duplicate handling.

| Input | Deliveries | Digest |
| --- | ---: | --- |
| Main purchase | 602 | `7b2c24cf97e2d1360fa64cbb6308a11ba516b45a5a672155a3e33e742cec3545` |
| Main sale | 602 | `a22f071a93aa71841fbf2c35038e354a2306ad542dec07ee8c27b1e1471f3c1f` |
| June high first, ICT-D | 607 | `b606cb14044035b0ebdee9ed912ad80807ee36556fcb0ffcfbd98dbaf13750ae` |
| June high first, TM-E | 2450 | `7121705205be72aebd6457718d60dc9981a9342664833e05ff8550ce116b84a1` |
| June low first, ICT-D | 607 | `6296f6f63de02f700fb0f4ed911fbd31c4b539f1f3e288986b2e0337947b1f4c` |
| June low first, TM-E | 2450 | `8d58fb4c650de99616b5b2952493eb9679986feaa80dfa75578c78e6a8f33b25` |
