# Acceptance catalogue before any historical run

[Research guide](README.md) · [Shared definitions](RULES.md) · [Timing](CLOCKS.md) · [Cash examples](EXECUTION.md) · [Study](STUDY.md)

**108 future checks.** This is a design, not a report of software tests. Use invented observations. For each case retain the expected event time, raw signal, first veto, live order state, executable side, quantity, equity and comparison state. Perturb one feature of an otherwise valid path unless stated. Run both directions, both costs and interrupted and uninterrupted delivery where applicable. Additional variants do not inflate the count. The [invented tape](WALKTHROUGH.md) supplies starting states, not the only valid fixtures.

## Shared decisions

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| Q01 | Prior close exactly on either third boundary, or flat range | No plan. Neither side can claim equality |
| Q02 | Reference high is touched at 16:01 before the next long date | Target spent even if price retreats before midnight |
| Q03 | Monday observation proposed as an ICT trade day, or a prior scheduled holiday | No corresponding new ICT plan. Preserve control accounts and calendar explanation |
| Q04 | New York 10:00 on 5 and 12 March 2026 | UTC 15:00 then 14:00. Johannesburg 17:00 then 16:00 |
| Q05 | Right neighbor of the apparent pivot ends at 08:30 | It cannot confirm the 08:30 snapshot. Use only the previously available set |
| Q06 | Equal neighboring highs or an outside candle qualifying as both pivot types | No tied high. Exclude the double center |
| Q07 | Latest J has no subsequent K, an older pair looks favorable | End morning-map routes. D, E and C remain independently evaluable |
| Q08 | A bid through J arrives in the unpublished pre-open bucket | Invalidate integrity even though a pivot from that same bucket is unavailable |
| Q09 | Ten comparison bodies, final one published just after M begins | Use the fixed ten once known by M evaluation. Do not move the sample backward |
| Q10 | Positive median 40, body 80, close on required quartile. Repeat with body 79 or zero median | First passes the strength tests. Other two fail |
| Q11 | Equal first and third wicks, then one-point separation on a directional triple | Equality is no gap. The one-point interval qualifies geometrically |
| Q12 | Same OHLC and different update order changes eligibility | Preserve different decisions when order is known. Uncertain order that matters blocks qualification |

## A · Raid and shift

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| A01 | Only higher-area contact, no strict J penetration | No A even though a public alternative could qualify |
| A02 | S closes beyond J after a strict raid and holds clear of K | Continue toward the later shift. Same-candle reclaim optional |
| A03 | K touched on S or broken before the raid | End A. Do not infer two separate bars |
| A04 | First shift after S is weak, next one strong | A rejects. A0 may take the first if its remaining conditions hold |
| A05 | First crossing in the fourth bar versus the fifth | Fourth can qualify within the time limit. Fifth cannot |
| A06 | M valid, N lacks a gap, later bar creates one | No replacement. With a valid N require close through K as well |
| A07 | Y retested exactly before N, or T touched before activation | No order. Preserve which event retired the opportunity |
| A08 | Invented P high 1300, N low 1340 | Order 1340 after N, not 1320. N itself supplies no fill |

## B · Retracement

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| B01 | First strong break without a raid or a gap | B can proceed even when A cannot |
| B02 | K wick only then a crossing close, or close already beyond on a bar opening beyond K | Wick alone does not consume B. The first crossing close with disallowed open fails |
| B03 | M retouches U then creates V | Reject even with apparently favorable final ordering |
| B04 | U = 1180, V = 1410. Mirror U = 1820, V = 1590 | First order 1267, second 1733 by directional rounding |
| B05 | Very small leg rounds to the origin or outside the permitted interval | Reject without clamping or choosing another depth |
| B06 | Price returns through X after M's first V but before its close | Already spent. A later second V does not reset the order |
| B07 | V extended after M, the original midpoint reached but 62% missed | B unchanged. B50-ICT may fill at its own level with its own risk |
| B08 | B50-ICT uses the half of the same leg | Waive the OTE band for this control. Never apply Mayne's unrelated B50 filter |

