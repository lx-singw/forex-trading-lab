# ICT-C and ICT-C+1h · Decision and accounting record

[Sprint receipt](README.md) · [Source map](../s01/sources.sha256) · [Case map](coverage.csv) · [Account expectations](accounts.csv) · [Verifier](verify.py)

## Registered question

Does changing only the permitted hour change which gap is available, its remaining reward and the funded outcome? The [directed register](../s01/questions.csv) fixes ICT-C minus ICT-C+1h. The two other ICT-C questions against CASH and adapted C00 remain in that register. This sprint exercises the timed pair with invented observations. It opens no new trial and makes no statistical or market claim.

P23-S12/invented/v1 inherits [G2](../s11/G2.md) at `f7846819d3d6dc79fedc8fbbbba6d264f24ee2fa`, [G0 definitions](../s02/DEFINITIONS.md), [order priority](../s02/PRIORITY.md) and the [account register](../s02/adaptations.csv). Policy IDs are P23-G0.1/ICT-C and P23-G0.1/ICT-C+1h. The checker binds the [chapter](../../ict/strategies/C.md), [matched rule](../../ict/BENCHMARKS.md), [chart rules](../../ict/RULES.md), [clocks](../../ict/CLOCKS.md), [execution](../../ict/EXECUTION.md), [worked examples](../../ict/WALKTHROUGH.md), [verification cases](../../ict/VERIFICATION.md) and [study](../../ict/STUDY.md) against S01.

## One target per New York date

The [shared plan](../../../src/forex_demo_lab/program23/ict_plan.py) uses EURUSD bid quotes. The prior civil weekday's 00:00–16:00 New York reference must lie inside the funded partition. Require all 192 scheduled M5 bars and their proof strictly before 19:00. A regular Tuesday through Friday and its consecutive regular predecessor must both be supported. Monday, known holidays and shortened sessions carry calendar reasons. An unexpected missing interval is a coverage fault. No Friday substitution or silent calendar deletion is allowed.

For reference high H, low L and last bid Z, compare 3 × (Z − L) with the positive width H − L. Buy toward H above twice the width. Sell toward L below one width. Equality at either threshold, the middle third and a flat interval produce no plan. Bind the original extrema, final bid, full reference digest and publication times. The first contact with the objective from 16:00 on the prior day counts even when it arrives before the plan proof. Keep the plan through the intervening evening and across UTC midnight. A new day needs its own reference.

A bid contact with T prevents another attempt that day. Once a position fills, its actual protective and target sides govern. A narrowed spread can let a short exit at its translated ask objective while bid is still above T. This also consumes that account's destination. A widened spread can produce the reverse, spending T on bid while the position remains open. A stop leaves another window possible if T, capacity and the loss budget remain intact.

## Window and price contract

The [detector](../../../src/forex_demo_lab/program23/silver.py) uses the S06 pinned America/New_York clock. Both schedules independently enumerate overlapping triples inside each hour on the original observations. Neither borrows orders, reservations, gap identities or prices from the other.

| Policy | Local starts | Earliest possible completion | Latest completion leaving time to act |
| --- | --- | --- | --- |
| ICT-C | 03:00, 10:00, 14:00 | 03:15, 10:15, 14:15 | 03:55, 10:55, 14:55 |
| ICT-C+1h | 04:00, 11:00, 15:00 | 04:15, 11:15, 15:15 | 04:55, 11:55, 15:55 |

1. All three M5 bars P, M and N must be complete, consecutive and wholly inside the same hour. M must close in the plan direction. For a buy, N's low must strictly exceed P's high. For a sale, N's high must be strictly below P's low. One point suffices. Ignore straddling and opposite formations.
2. Claim the first aligned gap before any economic or account test. A later, better gap in that hour cannot replace it, even in a batched proof. The immutable key binds policy, hour, plan and the original three source and publication identities. The S08 numeric identity is the terminal M5 slot plus one within the single-symbol account.
3. Let X be N's low for a buy or high for a sale. Y is the triple's lowest low or highest high respectively. Freeze the original daily T. Require at least 150 signed chart points between X and T. Expiry is the hour end, subject to an earlier partition cutoff. Completion exactly there leaves no opportunity.
4. A waiting signal owns the slot. A return on bid to X or beyond after N ends and through activation is a miss, including any update before proof. T spent first also vetoes. Require a new quote with **both** clocks strictly later than proof plus 2000 ms. No retry after a failed first decision. Record room at that decision using the actual spread s.
5. Long entry X, stop Y − 1 and target T give risk d = X − Y + 1 and reward g = T − X. Short entry X, stop Y + 1 + s and target T + s give d = Y + 1 + s − X and g = X − T − s. Require g ≥ 2d in addition to the chart test. These are gross distances. Freeze the prices and quantity on activation. Never enlarge risk to recover a loss.
6. A later ask at or below X fills a buy, a later bid at or above X fills a sale. A bid-only visit and bounce after activation leaves the buy pending. Protection is effective on the fill observation, including through-gaps. Expire unfilled work before a tied endpoint quote. An earlier fill can remain open beyond the hour. Settle stops and targets before forcing close on the first executable quote in [16:00,16:15). The delayed last window expires at 16:00 before any new fill. An unsupported close retains the liability with unknown equity.

