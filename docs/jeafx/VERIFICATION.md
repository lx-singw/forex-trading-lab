# Acceptance catalogue for a future implementation

[Research guide](README.md) · [Rules](RULES.md) · [Execution](EXECUTION.md) · [Comparison plan](STUDY.md)

These **60 proposed cases** describe expected behavior. They are not passing software tests. Every fixture should be independent of real market data. Where a row has several boundary conditions, test each and its mirror separately. A later implementation report should record the input, source and receipt sequence, first decision, full state change, expected result, observed result, and earliest difference.

## How to evaluate a chart before code exists

1. Copy only the initial history and the first card's visible prices into a review sheet. Hide later bars. Mark what could be known at that moment, including the publication of the two neighbors confirming each pivot.
2. Before advancing, write the proposed direction, base, available target, activation deadline, expected price and invalidation. Separate first *bid* contact from the executable side. Use the [A](strategies/A.md) and [B](strategies/B.md) examples as **one** parent with two different decisions.
3. Reveal one event at a time. A turn that looked clear later is invalid if the reference was unconfirmed. Record missed moves and rejected setups. Never give a later confirmation the price at which A could have entered.
4. Reconcile the cash examples in [execution](EXECUTION.md) on an independent sheet. Compare full histories, including abstentions, reservations, financing, daily pauses and open exposure. A matched terminal balance can conceal offsetting errors.
5. Repeat with all observations after each decision replaced. The preceding record must remain unchanged. A restart at each boundary must produce the same next decision and accounting as uninterrupted replay.

## Common chart and data tests

| ID | Input or intervention | Required observation |
| --- | --- | --- |
| G01 | Show a swing center and then one and two later neighbors. Change the second neighbor alone. | No confirmed swing before publication of the second neighbor. A new extreme can disqualify the provisional center. |
| G02 | Equal high, equal low, outside candle qualifying on both sides, two same-type pivots in succession | Strict tests reject ties and dual points. Unordered latest four cannot be silently rearranged. |
| G03 | K and P become known just before, exactly at or just after the departure start | Only the values available strictly before start qualify. P must be newest at that snapshot. |
| G04 | Wick through K, exact close on K, close one tick beyond, earlier break already observed | Only the first qualifying directional close can create a continuation opportunity. |
| G05 | Base ranges have zero or one tick of shared width, positive-range doji, departure opens outside | Require at least one tick shared. Doji base possible. Reject a departure from outside. |
| G06 | Departure body one tick under W or equal to W. Separation overlaps, touches or clears the base by one tick. | Equality of body size qualifies. Equality at the zone edge fails separation. |
| G07 | Price returns to the middle of the open range or to the base itself before publication | Partial approach alone preserves freshness. First boundary touch spends the base, even in publication delay. |
| G08 | Multiple valid targets, tied edges, nearest lacks room, farther passes, nearest already consumed before selection | Apply deterministic freshness and tie rules. Never substitute a farther objective after a room failure. |
| G09 | Quote at 10:10, 10:15, 10:30 and the H4 boundary, with distinct updates in a single millisecond | One assignment per timeframe. M10, M15 and H4 reconcile independently to the ordered tape. |
| G10 | New York spring and autumn transitions, Sunday reopening, holiday and a UTC H4 candle crossing the daily boundary | Actual local sessions determine D1 and W1. No duplicated Sunday session or inclusion of later H4 observations. |
| G11 | Scheduled closure, partial child bucket, unscheduled missing quote interval or late revision | Preserve valid obligations across closures. No invented candles. Fail an unresolvable history or retrospective correction. |
| G12 | Change an arbitrary later suffix, change an unfinished bar, start with one too few warm-up weeks | Earlier published events are invariant. No performance begins without common eligible history. |

## Entry tests for A and B

