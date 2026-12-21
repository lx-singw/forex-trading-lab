# S16 · One recovery, four independent decisions

[Results](README.md) · [Strategy cards](../STRATEGIES.md#f3) · [Case map](coverage.csv) · [Comparison questions](../s01/questions.csv)

## Evidence and identity

The revision is `P23-S16/invented/v1` under `P23-G0.1`. The [verifier](verify.py) checks the S15 manifest and its predecessors, then the [S01 source digests](../s01/sources.sha256) for the Inter Equity rules, A/B/C chapters, execution, comparison, study, walkthrough and verification catalogue. The signal definitions are the lab's fixed interpretations of [Marco's material](../../inter-equity/RULES.md). The numerical conventions belong to the experiment.

[IE-S](../../inter-equity/BENCHMARKS.md) is the simple sweep control. [IE-A](../../inter-equity/strategies/A.md) adds participation, [IE-B](../../inter-equity/strategies/B.md) adds a defense and [IE-C](../../inter-equity/strategies/C.md) uses A's participation with a deeper entry requirement. Each policy has its own simulated USD 10000 account, one slot and the original S07 funding rules. No portfolio sums their returns.

The [generator](../../../tests/program23/ie_tapes.py) builds UTC observations on a five-week synthetic calendar. Each price below omits the common 110000-point offset. The mirrored bid is 2600 minus the original offset. Add spread to the new bid for ask. Before the Wednesday 31 May 2000 04:00 funding boundary the full fixture publishes 128 H4 bars, 531 H1 bars and 2124 M15 bars. This supplies the local 120 H4 and 201 H1 allowances. The compact timing and restart probes publish 41 H4, 171 H1 and 684 M15 bars. They exercise the 40-center search on a shorter history. Neither fixture supplies the common historical study period.

| Input | Deliveries | S05 input digest |
| --- | ---: | --- |
| Full buy | 2521 | `c8af820381c7d5a7253019ea8b4b5ac47f3416ab878b11387ca2f5a6b25c59d7` |
| Two recoveries | 2610 | `0481fcf718867342e7bef37f7f1b507bf09631cf5c672e8ae0c65c69c4f42a45` |
| Compact buy | 1078 | `797263c4ccb5ff7853e81612ad0592db7e13b3974c2a9e62095d359ccc21c791` |

Every account independently rebuilds the same [register](../../../src/forex_demo_lab/program23/ie_path.py). Its origin key binds the chart definition, revision, symbol, O interval, direction and both prior pivot identities. The H4 slot plus one supplies the positive execution ID within the single-symbol panel. Record rejected parents as well as eligible ones. A quote cannot gain a new qualification from the proof it precedes. In S05 a quote and its watermark are distinct ordered deliveries, even at the same millisecond. The tests put the quote first when reproducing a proof arriving with a breach.

## Shared recovery

The [H4 map](../../../src/forex_demo_lab/program23/ie_outer.py) reconciles all 16 quarter-hours with O, including OHLC, tick counts, extrema identities and final proof. Missing required evidence is an input failure. A planned closure or insufficient time to supply 24 subsequent whole quarters excludes the origin prospectively. Prices in partial sessions can spend a level even where no full H4 exists.

Freeze H4 pivot centers in the last 40 eligible bars before O. Use two fully confirmed neighbors per side and retain earlier neighbors when needed. Exclude ties and dual extremes. A late publication cannot extend the lookback. From the center end onward equality spends the old extreme. Among surviving lows and highs on opposite sides of the prior bid, take the nearest on each side. S06 checks the publication cutoff and the scheduled gaps. A late visit can disqualify the pair. A farther objective cannot replace one that later fails the room check.

For the worked buy, E is 1060 and T is 1600. O opens 1140, reaches high 1170 and low Y 1000, then closes 1140. Require an open and close strictly inside, a strict excursion through E and no touch of T. Mirror the sale. From O's end a bid reaching Y or T retires all unfilled plans, including during the proof delay. A filled position retains its own executable protection.

For C, the ninth, tenth and eleventh quarters are P, Q and N. Q alone sets Y. P's low Z 1040 satisfies 1000 < 1040 ≤ 1060. N's low 1055 separates price from the block. Q may be child 2 through 15. A second child printing Y, missing neighbor, wrong location or contact by N defeats the block. Several prints of Y inside Q count as one child. From N's start watch every bid for a return, including before O becomes available. Failure of the block alone leaves S, A and B unchanged.

