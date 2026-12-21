# ICT-G and G-return on the same morning

[Sprint 17](README.md) · [Turtle Soup](../../ict/strategies/G.md) · [Common rules](../../ict/RULES.md) · [Comparator](../../ict/BENCHMARKS.md) · [Worked prices](../../ict/WALKTHROUGH.md) · [Execution](../../ict/EXECUTION.md)

**Scope.** The lab tests its own intraday interpretation of Turtle Soup. The question is what changes if the decision starts during an excursion into an old gap or waits for a later recovery through the breached level. All prices and outcomes below come from invented EURUSD inputs. Time labels use New York local time. Prices omit the common 110000 integer points.

## Freeze the morning

[The register](../../../src/forex_demo_lab/program23/turtle_path.py) uses the S15 calendar, S12 reference session and S06 D1, H1 and M5 publications. It keeps separate immutable versions of the plan, map, first breach, first contact, recovery or retirement. It has no access to account capacity. Dates with no actionable reference retain the reason.

1. Require the preceding eligible reference session from 00:00 inclusive to 16:00 exclusive. Its 192 consecutive five-minute bars must be known before the Asian window. In the example its high, low and close are 2000, 800 and 1700. The close in the top third selects a purchase with target T at 2000. Bids since the reference ended can consume T even during the publication delay.
2. Use the [S15 map](../../../src/forex_demo_lab/program23/ict_morning.py) of confirmed swings in the 06:00–08:30 interval. For the buy, J is the latest low at 1220 and K the later high at 1320. Both confirmations must have been published strictly before 08:30. Check the raw bids since their respective center candles for a break even if a later candle is still forming. The last bid before 08:30 must lie strictly between J and K. K must lie strictly between J and T.
3. The 08:25 bar is still awaiting finality at 08:30 in the example. A watermark covering the pre-open interval or the first in-window tradeable quote closes the ordered bid prefix. The S05 cursor rejects earlier source stamps after that quote. The quote can itself breach J and contact the gap. Only earlier publications can establish pivots. The later watermark cannot restart the processing clock.
4. A strict move beyond K toward T before the breach retires the day. Equality alone is harmless then. From the breach until a decision, reaching K suffices to retire an outstanding chance. Once a position exists, its protection and settlement take priority.

### Hourly gap freshness

[The selector](../../../src/forex_demo_lab/program23/turtle_gap.py) verifies nine consecutive hourly bars from the prior 21:00 through 06:00. This covers seven possible third-bar ends from midnight through 06:00 inclusive. It checks grid identity, slots and publication order. Missing history is an input failure. A known morning with no eligible area is a recorded skip.

For a bullish three-bar sequence P, M, N, M must close above its open and N's low must exceed P's high. Set far edge a to P's high and near edge b to N's low. Require L ≤ a < b < J and 2b < H + L. For sales M closes down, N's high a lies below P's low b, J < a < b ≤ H and 2a > H + L. The area must be published strictly before 08:30. The [fixture](../../../tests/program23/turtle_tapes.py) forms [1150,1200] between the 02:00 and 04:00 candles, with proof at 05:00:01.

Freshness starts at the scheduled end of N, 05:00 in that example. N's own low supplies the boundary. A separate bid of 1200 at 05:00 consumes it even though the proof arrives one second later. A rebound cannot repair it. Exclude known spent areas and rank eligible ones by distance from J to the near edge, then by latest completion. A pre-open disqualifying touch delivered late vetoes the frozen choice without promoting another. A later equal near edge would itself spend an older one on a coherent path, so the tie rule also has a separate ordering test.

An additional fixture offers three candidate areas. A jump through the chosen one into a farther area fails. A fresh five-minute gap published after the excursion supplies no evidence for entering earlier.

## Contact and recovery

The first strict bid through J fixes the five-minute bar S. Both policies have until the earliest of its scheduled end, 10:30 and the partition's entry cutoff, all exclusive. The first breach can supply contact itself. Otherwise contact must follow in S, without an intervening return to or through J. A skipped price earns no fill.