| ID | Input or intervention | Required observation |
| --- | --- | --- |
| A01 | [Direct long](strategies/A.md), 1280/1290 activation and D1 supply at 1600 | Active only after separation and delay. Planned levels 1080, 979 and 1600. |
| A02 | Reflected direct sale, ten-tick spread | Limit 1320 bid, stop 1431 ask, target 810 ask. Do not force the long's 101-tick distance onto the short. |
| A03 | 1080/1090 then 1072/1082 then 1070/1080 | One chart visit and exactly one buy fill, on the third update. |
| A04 | 1080/1090 then 1081/1091 then 1050/1060 | Bid leaves the zone before an executable fill. Later opportunity is spent. |
| A05 | First visit during processing versus a committed limit followed by an opening jump | Pre-activation return retires unfilled. A live simulation commitment can enter and stop immediately. |
| A06 | No visit, first visit exactly at expiry, target reached first, spread improves after rejection | Record each distinct terminal reason. None allows a later retry. |
| B01 | [Same H4 parent](strategies/B.md), M15 breakout at 06:30 and separation through 07:00 | No use of the contact price. New order 1100, stop 1029, target 1600, activation after publication. |
| B02 | Short mirror, k = 1260 and new zone [1300, 1370] | Sell at 1300 bid, stop 1381 ask, target 810 ask. Only the new M15 area may be revisited. |
| B03 | Latest smaller pivot confirmed by t or pending at the start of t | Freeze the earlier published pivots. Never count the delayed pivot as a known threshold. |
| B04 | Small break on t, t+1, t+2, t+8 or t+9 | Same-bar fails, t+1 too early for the two-bar base, t+2 and t+8 eligible for separation, t+9 late. |
| B05 | First close passes k but the base misses H4 by a tick, overlaps only at a point, or e touches it | Retire even if a later child formation succeeds. No older substitute. |
| B06 | Direct branch already in a trade, B absent or waiting, new H4 candidate supersedes monitoring | Separate funded outcomes. Preserve each original parent in the comparison and its independent first-visit observation. |

## Entry tests for C and D

| ID | Input or intervention | Required observation |
| --- | --- | --- |
| C01 | [Short sweep](strategies/C.md), seven closes, shelf and first visit as given | E = 140, F = 20, W = 42. Sell at 1228 after base slip, stop 1371, objective 810. |
| C02 | Reflect the seven closes and highs/lows before recomputing all comparisons | Same approach magnitude. Buy at 1182, stop 1039, objective 1600. |
| C03 | Nested zone partially outside H1, M10 separation in wrong hour, first visit reaches only H1 | No setup. The second approach cannot complete a missed first one. |
| C04 | E = 0, F < 0, 2F = E, 2F > E, 2W = E and 2W > E, separately | Require progress in first segment. No reversed recent segment. Equality at each upper bound qualifies. |
| C05 | Single isolated extreme, equal sweep high, close on J, excursion through both edges, new high above t before confirmation | Reject each. Price behavior in the following turn cannot change the pre-sweep shelf. |
| C06 | Weak first reversal, strong close on third or fourth later bar, stale quote back inside shelf | A weak first break consumes the setup. Third bar can qualify, fourth cannot. Reject stale market entry. |
| D01 | [Weekly buy](strategies/D.md), D1 [1050, 1160], k = 1240, H4 publication at 12:00:01 | H1 12:00 already started. H1 13:00 retest confirms. Buy 1282, stop 1049, target 2100. |
| D02 | Reflected sale, D1 [1840, 1950], k = 1760 | Sell 1728, stop 1961, target 910. The gross risk distance remains 233 ticks. |
| D03 | Later revision to Friday close, incomplete latest week, delayed weekly publication past reopening | No retroactive weekend selection. Missing finality blocks the decision and corruption invalidates the affected comparison. |
| D04 | Same unvisited D1 zone across two reviews, then first contact and a third review | Two review IDs share one origin. The spent origin cannot appear fresh again. |
| D05 | H4 turn on bar six or seven, H1 touch during publication delay, failed first hourly hold followed by success | Six can qualify, seven cannot. An early touch or failed first hold cannot be replaced. |
| D06 | Available room exactly 3R or one tick short, actual fill slip changes the result, holding over weekend | Apply the floor at the modeled entry. No exit merely on passing 3R. Keep financing and reopening protection active. |

## Execution, money and restoration tests

