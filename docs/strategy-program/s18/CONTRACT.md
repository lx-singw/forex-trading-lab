# Weekly and London recoveries

[Sprint 18](README.md) · [Mayne rules](../../trader-mayne/RULES.md) · [Worked examples](../../trader-mayne/WALKTHROUGH.md) · [Execution](../../trader-mayne/EXECUTION.md) · [Control](../../trader-mayne/BENCHMARKS.md)

The common F4 question is whether a move back inside a range leaves its opposite edge available. [TM-A](../../trader-mayne/strategies/A.md) freezes weekly pivots before the test week. [TM-E](../../trader-mayne/strategies/E.md) freezes an overnight range and waits for confirmation after a reclaim. The matched TM-E0 control can act on the reclaim alone. Each policy has its own simulation account and one attempt per origin. Only the two London policies form a matched comparison here.

These are the lab's interpretations on fabricated EURUSD observations. Prices omit a common 110000 integer points. The drawing uses bid. The mirrored bid is 3000 minus the original bid, with the spread added afterward to obtain ask.

## Weekly opening exception

[The weekly register](../../../src/forex_demo_lab/program23/mayne_week.py) uses the scheduled New York venue week from Sunday 17:00 through Friday 17:00, excluding the endpoint. The S06 chart requires D1 coverage and emits TM_W1 only for a normal five-session week. A holiday or shortened week is recorded separately. Its raw bids can consume old levels. The omission cannot manufacture neighboring candles.

1. Freeze the prior bid and the nearest untouched confirmed weekly low and high surrounding it. Search by center among the last 40 eligible weeks. The left neighbor may be older. Require a strict three-candle swing with a published right neighbor before the opening. A dual extreme, equality with a neighbor or a broken sequence fails. A later touch after the center spends the level. A prior quote received late can invalidate a frozen selection without promoting a different swing.
2. Require the testing week to open strictly between the levels. Record the first strict penetration and its elapsed time, then wait for the final weekly publication. Require a strictly inside close and an untouched opposite edge. Equality at that opposite edge, a close back only to the failed edge or a recovery in a later week all fail. The largest excursion fixes the stop anchor.
3. Allow the usual weekend closure only into the **immediately following regular week**. The first 60 elapsed minutes begin at the scheduled reopening. The partition may shorten this interval. A late publication cannot extend it or skip to a later week. An exceptional next week removes the opportunity.
4. Check every tradeable bid after the testing close through the decision, even while waiting for publication. A return to either frozen boundary consumes the chance. After publication the first admissible quote must clear the two-second processing delay on both clocks. If that delay has elapsed by Sunday, the opening quote can itself qualify. The first spread, room or account rejection is final.

### Worked reopening

The [short fixture](../../../tests/program23/week_tapes.py) has five earlier weeks. A separate run supplies 120 complete earlier weeks. Both produce the same opening terms. Times in this section are New York local.

| Short fixture delivery | Observation | Result |
| ---: | --- | --- |
| 31 | Sunday 26 March 2000, 17:00, bid 1400 | Frozen low 1100 and high 1900 surround the open |
| 33 | Bid 1050, 48 elapsed hours later | Record a 50-point excursion. No entry yet |
| 36 | Friday 31 March, 17:00:01 | Final open, high, low and close are 1400, 1650, 1050 and 1150. Permit the next regular opening |
| 37 | Sunday 2 April, 17:00, bid/ask 1140/1150 | Base purchase at 1152, stop 1049, target 1900 |
| 40 | Bid 1900 | Exit at the objective |

A separate path first crosses at 1099 only 11 ms after the open and later falls to 1050. The original breach time survives and the eventual low supplies protection only after confirmation. A reopening at 1090 voids the buy even if the very next millisecond recovers. At 1800 the market is inside but offers inadequate room. If the proof arrives at Sunday 17:00 after the opening bid, the quote at +2000 ms waits and +3000 ms can enter. With the same final quote at 17:59:59.999, publication 2001 ms before 18:00 gives only a tie. Publication 2002 ms before 18:00 permits the decision.

