# ICT-E · Power of Three

[Overview](../README.md) · [Sources](../SOURCES.md) · [Published examples](../CASEBOOK.md) · [Shared rules](../RULES.md) · [Execution](../EXECUTION.md) · [Worked prices](../WALKTHROUGH.md)

**Can an opening range, a false excursion and evidence of expansion be recognized early enough to trade what remains?** Power of Three is often used to describe a finished candle. A lab needs an observable point of commitment before that candle is complete.

## Three phases with different evidence

[Episode 9 of the 2022 mentorship](https://www.youtube.com/watch?v=iZLXnNiZm_s) discusses accumulation, manipulation and distribution alongside the New York afternoon. [The 06:01–06:29 passage](https://www.youtube.com/watch?v=iZLXnNiZm_s&t=361s) emphasizes an opening reference and interest in 08:30 in that example. The [indexed text](https://lilys.ai/en/notes/140958) helps locate the use of the opening print. The need to identify the exact closing price is distinct from forming an expectation for the direction of expansion. [Episode 21](https://www.youtube.com/watch?v=kmVXVJE08eQ) and [the casebook](../CASEBOOK.md) illustrate the wider context.

The published illustration concerns futures. EURUSD is already trading at 08:30 New York. The lab uses that timestamp as a reference for a proposed experiment in an already trading market. Earlier quiet activity is observable. The next price movement is observable. The identity and intent of participants and the day's final high and low are unknown. Here distribution means expansion toward the objective, including an upward move.

| Phase | Prospective evidence | A plausible competing account |
| --- | --- | --- |
| Accumulation | Small pre-reference range | Low participation or ordinary consolidation |
| Manipulation | First adverse excursion and close back inside on the favorable side of the opening bid | News, spread widening or a genuine breakout that briefly retests |
| Distribution | Subsequent forceful close beyond the other edge | Continuation that has already consumed most of the opportunity |

## A narrow, bidirectional test

- **Prepare.** Use the shared daily plan. Let a and b be the lowest and highest bids across the four complete M15 candles starting 07:30, 07:45, 08:00 and 08:15. Use New York local time. Require positive width at most a quarter of the reference session's range. Require T strictly beyond b for longs or below a for shorts. Let O be the first bid at the 08:30 reference, strictly inside the interval. The first breach cannot precede full availability of the range and O.
- **Observe the first excursion.** Between 08:30 and 10:00, buy plans require the first strict breach below a. Sales require it above b. If the other edge is touched first or at any time in that excursion candle, retire the idea. Require S, the bar of the excursion, to finish by 10:00 and close in (O,b) for a buy or (a,O) for a sale. Store Y as S's low or high. This excludes two-sided bars and recoveries that never regain the reference. A second raid gets no second chance.
- **Observe a separate expansion.** In the next four complete M15 bars use the first close strictly above b for buys or below a for sales. Require a directional [strong bar](../RULES.md) opening at or behind that boundary. A weaker first close uses the turn. Prior wicks toward the objective may extend beyond that boundary. From S's end through the decision, no bid may revisit the adverse edge or pass it and T must remain unvisited.
- **Act.** On that expansion's publication plus the common processing allowance take the first eligible market opportunity, within the next M15 bucket and strictly before 11:00. Require every bid from the expansion's end through the decision to remain strictly beyond the crossed edge toward T. A bar ending at 11:00 is too late. Use protection beyond Y and the full T, requiring at least 2R gross from the modeled fill. Close any survivor under the common 16:00 rule. No hindsight entry at O.

## From a small range to an expensive purchase

A morning box is [1200,1350] and O is 1280. Price falls to 1150, then closes back at 1300. A later M15 bar opens at 1300, trades between 1290 and 1410 and closes at 1400. The preceding ten bodies have median 40. The new body is 100, exceeding 80. The top quarter begins at 1380. With 1400/1410 available, the base fill is **1412**, protection **1149**, objective **2000**. There are 588 points available for 263 at risk before fees.

The reflected box is [1650,1800], O = 1720. A rise to 1850, close at 1700, then strong fall through 1650 to 1600 permits a sale at **1598** from 1600/1610. Stop **1861 ask**, target **1010 ask**. The planned distances match the long because both are market orders on the same assumed spread.

If instead the confirmed purchase price reaches 1440 with the same stop, the distances become 291 and 560. The direction might prove right and this version must abstain. Count how often a larger body helps identify expansion yet disqualifies the trade.

## Distinguishing the closest proposals

[D](D.md) calls for the other side **before** the adverse excursion. E disqualifies that order of events relative to its own box. [Mayne E](../../trader-mayne/strategies/E.md) needs the far edge still available as a destination. This E requires price already to have closed beyond it. [JeaFx C](../../jeafx/strategies/C.md) tests a slowing approach to a nested area on M10, independent of 08:30. The same broad description can produce all three stories.

Compare behavior around scheduled events using only calendars known beforehand and separately budgeted analyses. An 08:30 reaction could be a release effect. Cases without adequate room, wide spreads and the handful of days driving P&L belong in the first results table.
