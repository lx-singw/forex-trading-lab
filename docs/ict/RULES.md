# What was knowable when the order became possible?

[ICT research](README.md) · [Source map](SOURCES.md) · [Clock and data requirements](CLOCKS.md) · [Execution](EXECUTION.md) · [Invented tape](WALKTHROUGH.md)

**Draft interpretation for review.** These definitions combine public examples into reproducible questions for EURUSD. They give each proposal one decision at each fork. The clock, trend proxy, pivot widths, exact candles, room tests and management choices belong to this proposal unless the chapters attribute them explicitly. An example that the rules reject can still be a perfectly legitimate discretionary example.

## 1. Read the language before reading the chart

| Phrase in the lessons | What a reviewer can actually mark | What cannot be recovered from that mark |
| --- | --- | --- |
| Buy-side or sell-side liquidity | A prior high or low still available under a specified test | Outstanding orders, participant identity or motive |
| Draw on liquidity | A named, unvisited reference in the intended direction, selected before the triggering event | Whether it will trade, which competing reference a teacher might favor |
| Dealing range, premium, discount | Two frozen extrema, above and below their arithmetic midpoint, equality neutral | Fundamental value or a unique swing scale |
| Stop raid | First strict excursion beyond an intact extreme | That stops actually executed or a reversal is due |
| Displacement | Unusually large directional body with a strong close | An institutional trade, discontinuity in the tape or cause |
| Market structure shift | First opposing close through a specific, previously identified intervening swing | A permanent trend change |
| Fair value gap, FVG | A strict space between the wicks of the first and third candles | An empty order book. The middle candle can trade throughout that space |
| Consequent encroachment | Midpoint of the specified interval | A required trade price for every model |
| Breaker | An intervening swing candle whose prior role changes after a raid and a break through it | The losses or subsequent orders of prior participants |
| Accumulation, manipulation, distribution | A measured range, an excursion and a possible move the other way | Deliberate manipulation, inventory or knowledge of the terminal high and low |
| SMT | A second market extends a reference while the first does not, on synchronized evidence | A stable relationship or proof that the second market caused the first to move |

[Teaching examples](CASEBOOK.md) and [independent research](EVIDENCE.md) supply different kinds of evidence. Record the path even when its proposed explanation cannot be verified.

## 2. One daily plan

Use [the specified New York calendar](CLOCKS.md). Study Tuesday through Friday. Use only the prior civil weekday's **00:00 to 16:00** scheduled interval for the directional proxy. Call its bid high H, low L and last bid Z. Require positive range. At 16:00 plus confirmed availability record the following, before reviewing the next setup.

- **Buy plan** if `3 × (Z − L) > 2 × (H − L)`. The chart objective T is H.
- **Sell plan** if `3 × (Z − L) < H − L`. T is L.
- All other cases including equality give no plan. No alternate direction that day.

Record bid contacts with T starting at 16:00 of the reference day, including quotes arriving while the prior bar awaits publication. A touch or passage spends the objective for every later setup on that plan. For a buy this means bid ≥ T and for a sale bid ≤ T. A closure may separate valid quotes, but do not draw a path through it. An opening past T suffices. Require the plan known before 19:00 on the reference date. The new plan cannot excuse a lost objective on the preceding one.

This uses a prior-session extreme and close as a common approximation. ICT also discusses older extremes, equal highs or lows, gaps, different sessions and changing destinations. The proxy deliberately excludes days a discretionary reader might trade. Its frequency, failures and shared exposures belong in the results. Reaching T earlier in the original reference interval created the extreme and does not spend tomorrow's objective.

### The decision tree

| Path | First observation after planning | Next necessary observation | What can first become actionable |
| --- | --- | --- | --- |
| [A](strategies/A.md) | 08:30 map and raid | Strong shift and new gap | Return to the near edge |
| [B](strategies/B.md) | Same map, raid optional | Strong break defining a move | Retracement to 62% of that move |
| [C](strategies/C.md) | One of three specified hours | First aligned gap, enough room | Same-hour return to its near edge |
| [D](strategies/D.md) | Asian range and midnight open | One side then the other, recovery through the open | Next market opportunity |
| [E](strategies/E.md) | Quiet hour and 08:30 reference | Failed adverse excursion then expansion | Market after a separate range break |
| [F](strategies/F.md) | 08:30 map with the right intervening candle, then raid | Close through the intervening swing | First return to its edge |
| [G](strategies/G.md) | 08:30 map with a pre-existing hourly gap beyond the level | Undercut or overshoot reaches that gap | Market during the excursion |
| [H](strategies/H.md) | Same A plan and an independently clocked peer | A plus a divergence known by A's signal publication | Exact A order if admitted |

A, B, F, G and H share a chart reference. They do not share an account, a reservation, or permission to infer a missing observation. C, D and E do not need that reference. A filled earlier account never becomes an extra entry criterion.

## 3. Freeze the morning map