## First breach and defense

The [M15 turn](../../../src/forex_demo_lab/program23/ie_turn.py) uses the first whole quarter available after O publishes. Boundary publication can admit a quarter only when its first observation follows the proof. The first strict pivot K and first subsequent opposite pivot L each need one usable neighbor per side. Their centers can be adjacent. Freeze each once. A buy requires E < L < K < T. Reject a bad first pair, a prior penetration of L or a closing break through K by the L confirmation candle. This applies even to S.

| UTC on 31 May | Full buy evidence | Earliest consequence |
| --- | --- | --- |
| 08:00:01 | O and all children are final, delivery 2204 | First usable M15 starts 08:15. The parent expires at 14:00. |
| 09:00:01 | K 1180, delivery 2224 | The 08:30 center now has its right neighbor. |
| 09:30:01 | L 1100, delivery 2234 | The 09:00 center is known. S may wait for the first strict breach. |
| 09:45:01 | I closes 1186, delivery 2239 | A qualifies for the same breach. C also needs its block. |
| 10:15:01 | F low 1112 and close 1184, delivery 2249 | B qualifies. The eligible defense band is [1100,1120]. |
| 10:16:00 | Bid equals 1100 | No trigger. An ask-only penetration cannot trigger a sale. |
| 10:16:01 | U at 1099, delivery 2251 | S, A and B claim their own free slots. C continues watching. |
| 10:16:03 | Bid 1097 | Exactly two seconds is still too early. |
| 10:16:04 | Bid/ask 1096/1106, delivery 2253 | Base S, A and B buy 1108 and protect immediately at 999. |
| 10:20:00 | W at 1040, delivery 2254 | C starts its own processing delay. |
| 10:20:03 | Bid/ask 1036/1046, delivery 2255 | Base C buys 1048, 60 points better and 239 seconds later. |
| 10:25:00 | Bid 1600, delivery 2256 | Every filled account settles at its original objective. |

I can use a quarter already underway when L became known, provided it starts no earlier than the end of L's confirming quarter and publishes later. A wick beyond K is insufficient. A first U before the closing proof can trigger S only. An early U, later price recovery and strong close never restore A.

B needs a separate whole F starting with I already known. If proof is exactly on that boundary, require it before F's first observed quote. Use `floor(abs(K − L) / 4)` with a one-point minimum for eligibility. An 80-point distance admits the closed interval [1100,1120]. Low 1121 fails. A 79-point distance gives width 19. Three points give zero, so B cannot qualify. F must close strictly beyond K. Preserve the first qualifying defense and later reactions without enlarging the stake or extending the deadline. A defense first proved after U cannot change the earlier attempt.

## Deeper contact and no retries

A, B and S must remain strictly through L on every bid from U until the delayed decision. A return to L one second later cancels the attempt. A second breach at three seconds has no effect. The first eligible decision with spread 16 consumes the opportunity even if a tighter quote follows immediately.

C requires A's evidence through U and a fresh block. C needs no F. First touch W can coincide with U on a jump to 1038. A jump reaching Y 1000 invalidates all flat plans. A return across L can cancel A while C survives. A return to K 1180 before W retires C. Once W occurs, even a one-point escape to 1041 spends the attempt. The bid must remain inside the safe part of the block. The paid ask plus slippage can be above Z.

Apply the first applicable cutoff. A trigger must leave a decision strictly before its source time plus 900 seconds. For C, both W and entry must also precede U's source time plus 3600 seconds. Never extend O's six-hour deadline, even if the first complete child was delayed. If the next observation crosses both deadlines, preserve the earlier reason. U at 12:59 expires at 13:59 even when the next observation arrives at 14:00. On a tie the parent expiry is recorded. Ambiguous timing that can change the outcome halts the run.

The [ordering tests](../../../tests/program23/test_s16_path.py) also hold the quarter's open, high, low, close, spread and quote count fixed. Reaching T first spends the objective, leaving IE-A flat. Reaching U first permits entry and subsequent target settlement. The two paths differ by USD 101.85. OHLC cannot identify which occurred.

## From quote to cash