The [window report](../../../src/forex_demo_lab/program23/silver_review.py) retains excluded dates, empty windows, ignored gaps, first decisions, time remaining to liquidation, filled quantities and terminal reasons. Middle-body strength, an earlier excursion through the available morning pivot and M closing through K are descriptive. Unknown optional context stays unknown. No raid, strong body or swing shift is needed. No release calendar is attached to this synthetic panel, so announcement exposure is unknown. Only a single eligible opportunity date supplies these four results.

## Reproduce the missed gap

The [fixture](../../../tests/program23/ict_tapes.py) constructs 636 quotes and eight finality messages across two regular venue sessions. Civil dates 5 and 6 June 2000 are clock labels only. The S05 input digest is `29817f2c9914943105b619335108156c8811de1144be30db36a92c3dc096e4c8`. The S09 study digest is `b7c6ea6e210d6860abdd6d8970b1d785bc958ee27f14764c1c146a88895182ad`. The reference has L = 800, H = 2000 and Z = 1700. The close is 75% up the range, giving T = 2000. Prices below are integer points above 110000.

At 03:00 and 10:00, P is (1370,1410,1320,1380), M is (1380,1510,1330,1500) and N is (1500,1550,1450,1490), in open, high, low, close order. The 40-point gap sets X = 1450 and Y = 1320. The scheduled end is 15 minutes past the hour. Proof follows one second later. Both source and receipt must be later than 15 minutes and three seconds past the hour.

| New York hour | Proof order | X | Y | T − X | Executable d | What happened |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 03 | 422 | 1450 | 1320 | 550 | — | Bid at X on 423, one millisecond after proof. Missed before activation |
| 04 | 445 | 1851 | 1777 | 149 | — | Fresh shifted triple fails the 150-point screen |
| 10 | 528 | 1450 | 1320 | 550 | 131 | Reserve 529, fill 530, stop 533 |
| 11 | 551 | 1850 | 1776 | 150 | 75 | Exactly 2R. Reserve 552, fill 553, stop 556 |
| 14 | 598 | 1800 | 1711 | 200 | 90 | Reserve 599 and fill 600. 104 minutes to liquidation |
| 15 | 621 | 1810 | 1731 | 190 | 80 | Reserve 622 and fill 623. 44 minutes to liquidation |

Both afternoon positions close at order 632 on a 1900 bid. The 03:00 miss gives no permission to chase the move or carry 550 points forward. Each later window measures from its own new X to the unchanged T. Another test misses the first primary hour, rejects 149 in its second and qualifies exactly 150 in its third. A separate 149-point first gap blocks a 200-point successor inside the same hour.

**Short counterexample.** With X = 1840 and Y = 1761 the long has 160 reward on 80 risk. Reflect every bid around 1500 and add ten points to form ask. X becomes 1160, Y becomes 1239 and T becomes 1000. The 1250 stop and 1010 objective leave 150 reward on 90 risk. The chart still has 160 points but 150 falls short of the required 180. A later narrower spread cannot revive this attempt.

## Reconcile the four books

Each account begins with USD 10000. Size at activation using S07's available daily room and 0.25% ceiling, margin, the one-lot cap and whole hundredths. For these four paths ordinary loss per lot is d plus stop slip and round-trip commission. Base adds 2 + 7 and adverse adds 5 + 10. Apply half commission per side. Passive entries receive X. Sell long stops or timed liquidations at observed bid less adverse slip. A stop cannot bound a gap loss.

| Policy and costs | Morning lots × net per lot | Afternoon lots × net per lot | Ending USD |
| --- | ---: | ---: | ---: |
| ICT-C base | 0.17 × −140 = −23.80 | 0.25 × 91 = +22.75 | 9998.95 |
| ICT-C adverse | 0.17 × −146 = −24.82 | 0.23 × 85 = +19.55 | 9994.73 |
| ICT-C+1h base | 0.29 × −84 = −24.36 | 0.28 × 81 = +22.68 | 9998.32 |
| ICT-C+1h adverse | 0.27 × −90 = −24.30 | 0.26 × 75 = +19.50 | 9995.20 |

The morning loss changes the next allowance. For example, delayed base has 9975.64 / 400 = 24.9391 left under its per-trade ceiling, enough for 0.28 lots at 89 per lot. All four accounts retain the two idle UTC dates at 10000 and reconcile the third close to the table. There is no carry. The common pre-charge and native ICT post-charge references agree on these flat overnight paths. No usable liquidation by 16:15 means failed settlement and cannot create an overnight test.

## Integrity and recovery

The [S12 replay adapter](../../../src/forex_demo_lab/program23/silver_replay.py) uses the S09 journal and S10 byte verifier. The full source digest is a recovery binding only. Each delivery and public receipt is chained. Private fingerprints include chart histories, daily plans, target contacts, first selections, ticket and book at transitions. Resume from the original tape and an independently retained tip. Reject policy, input, revision and head mismatches. The [four expected seals](accounts.csv) came from uninterrupted journal runs. Tests compare them to interrupted runs and compare every receipt with in-memory execution in both batch orders. On a missing delayed liquidation the adverse account keeps 26 protected steps and an unresolved liability after reopen.

Limits remain the [G1 storage contract](../s09/CONTRACT.md), bounded synthetic input, pinned Linux runtime and trusted receipt. The demonstration does not qualify a source, calendar, latency, execution model or historical period. It does not exercise a release calendar, the 120-week research warmup or sealed validation. Later integration still requires the full [data contract](../DATA.md).