All bars here are M5 bid bars. Use the interval from 06:00 inclusive through 08:30 exclusive. The decision snapshot is taken **strictly before 08:30**. Restrict candidate pivots to centers with all three candles inside this interval and published before that instant. A pivot high has a center high strictly above both adjacent highs. A pivot low has a center low strictly below both adjacent lows. Equal extremes do not qualify on that side. Exclude a center that would qualify as both high and low. The last candle ending at 08:30 cannot yet confirm anything. Record the complete pre-open tape independently, even for a candle whose finality arrives later.

For a purchase, identify the latest confirmed pivot low J. Then take the latest confirmed pivot high K **after** that low, with K > J. For a sale use the latest pivot high J and subsequent pivot low K with K < J. One candle cannot supply both. If the latest J has no following K, retire. Never search back to a more convenient pair. K must be strictly between J and T. The center of K is a particular candle, not a group chosen after the event.

From just after J's center candle until 08:30 no bid may have strictly passed J in the adverse direction. From just after K's center candle no bid may have strictly passed K toward T. Equal retests do not break either reference. Require the last pre-open bid strictly between J and K. Use the observed quotes from published and still-forming bars for these integrity checks. A late correction is a data defect, not permission to select a new pair. Once fixed, recalculated swings never move these references.

### The first move decides

Beginning at 08:30 observe through **strictly before 10:30** for a raid. For a buy the first bid below J is the raid and the M5 candle containing it is S. For a sale require a bid above J. A touch alone does nothing. In A, F, G and H a bid strictly through K toward T before this raid ends that route. B instead allows a break without a raid. G can act inside S without knowing how S closes. In G, K reached toward T after the raid but before the order also ends the opportunity.

In A, F and H require S to remain strictly on the original side of K throughout, with its adverse extreme Y through J. A close back through J is optional. If the same candle takes K or even touches K, discard this shift route. There is no retry. After S require all subsequent bids strictly safer than Y until a pending order goes live. For a buy that means above Y, for a sale below. Separate rules govern protection once live. A revisit through J that holds Y need not fail.

Among the **next four M5 bars** select the first close strictly beyond K toward T, named M. A prior wick without a qualifying close after S is allowed. M must open at or behind K in the direction of the move. No second attempt on a weak first close. A and H require strength. F requires the directional crossing, but no minimum relative body. B has its own search beginning at 08:30. Require the complete evidence, activation and any passive fill for these morning accounts before **11:00**. G has its own earlier cutoff.

## 4. Strength and gap geometry

A strong bullish M has close > open, high > low, and closes in the top quarter of the full range, including its boundary. For a sale reverse body direction and require the bottom quarter. Compute the median absolute body of the ten immediately preceding complete bars on the same grid, averaging the middle pair. Require a positive median and body **at least twice** that median. No wick-only shift. Select the ten scheduled identities before M. Check their published values once M is final, with no skipping, replacing missing bars or using M in its own benchmark. E applies the same definition to M15. A structural crossing is a separate requirement.

For three successive complete bars P, M, N in order, require a directional middle body. For a bullish gap require `low(N) > high(P)`. Its lower edge is high(P), its upper edge low(N). For a bearish gap require `high(N) < low(P)`. Its lower edge is high(N), its upper edge low(P). One point is sufficient, equality fails. The **near edge** is the upper boundary for a buy reached from above and the lower for a sale reached from below. Never infer that a retracement during N could have filled an order made from N. A gap is knowable only when all three bars have published.

- A and H center the gap on the actual first shifting M. P can be S. N must also hold Y and close on the trade side of K. Discard a missing or wrong gap. No search for a later one.
- C considers the earliest complete aligned formation entirely inside a window. It does not impose the relative-strength test on M. More opportunities here help measure the effect of the simpler setup.
- G uses a different, older H1 gap observed before the raid. New M5 evidence cannot qualify a prior entry. For G require no bid touch or jump past the near edge after the third bar until 08:30 exclusive. From 08:30 inclusive the first contact can trigger G and spends the gap for all later attempts.
- F and B use no required gap. The presence of one is logged, never used to reclassify the first break.

## 5. Commit once, then follow the actual quotes

A passive order expires at the **end of the fourth following full scheduled M5 bucket after its signal candle**, or the branch cutoff, whichever is earlier. Number the bucket immediately after that candle as one, including the processing delay within it. A and H signal on N, B and F on M. C uses its window alone. A market decision must occur inside the immediately following same-grid bucket for D and E, subject to earlier cutoffs. G is triggered by an actual quote. Late evidence never moves a deadline.

A clock deadline is exclusive for new work, including pending fills. Any visit to T before commitment retires the opportunity. Also apply [price priority, missed orders and live obligations](EXECUTION.md). No rules consume an outcome from an unfinished bar. Record every raw event despite another account being busy. Keep the first reason for rejection and any simultaneous reasons. A missing market observation remains unresolved. It cannot be counted as a disciplined rejection or an uneventful period.

For traceability save the versioned feed, clock and price grid, side, date, original bar and quote identities, pivot and publication times, gap boundaries, opening references, exact decision evidence, expiry, order identity, costs, risk, fill, protection, settlement and abstention. This is a research record with no broker login, credentials or account identifiers. Use the [worked paths](WALKTHROUGH.md) and [acceptance catalogue](VERIFICATION.md) to challenge these definitions before any build.