| Evidence | ICT-G | ICT-G-return |
| --- | --- | --- |
| Bid at J before a breach | Wait | Wait |
| First contact inside (a,b] for a buy or [a,b) for a sale | Start processing | Remember contact with the account slot still free |
| Favorable exit through the near edge while G waits | Cancel permanently | Still eligible |
| First later bid strictly above J for a buy or below J for a sale | No further attempt | Start its own processing delay |
| Touch J again during recovery processing | No further attempt | Cancel permanently |
| Touch or cross the far edge, K or T before execution | Cancel any pending opportunity | Cancel any pending opportunity |

[The account adapter](../../../src/forex_demo_lab/program23/turtle.py) schedules at most one market decision per policy and day. The trigger's latest supported receipt time plus 2000 ms is the readiness threshold. Both source and receipt must be strictly later on a tradeable quote. All intervening tradeable bids, including the decision bid, must satisfy the applicable price tests. Unresolved timing ambiguity fails closed. A rejection exhausts that attempt.

### Worked sequence

| Delivery | Time | Bid / ask | Consequence |
| ---: | --- | ---: | --- |
| 539 | 08:30:00 | 1300 / 1310 | Freeze J, K and the old gap |
| 546 | 08:35:05 | 1219 / 1229 | First breach fixes S ending at 08:40 |
| 547 | 08:35:10 | 1195 / 1205 | Contact starts G's delay |
| 548 | 08:35:12 | 1194 / 1204 | Equality waits |
| 549 | 08:35:13 | 1190 / 1200 | Base G buys at 1202 and immediately protects at 1149 |
| 550 | 08:35:30 | 1180 / 1190 | Deeper bid while S is still forming |
| 551 | 08:36:10 | 1225 / 1235 | First strict recovery starts the comparator's delay |
| 552 | 08:36:12 | 1226 / 1236 | Equality waits again |
| 553 | 08:36:13 | 1230 / 1240 | Base control buys at 1242 with the same stop |
| 574 | 09:10:00 | 2000 / 2010 | Both hit the full target on this constructed ending |

G has 287 seconds of entry time left at fill and G-return has 227. Entry expiry never liquidates an existing position. Changing delivery 550 to 1151 preserves every G receipt through entry and the initial stop. A bid of 1100 instead hits that stop during S and removes the control's chance to recover. The eventual candle low never participates in sizing.

With contact received 1500 ms late, the threshold is 3500 ms after its source time. A quote sourced at +3000 and received at +3600 still waits. So does one sourced at +3500. The quote at +3700 qualifies. In a separate test the final quote is one millisecond before 10:30. Recovery 2001 ms before that cutoff leaves only a tie. Recovery 2002 ms before the cutoff permits entry. The same boundary holds for an earlier S end.

## Independent accounting

The first eligible quote must have spread at most 15 points and provide at least twice the gross stop distance in remaining reward. Use ask plus slippage for a buy and bid less slippage for a sale. The chart condition applies to bid, so the slipped purchase can lie above the near edge. Anchor the stop one point beyond the far edge. For a sale add the decision spread to the stop and target and keep them fixed. The mirrored bid is 3000 minus the original bid. At a ten-point spread the sale stop is 1861 and target 1010.

Each account starts at USD 10,000. The S07 risk budget here is USD 25. S08 uses two points of slippage and USD 7 per lot round trip under base costs, five points and USD 10 under adverse costs. The risk calculation adds stop slippage and round-trip commission to the slipped entry's distance from the stop. Each 0.01 lot is a separate sizing step.

| Policy and cost | Buy / mirrored sale | Distance | Lots | Planned loss USD | Target gross USD | Fees USD | Net USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| G base | 1202 / 1808 | 53 | 0.40 | 24.80 | 319.20 | 2.80 | 316.40 |
| G-return base | 1242 / 1768 | 93 | 0.24 | 24.48 | 181.92 | 1.68 | 180.24 |
| G adverse | 1205 / 1805 | 56 | 0.35 | 24.85 | 278.25 | 3.50 | 274.75 |
| G-return adverse | 1245 / 1765 | 96 | 0.22 | 24.42 | 166.10 | 2.20 | 163.90 |

The base buy's gross reward relative to risk falls from 798/53 to 758/93 on waiting. With a different prior range [1000,1428] and close 1400 the recovery offer has exactly 186/93, so it passes. Reducing that high to 1427 rejects the recovery offer at 185/93 while G still qualifies. A spread of 16 at G's decision independently rejects it even if the next quote immediately narrows.

