# IE-A · Da Vinci

[Research guide](../README.md) · [Common event definitions](../RULES.md) · [Worked tape](../WALKTHROUGH.md) · [Order model](../EXECUTION.md)

**Does waiting for the market to draw traders into one side before it takes their reference level improve the result over taking the sweep alone?**

## What Marco is teaching

The [Da Vinci interview](https://www.youtube.com/watch?v=T_djSNBmV00) is the source for the name. The sections on [entry](https://www.youtube.com/watch?v=T_djSNBmV00&t=797s), [failure](https://www.youtube.com/watch?v=T_djSNBmV00&t=1320s) and the [short example](https://www.youtube.com/watch?v=T_djSNBmV00&t=1491s) should be read together. [Chart Fanatics' recap](https://www.linkedin.com/posts/chartfanatics_chartfanatics-trading-liquidity-activity-7482335529808625664-WzzB) separates the larger directional case from the smaller trigger. The interview also includes gold, Nasdaq and [USDJPY](https://www.youtube.com/watch?v=T_djSNBmV00&t=3880s). We cannot infer an EURUSD success rate from that mix.

The [earlier explanation from 08:19](https://www.youtube.com/watch?v=DAnXM7C16h0&t=499s) makes the logic concrete. An attractive long setup can hold briefly. A buyer who enters on that reaction may put protection below the low. Marco looks underneath it for his own opportunity, provided he can already explain why price might travel toward a specific high. He also describes selling toward such a low from above in some circumstances. Those two trades have different objectives and invalidations. This chapter tests the former only, with the directions mirrored for sales.

A popular simplification is to buy every new low or sell every new high. That drops the hardest part of the decision. Which low belongs to a coherent bullish plan? A larger excursion and recovery supplies the lab's directional assumption. A confirmed opposite pivot provides an objective. A break of a smaller swing supplies evidence that early traders had a reason to participate. Taking their pullback level supplies timing. The claim about participant positions remains an inference.

## What exactly would be tested

All numerical choices below are prospective. Marco does not specify a universal H4 and M15 pair, strict pivot widths, six hours or our quote delay. The [independent Da Vinci interpretation](https://blog.pickmytrade.io/marco-trades-da-vinci-strategy-liquidity-setup-explained/) also distinguishes a manually judged directional idea from a mechanical signal. Its manually selected levels and close filter would be different experiments.

| Decision | Long | Short |
| --- | --- | --- |
| Prepare before the outer move | Save untouched H4 low E and high T | Save untouched H4 high E and low T |
| Set direction | H4 trades below E to Y and closes back above E | H4 trades above E to Y and closes back below E |
| Establish the smaller reference | First M15 pivot high K followed by pivot low L above E | First M15 pivot low K followed by pivot high L below E |
| Require participation I | A later closed M15 candle above K | A later closed M15 candle below K |
| Take the first trap U | First later bid strictly below L | First later bid strictly above L |
| Attempt | At the delayed decision quote still below L and above Y, buy at ask plus slip | At the delayed decision quote still above L and below Y, sell at bid minus slip |
| Plan exits | Stop one point below Y, objective T | Stop above Y and objective at T, both translated once to ask |
| Abstain | No intact objective, no break before U, no fresh quote, a return across L before decision, or inadequate room | Mirror exactly |

[Common rules](../RULES.md) decide ties, first-pair selection, publication and expiry. The first sweep completes the question. No discretionary second signal follows a rejection. Require at least three initial gross stop distances to the available exit, including the modeled entry price. The [masterclass outline](https://www.chartacademy.com/masterclass/liquidity-trading-system) motivates the threshold. Requiring 3R of room differs from taking profit at 3R. The chosen exit stays at the pre-existing target.

## Why enter on the sweep?

The [YM discussion around 46:33](https://www.youtube.com/watch?v=DAnXM7C16h0&t=2793s) describes a preference for acting as the relevant high gives way. That is a different decision from waiting for a completed rejection candle. The quote may travel through the level and return before an order can arrive. Our rule counts that missed opportunity against the policy. It also admits the uncomfortable case in which the trade fills while the decline is accelerating.

For a long the trigger is the bid, while a buyer pays the ask. A bid below L can still lead to a fill above L. Keep that outcome and expose the slippage and spread separately. Changing to an ask trigger only after inspecting these cases would change the model. A late close above L followed by a new entry would test confirmation. It is deliberately excluded from this first comparison.

## Two invented decisions

Prices here are integer points above 1.10000. The full [chronology](../WALKTHROUGH.md) shows how the levels are available in time.

- **Purchase.** E is 1060. Y is 1000. T is 1600. A smaller pivot reaches 1180 and the pullback makes 1100. A later close of 1186 supports the proposition that the rally looks convincing. The bid then falls to 1099. At the first timely decision quote of 1096/1106, base slippage makes the entry 1108. Stop 999 gives 109 points of gross risk, while 492 points remain to T. A second entry at the deeper block is prohibited in this account.
- **Sale.** E is 1540. Y is 1600. T is 1000. The smaller low is 1420 and pullback high is 1500. A close at 1414 precedes a bid of 1501. With the decision quote at 1504/1514, modeled sale is 1502. Protection at 1611 and an ask objective at 1010 give the same 109 and 492 points. If only the ask had crossed 1500 originally, the bid trigger would still be missing.

A close at exactly K followed by an undercut is a useful counterexample. S may act. A cannot. A wick through K, a recovery after U or the prior day's similarly shaped pattern offers no substitute. A move reaching T during the wait exhausts the premise.

## What would distinguish this from the other models?

- **Against S**, both use L, Y, T and the same market instruction. On raw events shared by both, differences in fills require an account constraint or an error. A can help by passing on poor events or freeing capacity. Compare skipped winners as carefully as skipped losses.
- **Against [B](B.md)**, one convincing break is enough for A. An extra observed defense would strengthen the story but A must already be registered. Reclassifying A in hindsight creates a selective sample.
- **Against [C](C.md)**, A can capture a shallow breach which never reaches a block. It can also pay much more for the same objective. A severe runaway decline can stop both.
- **Against [JeaFx C](../../jeafx/strategies/C.md) and [ComLucro C](../../comlucro/strategies/C.md)**, neither measured slowdown, later reversal close nor a new gap is required here. The proposed IE-A action could happen while both alternatives are still observing.

## What would count against it

An identical or worse after-cost outcome than S despite lower participation weakens the case for requiring I. A gross advantage disappearing at executable prices would indict the entry assumption. Gains confined to one news release, an unrepeatable spread regime or a single reused teaching example warrant a separate explanation. An improvement over S with negative absolute performance still loses to remaining flat. Tiny samples leave the claim unresolved.

Review the [casebook](../CASEBOOK.md), [independent evidence](../EVIDENCE.md) and [study plan](../STUDY.md) before treating a persuasive chart as a repeatable research opportunity.