| Testing week Monday | Friday close UTC | Sunday open UTC | Weekend elapsed | Last entry boundary UTC, exclusive |
| --- | --- | --- | ---: | --- |
| 27 March 2000 | 22:00 | 21:00 | 47 hours | 22:00 |
| 23 October 2000 | 21:00 | 22:00 | 49 hours | 23:00 |
| 6 November 2000 | 22:00 | 22:00 | 48 hours | 23:00 |

These times come from the [pinned calendar](../../../src/forex_demo_lab/program23/civil.py). Funding advances across civil closures on UTC days. A pending claim has no exposure and accrues no carry.

## London range and target

[The London register](../../../src/forex_demo_lab/program23/mayne_london.py) records a disposition per declared date. It requires funding by local midnight and the S06 Tuesday–Friday calendar gate, including the immediately preceding regular London weekday and the current trading windows. A calendar exclusion and an unexplained missing quarter have different treatment. The former records a skip. The latter fails the input.

- For the twenty prior complete regular weekdays, aggregate scheduled M15 bars by London date. Monday through Thursday continue across the New York day boundary to London midnight. A regular Friday contributes through the scheduled New York weekly close. This interpretation counts all scheduled Friday trading and adds no weekend prices. Skip exceptional dates in the median history. Yesterday itself must qualify.
- The example prior day has low 900, high 2100 and close 1800. Only a purchase is permitted. Exact closes of 1300 or 1700 are neutral. Use integer cross-products for the strict outer thirds.
- Freeze exactly 28 consecutive quarter-hours from 00:00 to 07:00. A positive width must be at most half the median of the twenty earlier ranges, including yesterday. Average the middle two exactly. A width of 450 passes a median of 900 and fails 899.5. A width of 451 fails either.
- From 07:00 to strictly before 10:00 an equal near-edge touch is neutral until the first strict breach. A far-edge touch spends the destination immediately. The first breach must be later than publication of the range on both source and receipt clocks. A pre-publication breach delivered afterward still consumes the opportunity. Ambiguous ordering fails closed.
- Require the breach candle S to close strictly inside, without reaching the other side. Its adverse extreme anchors protection. After its scheduled end every tradeable bid must remain strictly inside through each account's decision, including the publication and processing delays. A failed first excursion is final.

### One reclaim and two decisions

The [worked London fixture](../../../tests/program23/london_tapes.py) uses Tuesday 6 June 2000. The range is 1200 to 1600. Local times and delivery numbers below refer to the default 26 prior venue days.

| Delivery | London time | Bid or publication | What is available |
| ---: | --- | --- | --- |
| 2560–2561 | 07:00:00–07:00:01 | 1200, then range proof | A touch alone leaves the attempt open |
| 2562–2566 | 07:15–07:18 | 1220, 1230, 1180, 1210 | First breach at 07:17. The close is still unknown |
| 2568 | 07:30:01 | S published with close 1210 | E0 can start processing. E waits for a separate close above 1230 |
| 2569–2570 | 07:30:03–07:30:04 | 1218, then 1220 | Equality waits. E0 pays 1232 including spread and base slippage |
| 2571–2573 | 07:33–07:45:01 | 1238, next interval opens at 1239, then proof | The first later M15 close is 1238. E can start processing |
| 2574–2575 | 07:45:03–07:45:04 | 1239, then 1240 | E waits at equality and then pays 1252 |
| 2599 | 11:00 | 1600 | Both hit the objective on the target path |
| 2619 | 16:00 | 1500 | On the alternative clock path surviving purchases sell at 1498 |

Only the first two full bars after S can confirm E. A first close of 1230 leaves the second available. A third-bar break is too late. Reverse inequalities for sales. E0 expires at the next M15 end after S. E expires at the next M15 end after its own confirming candle. Both respect 10:00 and the earlier partition cutoff. A delayed proof releasing both bars can make E0 too late while still leaving E a valid turn.

### Independent fills