### Alternative endings

| Constructed change on the base purchase | G net USD | G-return net USD | G minus control USD |
| --- | ---: | ---: | ---: |
| Both reach T | 316.40 | 180.24 | 136.16 |
| Bid escapes to 1201 while G waits, then recovers and reaches T | 0.00 | 180.24 | −180.24 |
| Bid falls to 1100 before recovery | −44.40 | 0.00 | −44.40 |
| Bid reaches 1149 after both entries | −24.80 | −24.48 | −0.32 |
| Bid jumps to 1100 after both entries | −44.40 | −36.24 | −8.16 |
| Survive to the 16:00 decision at bid 1510 | 119.60 | 62.16 | 57.44 |

The jump passes the planned stop by 49 points before another two points of exit slippage. The resulting price is 1098. A stop cannot guarantee the planned loss. A wider ask alone can stop the mirrored sale. An overshoot of the target receives no extra credit. Protection takes priority over the New York 16:00 close. A surviving position needs both quote clocks in [16:00,16:15) subject to the partition. With no such quote, settlement remains unresolved and the account cannot seal. Carry is zero in all completed examples.

## Comparing and replaying

[The report](../../../src/forex_demo_lab/program23/turtle_review.py) checks the panel, policy order, profile, source digest, individual deliveries and shared path transitions. It rebuilds the opportunity and daily summaries from receipts before pairing. It reconciles gross, fees, carry and final cash. For each directional plan it separates raw triggers from actual entries. A recovery trigger implies earlier valid contact, while either policy can fill alone. For both fills it reports the source-time difference and side-adjusted price advantage of G. A missing entry has no fill-time or price difference.

Both reference dates remain visible, including Monday's weekday exclusion. The two venue sessions span three UTC reporting dates. On the main target example, G minus control by UTC date is (0, 0, 136.16) under base costs and (0, 0, 110.85) under adverse costs. USD 1 equals one basis point of the fixed USD 10,000 starting account. These are alternative scenarios on synthetic paths. They do not estimate returns, trade frequency or statistical significance.

[The replay adapter](../../../src/forex_demo_lab/program23/turtle_replay.py) binds the S16 release, P23-G0.1 definition, policy, costs, plan, tape and initial state. It records chart changes even without a claim. The S09 journal retains each delivery, with fingerprints on transitions and settlement. Tests independently reconstruct the receipt chain and seal, then compare them after two interruptions per account.

- Reopen G once at contact while waiting, then again immediately after entry and protection.
- Reopen the adverse control once at contact while free, then again at strict recovery. The intervening favorable escape prevents the immediate entry on that path.
- Redeliver the last quote at each restart. It cannot claim twice or add units. A stale journal tip, changed inputs or conflicting delivery identity prevents a successful continuation.

### Reproducible inputs

The standard [fixture](../../../tests/program23/turtle_tapes.py) and its mirror have 691 deliveries each. S05 input digests are below. The two duplicate deliveries in each restart exercise are deliberate additions.

| Input | SHA-256 |
| --- | --- |
| Buy | `fc0d9d57a023f2bfaaeea565a4e5dd9d7a875e890c3dbeef1bca12a87b1c79a1` |
| Mirrored sale | `fa824c059e860fc8050b605b0391e4139a9ec69cb7a2ad64fa61a290728ae2ba` |

To inspect a comparison on the reviewed environment, run this from the repository root.

```bash
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from forex_demo_lab.program23.turtle_review import compare
from program23.turtle_tapes import fixture

for profile in ("base", "adverse"):
    result = compare(*fixture(), profile)
    for match in result.matches:
        print(profile, match.raw, match.funded, match.delay_ms, match.improvement)
        for outcome in (match.immediate, match.recovery):
            print(outcome.reason, outcome.fills, outcome.net)
    print(result.daily_difference)
PY
```

The bounded S05 harness accepts at most 4096 deliveries. The constructed sessions supply local formation, integrity and account evidence only. The [historical eligibility restrictions](../s03/README.md) and [program evaluation requirements](../EVALUATION.md) remain in force.