## C · Silver Bullet

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| C01 | Triple begins 09:55 and finishes 10:10 New York | Ineligible. A full 10:00 triple first finishes at 10:15 |
| C02 | First opposite gap then first aligned gap with no prior raid | Ignore the opposite one. Evaluate the aligned one |
| C03 | First aligned gap has 149 chart points of room, second has 200 | First consumes the attempt. Exactly 150 passes only the chart test |
| C04 | Valid geometry but less than 2R executable room | Reject even if chart room exceeds 15 pips |
| C05 | Third candle finishes at 11:00 or activation occurs at boundary | No new order there |
| C06 | Existing pending order first executable at 11:00 versus immediately before | Boundary touch expires first. Earlier fill can remain open |
| C07 | Morning stop, daily capacity intact and T unspent. Repeat after a target hit | Later independent window can qualify only in the first case |
| C08 | Delayed-window comparator has a pending limit or an open trade at 16:00 | Cancel pending first. Resolve existing protection then liquidate open risk |

## D · Judas Swing

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| D01 | Twenty consecutive M15 bars ending at midnight versus one unsupported opening | Complete reference eligible. Lost opening is unresolved |
| D02 | Midnight O equals either edge | No plan for D, no replacement print |
| D03 | Width exactly a quarter of prior range, then one point wider | First passes, second fails |
| D04 | Bullish plan takes the low first, later high then low | Wrong first breach. No restart |
| D05 | First high excursion then low in one bar | Allowed only with proved sequence after availability and valid final close |
| D06 | Long S recovers the low but closes at midnight open | Fails. Must close strictly above O and inside b |
| D07 | After S, bid leaves the interval before the decision then re-enters | Cancel. Do not take a later eligible-looking quote |
| D08 | Signal published at 05:00, or Asian high recycled as destination for a long | Neither valid. Require time to act and the separate original T |

## E · Power of Three

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| E01 | Use price at 08:30 as part of the earlier box | Reject aggregation. It belongs to the next interval |
| E02 | First boundary event before the box is final | No later reconstruction of a valid excursion |
| E03 | Opposite edge touched before or on the raid | Retire even if the adverse breach looks ideal |
| E04 | S finishes at 10:00 versus 10:15 | First may progress. Second fails the excursion deadline |
| E05 | Strong reclaim closes beyond opposite edge on S | No separate expansion and invalid S |
| E06 | A wick through the far edge followed by a weak first crossing close | Wick alone does not confirm. Weak close ends the attempt |
| E07 | After valid S a bid touches the adverse boundary again or a valid expansion loses its edge before entry | No order in either case |
| E08 | Modeled buy 1440, stop 1149 and target 2000, or a crossing bar ending 11:00 | Reject. 560 < 582 in the first case, no eligible time in the second |

## F · Breaker

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| F01 | Right intervening swing, wrong body color | No replacement candle. A may remain eligible |
| F02 | Correct K but its opposite edge overlaps J | Reject the block even if a later retest profits |
| F03 | Candle is a doji or K precedes J | Neither supplies the required intervening directional candle |
| F04 | Raid and later valid crossing with modest body, no gap | F can proceed independently of A's force and gap gates |
| F05 | K traded inside M and never again | No fill. Earlier approach belongs to formation |
| F06 | Post-close visit before activation | Missed even if a further visit would have worked |
| F07 | Return within four buckets on 1320 or reflected 1680 | Use exact edge and protection beyond Y. Do not substitute block midpoint or far-edge stop |
| F08 | A larger H4 block fails without J, K and S | No F. Keep separate from the larger reversal in Mayne C |

## G · Turtle Soup

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| G01 | Older H1 gap touched before 08:30, or only a new M5 gap appears | Neither supplies the required untouched older area |
| G02 | A nearer and farther eligible area both exist | Freeze nearest, ties to most recent. No substitution after bad contact |
| G03 | First quote through J lands inside the gap | Can start processing at once. No imaginary execution at the boundary |
| G04 | First quote jumps past the far edge | No safe decision or retroactive fill |
| G05 | Bid recovers J before gap contact or arrives there in a later bar | End the original opportunity |
| G06 | Bid visits near edge then escapes during processing | G misses. G-return can remain eligible on its separate conditions |
| G07 | S eventually makes a deeper low after fill | Keep original protection beyond the old gap. Do not use S's eventual low |
| G08 | On the invented purchase, first eligible recovery quote has ask 1240 | G-return buys at 1242 base, versus 1202 earlier. The same 1149 stop gives different size |