[The paired report](../../../src/forex_demo_lab/program23/fourth_review.py) retains the original offer separately from the final path. In particular the later confirming bar is absent from E0's offer. It checks the policy IDs, study, costs, input digest, deliveries and common path transitions. It reconstructs summaries and reconciles all fills, fees, financing and UTC equity before subtracting E0 from E. Retain dates with no entries. The June study spans two UTC funding dates because London midnight precedes UTC midnight in summer.

| Base scenario | E net USD | E0 net USD | E minus E0 USD |
| --- | ---: | ---: | ---: |
| Both reach the objective | 102.30 | 144.40 | −42.10 |
| E0 decision spread reaches 16, E later qualifies | 102.30 | 0.00 | 102.30 |
| Target reached during E's processing | 0.00 | 144.40 | −144.40 |
| Target spent before the first breach | 0.00 | 0.00 | 0.00 |
| Both survive until 16:00 | 71.70 | 103.60 | −31.90 |
| First 16:00 bid gaps to 1100 | −48.30 | −56.40 | 8.10 |

In another pair of paths the first two bids after E0 enters reach 1600 then 1170, or 1170 then 1600. The same extrema and final close produce E0 results of +144.40 and −28.40. E stays flat in both. The observed order determines the outcome. A target already reached can pay an existing position while disqualifying another account's pending decision.

## London settlement across DST

Use the first admissible quote from 16:00 inclusive to 16:15 exclusive in Europe/London. Both clocks must fit. Process stop and target first. A wider ask can stop a short even if the bid is stationary. A surviving position is sold at bid less slippage or bought at ask plus slippage. Earlier partition settlement takes precedence.

The [account tests](../../../tests/program23/test_s18_exit.py) fix the following UTC expectations independently of the simulated tickets. Each row is a separate invented Tuesday. These dates exercise the offset changes in both directions, including intervals when only one jurisdiction has changed.

| Date in 2012 | London 16:00 in UTC | Exclusive end in UTC | New York 17:00 in UTC | Account checked |
| --- | --- | --- | --- | --- |
| 6 March | 16:00 | 16:15 | 22:00 | E |
| 13 March | 16:00 | 16:15 | 21:00 | E0 |
| 27 March | 15:00 | 15:15 | 21:00 | E |
| 23 October | 15:00 | 15:15 | 21:00 | E0 |
| 30 October | 16:00 | 16:15 | 21:00 | E |
| 6 November | 16:00 | 16:15 | 22:00 | E0 |

A bid stamped 15:59:59.999 and received at 16:00 cannot supply the time exit. Both clocks at 16:14:59.999 qualify. If the first usable price arrives at 16:15, even a favorable target price cannot settle the position. S08 records the unresolved obligation at the deadline with the original position and stop, unknown equity and a halted account. No completed comparison can include that outcome.

## Accounting and recovery

[The account adapter](../../../src/forex_demo_lab/program23/fourth.py) gives each policy a separate S08 simulator. It verifies each transition against the S07 ledger. Each synthetic account starts with USD 10,000. The worked budget is USD 25. Buy at ask plus slippage and sell at bid less slippage. Place the stop one point beyond the failed extreme. Add the decision spread to the short stop and target. Require a spread of at most 15 points and at least twice the gross stop distance in room to the objective, all evaluated at the first eligible executable decision.

For the worked sizes, add exit slippage and the full round-trip commission to gross stop distance before sizing. Base costs use two points and USD 7 per lot. Adverse costs use five points and USD 10 per lot. The ten-point spread is already in the bid/ask examples. For each row below the sale mirrors the purchase. Both have the same modeled economics on these target endings, with no overnight charge.

