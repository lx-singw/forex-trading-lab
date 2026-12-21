# Decisions to review before implementing ICT

[Overview](README.md) · [Sources](SOURCES.md) · [Casebook](CASEBOOK.md) · [Shared rules](RULES.md) · [Study](STUDY.md)

When a chart is already complete, several reasonable labels can explain a successful trade. Before building any of them, two readers should be able to hide the outcome, agree on the first decision and explain the circumstances in which no trade exists. The eight labels are proposed research interpretations. They are neither an official eight-part list from Huddleston nor eight proven sources of return.

## 1. Choices most likely to change the results

| Decision | Proposed reading | Alternative and consequence |
| --- | --- | --- |
| Daily direction and destination | Fixed 00:00–16:00 New York reference, prior closing third, unspent extreme | A discretionary weekly draw, nearer equal highs or several competing gaps can choose a different side, more trades or an earlier exit. This assumption affects every account |
| Calendar | Tuesday through Friday with a complete reference weekday | Monday and holiday sessions need independent definitions. Dropping quiet or volatile observed days would bias the sample |
| Swing definition | Three published M5 bars, youngest eligible J then K before 08:30 | Wider pivots introduce delay. Choosing a swing visible only later can create an earlier opportunity that did not exist |
| [A](strategies/A.md) | Raid followed by a strong crossing, then an immediate completed gap | [Episode 24](https://www.youtube.com/watch?v=nv0ey5UyOmY&t=2139s) offers a higher-area route. A later gap inside a longer move can change the available price |
| [B](strategies/B.md) | 62% of a fixed wick-to-wick leg | The [primer](https://www.youtube.com/watch?v=Cg0-CFJOJvg&t=645s) also discusses 70.5 and 79. Body anchors and scaling change the question. A 70.2% test would come from a different interval |
| [C](strategies/C.md) | First fully contained, aligned gap, near edge, 15 pips and 2R room | A mandatory sweep, midpoint or alternative target changes which hour can qualify. The [time lesson](https://www.youtube.com/watch?v=tRq1hyGGtl4&t=681s) does not require an exit at the window boundary |
| [D](strategies/D.md) | Both Asian extremes taken in order, then a close through midnight | The [opening-price discussion](https://www.youtube.com/watch?v=xJMbva8SjzE&t=344s) also permits a less stringent reading. Entering below the range admits continuing declines |
| [E](strategies/E.md) | Fixed quiet hour, reference at 08:30, completed expansion before entry | A daily, weekly or afternoon interpretation changes the clock. Predicting the manipulation extreme after the day closes is unavailable |
| [F](strategies/F.md) | One intervening swing candle, its edge as the limit, protection at the raid | A body, a candle group, a later gap or a role change of the full higher zone gives a different order. The K edge equals the swing by construction |
| [G](strategies/G.md) | First violation reaches a fresh hourly gap and the market decision remains inside | A return through the level seeks confirmation. The original book's daily approach and ICT's later completed-failure usage each deserve their own protocol |
| [H](strategies/H.md) | Filter the A trade on EURUSD holding after S while GBPUSD extends its own S extreme | Reversing the instrument roles, testing the initial raid, comparing USDX inversely, or taking both legs are new questions |
| Management | Fixed protection, full objective, all ICT exposure due for closure from 16:00 | Partial profits, reduced risk or a moving stop can change drawdowns and account availability. A favorable entry result says little about those alternatives |
| Execution | Two-second processing, assumed full passive size at touched executable price and two cost profiles | Slippage, queue rejection, changing leverage and earliest available quote need independent support. Wider spreads affect more than a cash haircut |

## 2. Ambiguities that cannot be solved from the candles

- **News and calendar knowledge.** The [London avoidance lesson](https://www.youtube.com/watch?v=stK2gNqhLaM&t=76s) mentions conditions beyond a clock. This proposal does not filter individual releases, very large preceding ranges or runs of closes, beyond its explicit day and setup screens. An event-filter extension would need a dated, as-known schedule, scheduled versus actual release, currency mapping, severity, before and after boundaries, pending-order policy and a treatment of unscheduled events. Never delete the losing release after seeing the outcome.
- **Which swing did the lecturer mean?** Text does not always recover the exact cursor, anchor, chart scale or candle opening. Record both candidate readings and their earliest divergence. Preserve unknown as a valid answer. The [numerical case review](CASEBOOK.md) shows why even a transcript with exact-looking numbers needs a unit check.
- **Do the two feeds agree?** A futures continuous contract, dated contract and spot quote can disagree. Preserve construction, roll policy, bid versus midpoint, session and timestamp convention. A peer with a missing update is not evidence of resilience. [The clock specification](CLOCKS.md) covers the required availability tests.
- **What is being attributed?** H inherits A, the four controls remove or change one decision, and seven models share the same EURUSD target without using the peer. Even if the prior close alone selects a favorable group of days, the resulting returns might be attributed to several entry methods. A separate common-direction benchmark with matched dates and exits would be needed to claim the isolated value of the directional proxy.

## 3. Blind chart-reading exercise

1. Start from the [invented morning](WALKTHROUGH.md). Hide the right side. At 08:30 write the target, validity, J, K, old gap and earliest possible action for each branch. Mark event time and first availability separately.
2. Reveal S through the first G contact. Ask which price can set a stop now. A reader using S's eventual low is early. Reveal M. Record which accounts can already ask for an order, which still require N and why.
3. At N hide the GBPUSD publication. Write the A order and locate the missing fact for H. Then supply a timely extension, a timely tie and a late extension on three copies. Keep the EURUSD order unchanged wherever admitted.
4. Replay the A/F/B returns in adverse order, including one path with no return and one with a jump through protection. Compare recording a missed trade, invalid history and a funded loss. Repeat with the mirrored bid and a newly constructed ask.
5. On the three separate days classify time windows, opening references and targets without drawing the final highs or lows. Change one interval end to the deadline. Protect anything already filled and discard stale instructions.
6. Review independent annotations. Count agreement on side, abstention, anchor identity, causal order, activation time and price separately. Resolve disagreement with the first known fact, never with the eventual profit. Record amendments and their effect on every other chapter before approving a rule.

## 4. Conditions for proceeding

This research stops before implementation. Preserve each source and uncertain interpretation for review. A later build would begin with the [synthetic catalogue](VERIFICATION.md) and control parity, then require separately qualified data and a frozen [study plan](STUDY.md). No qualifying calendar or source is assumed. Preserve the lab's existing trading restrictions and untouched evidence. A favorable historical result cannot itself authorize broker connectivity or real-money orders.
