# IE-B · Engineered liquidity and inducement

[Research guide](../README.md) · [Common event definitions](../RULES.md) · [Worked tape](../WALKTHROUGH.md) · [Study plan](../STUDY.md)

**Does a second visible defense of the prospective trap make a meaningful difference?** This is the component most at risk of becoming a hindsight story. A buy setup can look persuasive for several minutes, break down and rally again. That sequence might draw buyers in twice. It could equally reflect ordinary two-way trade near support.

## Reading the public teaching carefully

In the [first Chart Fanatics interview around 09:28–11:37](https://www.youtube.com/watch?v=DAnXM7C16h0&t=568s), a reaction near an apparent buying area can attract more buyers and leave another reason for price to trade lower. The account also needs an opposing objective for the eventual purchase. In the [host's short illustration](https://www.linkedin.com/posts/chartfanatics_chartfanatics-trading-liquidity-activity-7483422728721534976-iOAS) price moves beyond a high, retreats and forms an internal low before another upside run provides an entry. [Inter Equity's NQ lesson](https://www.youtube.com/watch?v=aKoGbAe-xTE&t=442s) cautions against buying mechanically on the first apparent sweep and describes a reaction that can create a further reference.

Three ideas often get bundled together.

1. **An attractive entry.** A visible level holds or price breaks a swing. Someone could reasonably trade that appearance.
2. **An exposed position.** The person might put a protective order near a reference point. This is a conditional explanation. A price bar cannot verify the order.
3. **A trap.** The reference is breached. A profitable reversal afterward is a possible outcome. Requiring that profit before labelling the breach a trap would select winners by construction.

A move down can simultaneously stop out early buyers and invite new sellers. Marco may view those prospective sellers' stops higher up as a destination. The [EURUSD demonstration](https://www.youtube.com/watch?v=PoONcoyUVAI&t=46s) makes that two-sided reading particularly clear. Our fixed T is already known before the event. A later attractive high cannot replace it.

## Which version this chapter isolates

[IE-A](A.md) already requires evidence of inducement. IE-B asks whether a **further reaction**, completed after the smaller break, is worth waiting for. No public lesson establishes the quarter-distance band, the required close or its universality. They are reproducible lab approximations of how convincing a level might look beforehand. An apparent second defense and a literal second sweep are different observations.

Start with the same origin, K, L, I, target T and invalidation Y as A. At the publication of I calculate the integer distance D = abs(K − L) in points. The reaction band has width b = floor(D / 4). Require b of at least one point. Never expand it for small examples. Select the first eligible F satisfying every condition below.

| Test | Buy | Sell |
| --- | --- | --- |
| Chronology | F starts at or after I ends, publishes after I, and is known strictly before U | Same |
| Price approaches the pullback level | Low of F in the closed interval [L, L + b] | High of F in [L − b, L] |
| Demonstrable recovery | Close strictly above K | Close strictly below K |
| No prior trap | No bid below L since the pullback center | No bid above L since the pullback center |
| Entry event U | First bid strictly below L after F | First bid strictly above L after F |
| Decision | First eligible delayed quote still below L, then apply A's purchase terms | First eligible delayed quote still above L, then apply A's sale terms |

A candle can touch L exactly. It cannot trade one point past it and then count as a successful defense, even with an impressive closing recovery. A bar which reaches the band and closes at K falls short. A later complete bar can still qualify until U or expiry. An additional F never extends the deadline or changes the price levels.

Use a full bar that starts with I already known, allowing publication on the same boundary only if it precedes the first quote of F. This excludes a supposed defense partly observed before I. A complete bar where the low and high suggest a defense but the publication arrives with the trap cannot be used. Track the first qualifying bar and any additional reactions for description only. No stronger signal or extra position results.

**The trade is still at U.** There is no larger size for a more convincing pattern. If no F is present by U, B records a missed or declined parent and the search ends. When both accounts are available the execution details are identical to [A](A.md), including 3R of gross room, the one-point boundary buffer, executable sides, no scale-in and a single final target. B is an entry filter, with no trailing exit disguised as extra evidence.

## Worked purchase and sale

Use [the common example](../WALKTHROUGH.md). D is 80 points so b is 20.

- **Long.** K is 1180 and L is 1100. After an initial close at 1186, a later bar drops to 1112 and closes at 1184. A further drop below 1100 has the added evidence. The first eligible purchase is 1108, stop 999 and objective 1600 under base costs. If that bar had stopped at 1121 instead, B would pass while A could still buy.
- **Short.** K is 1420 and L is 1500. After a close at 1414 an additional bar rises to 1488 and closes at 1416. A later rise above 1500 qualifies. The example sells at 1502 with ask protection at 1611 and ask target 1010. A high of 1501 on the proposed defense bar would instead trigger U too early. Waiting for the close to label it a defense would use future information.

Extra near-miss tests matter. At 1100 and 1120 the long band includes equality. A close of 1180 does not count. For D of 79 the width is 19, so an excursion twenty points away no longer qualifies. These edge decisions quantify how fragile a visually obvious pattern might be to rounding. They are not results.

## Separate illustration of the double-sweep reading

Suppose the old high is 1500. Price reaches 1510, drops to 1450, rallies to 1512, then falls. The two pushes through the old high and the intervening decline are observable. The host's example makes the second push interesting. That information alone does not prove a prior lower target, a complete break, a qualifying F or an executable short. Counting the second push as a fresh setup after a losing trade would introduce a second bet.

For a future **descriptive** count, keep E and Y from the first large move and report whether the smaller trigger also recrosses E, and whether it breaches Y. The latter kills an unfilled lab plan. A variant that waits for two independent raids of exactly the same old level, relaxes Y or allows re-entry would require separate levels, event order, risk budget and new validation. It is excluded here. This distinction prevents the most vivid illustration from becoming an unsupported claim that Marco always requires two sweeps.

## Assessing incremental value

B cannot improve the price of a shared, equally funded entry. Its only direct advantage is selectivity. F changes the available sample, volatility, waiting time, persistence and possibly session. Even if conditional win percentage increases, the total policy can lose by excluding the largest winners. A stronger earlier reaction could also consume the remaining move to T before entry.

For each A opportunity, freeze F status before U. Report A outcomes with F and without, plus no-sweep origins, invalidations, policy abstentions and capacity differences. Compare matched equity increments after costs using common dates, including zeros. Separate how much of the difference arose because B was free for a later signal. A later trade does not become a missed A fill unless A actually had the opportunity and capital.

Counterevidence includes persistent continuation after the breach, gains explained entirely by reduced exposure, lower net performance than A or an apparent benefit dependent on a single spread regime. Even a positive result cannot identify intent. The [evidence review](../EVIDENCE.md) discusses why a sequence of reactions may arise without anyone deliberately engineering it.