| ID | Input or intervention | Required observation |
| --- | --- | --- |
| X01 | New quote exactly at readiness, later receipt of an old source quote, unresolved clock overlap | No stale quote may satisfy the strict event order. Ambiguous history cannot be treated as a successful fill. |
| X02 | 1.5 and 1.6 pip activation spreads, wider triggering quote after commitment | Admission allows the exact ceiling. The committed order remains exposed to later spread widening. |
| X03 | Multiple events at identical times, exact replay of a recorded event, conflicting duplicate or reversal | Preserve sequence. Exact redelivery is inert. Fail divergent replay without silently resetting. |
| X04 | Simultaneous attempts, overlapping origins, slot freed by a same-quote exit | One reservation or one trade, deterministic priority, no retry or same-event re-entry. |
| X05 | A buy gaps through both limit and stop on 900/915 | Fill 1080 then exit 898. Base net −$41.58 on 0.22 lot. Do not cap at the planned −$24.20. |
| X06 | Short stop reached by widening ask with unchanged bid, long target overshoot | Trigger short on ask. Settle long at the limit without an invented favorable equity peak. |
| X07 | Stop and target prices inside a single aggregate candle with opposite quote orders | Ordered tapes can produce different results. Bar-only evidence cannot choose the profitable path. |
| X08 | All four [cash examples](EXECUTION.md) with $25 budget | Base lots 0.22, 0.31, 0.16, 0.10. Adverse 0.21, 0.29, 0.15, 0.09. Recompute market distances under adverse slip. |
| X09 | Tiny allowance, volume just below one step, lot maximum, margin binds, diminished daily room | Never round up. One legal step suffices for a full exit. Decline nonpositive room and reject invalid quotes. |
| X10 | Partial fee booking at entry, full exit, rollover, executable open mark | Reserve projected costs separately. No double deduction of spread, exit fee, slippage or finance. |
| X11 | D holds across Wednesday UTC midnight, then target or normal stop | One triple debit of $0.90 on 0.10 long lot under base. Net +$80.20 or −$25.10 given no other financing. |
| X12 | Reference $10,000, floating equity $9,900, recovery to $9,970, restart and next UTC date | Latch at equality and cancel pending exposure. No new trade that day. Protect existing position. Recovery alone cannot clear the latch. |
| X13 | Reopening gap after a weekend and across a missed daily observation | Apply due financing once and use the pre-gap reference. Never reset to the lower post-gap mark first. |
| X14 | Restart after each formation, review, first visit, activation, trigger, pause, financing and final settlement | Full subsequent event stream and ledger match uninterrupted replay. No duplicate trade or rearmed used zone. |
| X15 | Broken checkpoint, changed data, changed clock or cost version, uncertain open state | Refuse restoration. Preserve original evidence and require unambiguous recovery before further risk. |
| X16 | Final protection and forced close on same quote, no eligible final quote, close in next partition | Existing protection has priority. Missing settlement remains unresolved. Never borrow validation data. |

## Comparison and research integrity tests

| ID | Input or intervention | Required observation |
| --- | --- | --- |
| V01 | Compare all historical control rules on identical invented prefixes | Native signal decisions agree. Explain and isolate differences in availability, remaining risk room, mark conventions and profile. |
| V02 | Recompute independently from fills, entry and exit fees, marks and financing | All cash, net, peak, drawdown and final account values reconcile before interpretation. |
| V03 | Apply the [four-parent comparison](BENCHMARKS.md) | A nets 40 and B nets 20 in invented units. Ranking by filled-trade average reverses the per-parent result. |
| V04 | Multiple fills in one thesis, profitable scratch label, zero fill, invalid input and absent adapter | No multiplication of trials. Exact net decides the win sign. Zero, unavailable and invalid remain distinguishable. |
| V05 | Protected-period overlap only in warm-up, missing M10, different funding clocks or a changed source after sealing | Reject invalid bounds or inconsistent histories before performance. Keep the failure and trials visible. |
| V06 | Full matrix, cash duplicate by profile, missing comparison and optional extensions | 64 planned primary cells. 48 candidate versus control and six within-family differences per partition/profile. No hidden substitution. |
| V07 | Joint bootstrap on identical, sparse, shifted and reversed daily accounts | Preserve date pairing and common indices. Zero variance is untestable. The nine prespecified slots stay in the correction. |
| V08 | Replay sealed study twice, compare candidate ordering, alter one future feature and a single receipt in separate tests | Exact repeatability on matching input. Unchanged earlier events under a future-only change. Version detection on modified evidence. |

## What the catalogue cannot certify

A simulated checkpoint does not establish broker reconciliation. Any future broker boundary must separately reject actual real, contest, disconnected and unknown modes even on misleading server names. Recheck demo status immediately before submission, including a deliberate switch after preparation. Test duplicate prevention, partial execution, rejected protection, delayed acknowledgement, uncertain restart, loss pauses and a disabled default independently. A read-only collector must never exercise an order path or change terminal settings, and no account identifiers may enter logs or evidence. Nothing in this catalogue enables deployment.