The [candidate](../../../src/forex_demo_lab/program23/inter_equity.py) feeds S08 only the current raw triggers. Earlier publication wins among simultaneous proposals, then earlier origin and the frozen tie rule. An occupied slot, risk rejection or lost decision consumes that key. There is no same-event replacement. The simulator resolves the existing obligation before a later publication can affect it. Both source and receipt must be strictly past readiness. Protection applies on the fill quote. No new trigger or expired parent can change it.

With ten-point spread, the long enters at ask plus slippage, stops one point below Y and aims at T. A sale enters at bid minus slippage. Add the decision spread once to the short chart stop and objective. The mirrored short has Y 1600, stop 1611 and objective 1010. Require positive price risk d and gross room of at least 3d after entry slippage. The 1108/944/1600 example has exactly 492 points of room and 164 of distance. Moving T to 1599 rejects it.

| Group | Profile | Buy / sale | d | Lots | Estimated risk USD | Net at T USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S, A, B | Base | 1108 / 1502 | 109 | 0.21 | 24.78 | +101.85 |
| S, A, B | Adverse | 1111 / 1499 | 112 | 0.19 | 24.13 | +91.01 |
| C | Base | 1048 / 1562 | 49 | 0.43 | 24.94 | +234.35 |
| C | Adverse | 1051 / 1559 | 52 | 0.37 | 24.79 | +199.43 |

Base slippage is two points and round-trip commission USD 7 per lot. Adverse uses five and USD 10. Here 0.01-lot steps are the floor of 2500 divided by d plus stop slippage and round-trip commission, subject to S07 limits. Base A's margin is USD 2333.268. Its fees are USD 0.735 per leg. A bid of 999 exits at 997 for −24.78. An opening jump to bid 900 exits at 898 for −45.57. C loses 67.51 on that same gap. A favorable bid of 1650 settles at 1600 with no fictitious equity peak. For a sale, even 1599/1611 can trigger the ask stop at 1613. Widening spread cannot suppress protection. Carrying the A buy through the end of Wednesday charges USD 1.89 before an ordinary stop, for −26.67 in total.

## Capacity after a skip

Use the [two-origin test](../../../tests/program23/test_s16_pair.py). Change only the first defense low from 1112 to 1121 to remove B's participation. Extend the path so A remains held. A new low E of 1080 is confirmed before the second recovery. Its Y 1000 is above A's effective stop 999. The second U arrives Thursday at 18:16:01 UTC. B has a valid defense and a free account. A still emits the signal, but records the older key as the blocker.

| Key | A base | B base | B minus A |
| --- | ---: | ---: | ---: |
| 139, first recovery | +99.96 | 0 | −99.96 |
| 147, second recovery | 0 | +101.85 | +101.85 |
| Total USD | +99.96 | +101.85 | +1.89 |

The difference in this constructed example equals the first position's financing. Daily B minus A changes are −4.83, +6.72 and 0. Under adverse costs A earns 87.59 and B 91.01. Daily differences of −2.66, +6.08 and 0 sum to 3.42. A skip can change the next available trade. Counting only shared fills would lose both decisions.

## Reconciliation and recovery

The [ledger](../../../src/forex_demo_lab/program23/ie_review.py) retains all inspected H4 outcomes, rejection reasons, admission state, raw triggers, block status at I, order terms, size, observed adverse and capped favorable excursion, commissions and carry. Eligibility is independent of account state. Require B within A, A within S and each C contact to have A's U. Reject a mismatch before comparison. Equal-state shared winners must agree in terms, quantity, fills and net.

For each of six pairs count both, left only, right only and neither separately by side for signals and fills on eligible parents. A missing execution contributes zero cash for that key. Sum right minus left over all keys and reconcile with aligned UTC daily equity changes, including flat days. Only A minus S, B minus A and C minus A are registered within-family questions. Other pairings are descriptive. CASH and C00 comparisons remain in the program evaluation.

The [journal](../../../src/forex_demo_lab/program23/ie_replay.py) binds plan, costs, policy, delivery sequence, revision and initial state. Reopen S after L, A with its U claim, B already protected and C waiting after U. Each restart repeats the last delivery and checks the direct uninterrupted receipts, final state and seal. No repeated order or debit is allowed. Stale tips, changed inputs or different policies cannot resume. Conflicting identity remains a terminal failure.

The evidence covers synthetic mechanics under explicit full-fill and quote assumptions. It supplies no historical edge, ranking, broker readiness or authorization to submit orders. All earlier work remains parked.