| Policy | Costs | Buy / sale | Stop for buy / sale | Target for buy / sale | Lots | Planned risk USD | Target net USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Base | 1152 / 1858 | 1049 / 1961 | 1900 / 1110 | 0.22 | 24.64 | 163.02 |
| A | Adverse | 1155 / 1855 | 1049 / 1961 | 1900 / 1110 | 0.20 | 24.20 | 147.00 |
| E | Base | 1252 / 1758 | 1179 / 1831 | 1600 / 1410 | 0.30 | 24.60 | 102.30 |
| E | Adverse | 1255 / 1755 | 1179 / 1831 | 1600 / 1410 | 0.27 | 24.57 | 90.45 |
| E0 | Base | 1232 / 1778 | 1179 / 1831 | 1600 / 1410 | 0.40 | 24.80 | 144.40 |
| E0 | Adverse | 1235 / 1775 | 1179 / 1831 | 1600 / 1410 | 0.35 | 24.85 | 124.25 |

A weekly bid jump to 2100 settles the long at 1900. The peak stays at USD 10,163.02. On a different path a bid of 1000 at the next Sunday reopening gives a 998 exit. The 0.22-lot purchase loses USD 35.42 after commission plus USD 4.62 carry, or USD 40.04. The mirrored sale incurs USD 2.31 carry instead. The seven financing units include the Wednesday triple charge. A stop cannot guarantee a maximum loss.

Another test keeps the original weekly position across four Friday closes. A new confirmed low at 1110 suffers a separate penetration to 1080. The position protected at 1049 survives. The report preserves the later valid weekly signal as occupied with no added exposure or retry.

[Restart verification](../../../tests/program23/test_s18_replay.py) computes expected receipts and journal digests from uninterrupted runs. The [S18 replay adapter](../../../src/forex_demo_lab/program23/fourth_replay.py) uses the S09 journal and S10 writer to recover the admitted prefix. Each record binds its delivery. Fingerprints include the chart and account at active transitions, including a reclaim that leaves E flat. Restart the weekly account at Friday publication and after Sunday protection. Restart E before its turn and E0 while already holding a short. Redeliver the last quote or publication after each restart. Rows, charges, fills, final state and seal must match. Reject stale tips, altered inputs or conflicting identities.

## Reproduce the comparison

S05 input digests are tied to the complete ordered input, including proof deliveries. They are checked outside the strategy. The simulation only sees the current prefix.

| Fixture | Deliveries | SHA-256 |
| --- | ---: | --- |
| Weekly, five prior weeks | 46 | `458e8f3f252f16046edee73814def8f88a9672807c8bf684a3d42123f1ff7c44` |
| Weekly, 120 prior weeks | 736 | `b363fa0c9ea8a0e9b3cabd8139fc5c8812e211686d66dd7e5b55789073a749b2` |
| London, 26 prior venue days | 2643 | `2ff7086d65c2340bc5e9f54bbe6d1528c3bd40a4440833f776ed2ce4a19222b2` |
| London mirror | 2643 | `3ddbbafcec6b803c0bd469a62b7799a20edc990f6831cc5939516945ff72ae8a` |
| London, 20 prior venue days | 2061 | `b0d97721900ebe214f3159fcd6598195ce2d5bbf02e7b1f6a1da1f4259029c48` |

From the repository root run the following on the reviewed Ubuntu environment.

```bash
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from forex_demo_lab.program23.fourth_review import compare, run
from program23 import week_tapes, london_tapes

for costs in ("base", "adverse"):
    weekly = run(*week_tapes.fixture(warmup=120), "TM-A", costs)
    print(costs, weekly.outcomes[0].fills, weekly.state.cash)
    report = compare(*london_tapes.fixture(), costs)
    for match in report.matches:
        print(match.turn.path.day, match.raw, match.funded, match.contribution)
    print(report.daily_difference)
PY
```

The target path produces daily E minus E0 changes of (0, −42.10) under base costs and (0, −33.80) under adverse costs. A dollar equals a basis point of the fixed USD 10,000 capital. The weekly and London examples have different dates and sample lengths. No cross-calendar ranking follows from this exercise.

The S05 harness caps a run at 4096 deliveries. The short fixtures isolate timing, sizing and replay. The long weekly run covers 120 earlier weeks on the D1 and TM_W1 grids only. No example supplies the complete historical study warmup or qualifies a market interval. The [eligibility review](../s03/README.md) and [evaluation plan](../EVALUATION.md) still apply.
