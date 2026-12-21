# S15 · From the first crossing close to the last eligible quote

[Results](README.md) · [Frozen questions](../s01/questions.csv) · [Case map](coverage.csv) · [Entry register](../STRATEGIES.md#f2)

## Scope and source control

Revision `P23-S15/invented/v1` uses `P23-G0.1`, the S14 release chain and the [S01 source digests](../s01/sources.sha256). The [verifier](verify.py) checks the original Mayne and ICT rules, execution, benchmarks, study, walkthroughs, verification cases and relevant strategy chapters, plus the ComLucro comparison chapters. S15 adds two candidates and one matched control. The registered direct price question is ICT-B minus ICT-B50-ICT. Each candidate retains its separate CASH and C00 questions for the common evaluation.

Use the [TM-D chapter](../../trader-mayne/strategies/D.md) with its [H4 rules](../../trader-mayne/RULES.md). Use the [ICT-B chapter](../../ict/strategies/B.md) with its [morning rules](../../ict/RULES.md) and the [B50-ICT definition](../../ict/BENCHMARKS.md). Only the canonical account ID `ICT-B50-ICT` is accepted here. Mayne's `TM-B50` changes a location filter and belongs to S22.

[Candidate](../../../src/forex_demo_lab/program23/five_minute.py) takes one validated panel, policy and cost profile. A delivery passes through the frozen S05–S06 chart. Each immutable receipt exposes chart events separately from S08 signals, selection, blocked origins, terms, fills, vetoes and account update. Independent S08 publication and transition checks run on the same delivery. A missing proof, ambiguous boundary, invalid input or unresolved settlement cannot produce a successful comparison. The [report](../../../src/forex_demo_lab/program23/five_review.py) reconstructs each funded UTC day and requires every attributed cash flow to reconcile. Prices below omit the common 110000-point offset.

## Mayne origin and gap clock

The [map](../../../src/forex_demo_lab/program23/mayne_map.py) observes H4 even while the account is occupied. A shared key binds direction, symbol, H and J and the selected block. The integer execution ID derives from the H4 slot and side. Freeze the visible 40-center search before J. An earlier wick across H can coexist with a structural break. A previous crossing close consumes H. Check the intact rising low R against the older low, J's opening side, clearance and the last opposite candle from R through J−1. Never step back to a better block. Reverse all comparisons for the sale.

Use the first confirmed target pivot on J through J+5. Its right neighbor can be J+6. Require departure to survive through publication, including raw returns during any delay. Reject contact with the range midpoint by the block. End the first-return search on a spent target, scheduled interruption, entry cutoff or 48 elapsed hours after publication, whichever comes first. A bid jumping beyond the entire zone can be recorded by the common map but cannot start D. Each key receives one first visit.

The [child](../../../src/forex_demo_lab/program23/mayne_shift.py) freezes the latest intact M5 K strictly before the contact bucket V. The bid must preserve K to contact. A crossing close on V disqualifies the entry. A wick or tied close preserves the search through V+6. The first crossing close M consumes the attempt. Its opening side must be valid. Use the immediately preceding ten bodies available at evaluation, including a predecessor published inside M. Require a positive median, directional body at least 1.5 times that median, body at least 60% of range and close in the outer quarter. Freeze Y through M−1. M and its immediate successor N must both hold strictly beyond Y. Loss of the block or contact with T ends uncommitted work.

| Invented Mayne buy in UTC | Evidence and decision |
| --- | --- |
| 10 May 2000, 20:00 | J starts. Prior low 850, H 1650, R 1000. Last down candle spans 1150–1380. J closes 1750. |
| 11 May, 04:00:01 | J's high 2000 qualifies as T after the right neighbor publishes. The block lies below 1500. |
| 09:15:10 | First in-zone bid 1370. V began at 09:15. K stays 1460. |
| 09:40:01 | M publishes with open 1330, close 1500, median 10, body 170 and range 210. Y is 1290. No order yet. |
| 09:45:01 | N publishes. P high 1360 and N low 1480 give midpoint 1420. A price delivered before this proof at the same stamp can spend the limit. |
| 09:45:03 and 09:45:04 | The tie at readiness leaves the order waiting. The next eligible quote reserves it. Expiry stays 10:15 exclusive. |
| 09:47:00 and 09:47:04 | Bid 1420 alone cannot fill the buy. Ask 1420 fills and protects at 1289. The sale mirror fills on bid 1580 at the earlier observation. |
| 09:48:00 | Bid reaches 2000. The reflected sale settles at ask 1010. Both exit in full. |

N low 1360 removes the gap. Low 1481 gives 1420.5 rounded down to 1420. The reflected interval 1519–1640 gives 1579.5 rounded up to 1580. A later gap cannot repair a failed N. The six following M5 buckets run from N's scheduled end. Delay consumes available time.

## ICT endpoint path

The [schedule](../../../src/forex_demo_lab/program23/ote.py) reuses the S12 prior-day plan and New York calendar. Calendar exclusions, neutral plans and late references remain in the event record. Only dates with a morning decision enter paired outcomes, including map rejections and days without a break. A visit to T after the reference can veto the attempt even before the plan publishes.

The [morning map](../../../src/forex_demo_lab/program23/ict_morning.py) uses the 06:00–08:30 New York interval. All three pivot bars must have been published strictly before 08:30. No fallback from an unmatched latest J. Check raw pre-open bids independently, including those from a bucket still awaiting proof. Equality at J or K differs from a strict breach. The last pre-open bid must lie strictly inside.

| Invented ICT buy on 6 June 2000, New York | Evidence and decision |
| --- | --- |
| Prior reference | Low 800, high 2000, close 1700. Use the upper-third direction and T 2000. |
| 08:30 | J 1220 and K 1320. Begin the independent first-crossing search. No raid or gap prerequisite. |
| 08:35–08:40 | U 1180 is the lowest bid from J's center through M−1. M must remain strictly above it, even before V. |
| 08:40–08:45 | M opens 1240, reaches V 1410 at 08:43 and closes 1390. Body 150 clears twice the median 40. The close is in the top quarter. |
| 08:45:01 | Proof fixes both levels. Check every bid strictly after the first V, including later bids inside M. A repeated V cannot reset a spent price. |
| 08:45:04 | First eligible activation quote after the two-second delay. Expiry stays 09:05 exclusive. |
| 08:47 | Extension to 1420 leaves V unchanged. The successor gap is diagnostic only. |
| 08:54 and 08:55 | Ask 1295 then 1267. Each eligible account fills at its own limit. |
| 09:10 | Both positions exit at 2000 on the target path. With no hit the clock example exits at the first eligible 16:00 quote. |

A first M ending exactly at 10:30 qualifies. The next bucket is late. Expire at the earlier of four following M5 bucket ends, 11:00 or an applicable earlier common cutoff. A delayed M proof cannot reinstate the opportunity. The tests place a first target one millisecond before, exactly at and one millisecond after expiry during the same proof delay. Only the first receives the target veto. Expiry wins the other two.

### Exact price arithmetic

With U and V fixed, calculate `(380V + 620U) / 1000` using rational arithmetic. Round down on a buy and up on a sale. Require a strictly interior result in the closed interval from 62% to 79% measured back from V. Reject rounding onto U or outside that band. Never clamp. The control uses `(U + V) / 2` with the same directional rounding and strict interior requirement. It has no OTE band.

| Side | U | V | Raw 62% | Limit | Midpoint | Stop | Objective |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Buy | 1180 | 1410 | 1267.4 | 1267 | 1295 | 1179 | 2000 |
| Sale | 1820 | 1590 | 1732.6 | 1733 | 1705 | 1831 | 1010 |

The independent integer oracle checks both rules in both directions for all 300 lengths from 1 to 300. For a 100→200 rise, ICT-B gives 138 and the control gives 150. CL-B uses 70.2% to get 129.8, then 129 plus the example eight-point buy spread. Bid 130 and ask 138 can fill ICT-B while CL-B waits. A 70% location in Mayne B still needs a separate K.

### Four independent fill outcomes

[Comparison](../../../src/forex_demo_lab/program23/five_review.py) requires identical input and ordered chart events, aligns the same morning key and subtracts midpoint daily changes from deep daily changes. The maximum observed executable retracement uses ask for buys and bid for sales from strictly after the first V through the last observation before expiry. It remains descriptive after a cancellation or fill. It never determines admission.

| Base buy path | ICT-B | B50-ICT | Difference USD |
| --- | --- | --- | ---: |
| Both trade, then T | +181.50 | +139.60 | +41.90 |
| Lowest ask 1280, depth 130/230 | Expired | +139.60 | −139.60 |
| Bid 1295 inside M after V, then V repeats | +181.50 | Spent inside M | +181.50 |
| Target reduced to 1500 | +56.50 | Room failed | +56.50 |
| Neither executable side reaches its price | Expired | Expired | 0.00 |

At T 1500 the deeper buy has 233 points of reward for 88 of distance. The midpoint has 205 for 116. Its separate 2R check fails. A chart that reaches neither price can still have recorded bid contact with the buy level. The sale mirror requires the bid itself.

## Timing comparisons and settlement

The [isolated comparisons](../../../tests/program23/test_s15_timing.py) supply upstream context at the simulator boundary for future strategies. On the aligned clock an earlier CL-C gap is complete by 08:55:01, the break ends at 09:00 and reservation is possible at 09:00:03.001. The 09:02 return can fill. On the separate TM-D and ICT-A example the same 09:00 break needs the 09:05:01 proof. Reservation occurs at 09:05:03.001. Ask 1480 fills the near edge at 09:07. Ask 1420 reaches the midpoint at 09:08. These are conditional timing checks. Full ICT-A and CL-C context remains in S20 and S21. With median 10 and a close in the outer quarter, a body of 16 over 20 passes Mayne alone. A body of 20 over 40 passes ICT alone.

All three S15 books start with USD 10000 and use one slot each. At activation freeze spread, reject spreads over 15 points, require gross room of at least twice the stop distance and apply S07 limits. The worked examples use ten points. Sale protection and objective include the frozen spread. No buy spread is added to these three limit prices. The executable side must reach the order. S08 protects on the fill event, then checks for an immediate exit. The first successful fill consumes the full reserved size. No partial exits or recovery stakes.

The ordinary allowance here is USD 25. With no binding smaller limit, size is the integer number of 0.01 lots given by `floor(2500 / (distance + stop slippage + round-trip commission))` capped at 100. Base uses 2 points and USD 7 per lot. Adverse uses 5 and USD 10. Example TM-D buy size is 17 steps under either profile. Base risk is 0.17 × 140 = USD 23.80. A jump to bid 1100 fills at 1420, stops at 1098 and loses USD 55.93 including USD 1.19 commission. The adverse ICT jump on the first fill loses USD 43.68 at 62% and USD 39.90 at 50%. A stop does not cap a gap loss.

## Recovery and limits

The [replay adapter](../../../src/forex_demo_lab/program23/five_replay.py) binds revision, panel, profile, policy, input sequence and initial state. The [tests](../../../tests/program23/test_s15_replay.py) restart after M before N for Mayne and on the 08:54 quote with ICT-B reserved and B50-ICT already held. They repeat that delivery and compare every receipt, final account and journal seal with the direct path. A stale tip, different tape, policy or cost cannot resume. Conflicting identity persists as a terminal fault.

The [Mayne fixture](../../../tests/program23/mayne_tapes.py) uses two invented trading weeks and 45 H4 bars before J, enough for the local 40-center test. The [ICT fixture](../../../tests/program23/ote_tapes.py) uses two consecutive sessions. Both fit the 4096-event ceiling. Neither supplies the full program warmup, historical coverage or an untouched validation period. The separate clocks and chosen outcomes prohibit any performance ranking. No broker, legacy strategy, capture, deployment or order route participates.