## H · Peer disagreement

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| H01 | Pound extends S low, EUR holds and A qualifies | Retain long. Require the original A order and deadline |
| H02 | Pound extends high, EUR holds on the mirrored sale | Retain short with the same A price |
| H03 | Peer only equals its S extreme | Timely negative. No rounding into a break |
| H04 | EUR also extends S, or A has no valid N | No H regardless of peer |
| H05 | Peer extends after N or only during S | Outside the comparison. Do not change the decision |
| H06 | Peer final 100 milliseconds after A, both clocks supported | Late, miss H. Never delay A |
| H07 | Missing peer observations or simultaneous messages with unproven order | Mark unknown and block the paired comparison |
| H08 | Previous H abstention leaves capacity when A is busy | Same raw opportunity can yield H-only funded entry. No raw H without A |

## X · Execution and state

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| X01 | Evidence final 08:50:01.000 and quote at 08:50:03.000 | Exactly two seconds is too early |
| X02 | Receipt time clears delay, source time does not | No activation on that update |
| X03 | Valid activation followed by bid-only touch of a buy limit | Keep pending until ask qualifies, cancellation or expiry |
| X04 | Spread 15 points versus 16 at decision | First may pass, second consumes attempt |
| X05 | Spread widens after valid activation and order actually fills | Honor fill. No retrospective spread rejection |
| X06 | Live limit crossed in a jump past protection | Fill at the limit and execute stop on the same observation with slippage |
| X07 | Objective overshot while holding | Pay the capped target. No equity spike from the skipped price |
| X08 | A sale, bid 1815 with ask widening to 1835 | Exit base at 1837, USD 23.92 loss at 0.13 lots |
| X09 | A buy and G buy both face bid 1100 | Base losses USD 34.86 and 44.40. No budget clipping |
| X10 | Recompute all ordinary stop and objective amounts | All 32 rows agree, including adverse costs and mirrored sizes |
| X11 | Equity 9901 versus UTC reference 10000 on A | One dollar daily room cannot buy minimum quantity |
| X12 | Equity reaches 9900 then recovers on that day | Pause latches through recovery and no new order. Retain protection |
| X13 | Required volume below minimum, exceeds margin, or is between steps | Floor and cap, reject unaffordable minimum, never round up |
| X14 | Stop and 16:00 close due on same quote | Existing protection first, settle exactly once |
| X15 | No qualified 16:00–16:15 closing quote | Keep unresolved exposure. Never report an on-time close |
| X16 | Duplicate message versus two genuine ticks sharing milliseconds | Ignore only proven duplicate, preserve genuine ordered events |
| X17 | Restart during processing or pending order expiry | Same decision time and expiry, one reservation, no renewed clock |
| X18 | Restart between fill and recorded exit with replay of last events | One fill, one exit, commissions exactly once, no lost protection |
| X19 | A comparison account carries through Wednesday midnight and a weekend | Wednesday triple, no weekend fee, no duplicate reset, retain gap risk |
| X20 | Broken clock mapping, missing state or unresolved margin intervention | Block new work, keep obligations visible and withhold qualification |

## V · Validity of comparisons

| ID | Input or perturbation | Required outcome |
| --- | --- | --- |
| V01 | Change future bars and terminal high | Earlier chart decisions, intent times and fills identical |
| V02 | A subset test against A0 and H subset test against A | All raw inclusions hold before funding. Shared orders match |
| V03 | Unequal timestamps or target across ostensibly matched H and A | Report first discrepancy, no inference about filter benefit |
| V04 | A genuine missed trade, an excluded holiday and a data outage | Zero opportunity payoff for valid miss, scheduled absence for holiday, unresolved for outage |
| V05 | Unchanged hourly control on an agreed invented tape | Reconcile native decisions and each intentional adaptation |
| V06 | Prior evidence accessed through a warmup or alternative archive | Ineligible. No relabelling as untouched |
| V07 | No fills, all scratches or no losses | Correct undefined rate or ratio, no synthetic perfect score |
| V08 | Sum daily outcomes including charges and final settlement | Match final cash change exactly, without double-counting carried positions |
| V09 | Shared observations and several accounts in one campaign | Keep common dates in resampling. No independent vote per label |
| V10 | Missing one primary test, others favorable | Keep 21 planned slots and disclose the untestable question |
| V11 | Search all windows or peer signs after validation | Exploration consumes evidence. No substitution for the declared policy |
| V12 | One policy passes numerical screens | No trading authorization. Require separate review of evidence, concentration and uncertainty |
