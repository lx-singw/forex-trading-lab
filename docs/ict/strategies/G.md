# ICT-G · Turtle Soup

[Overview](../README.md) · [Sources](../SOURCES.md) · [Published examples](../CASEBOOK.md) · [Shared rules](../RULES.md) · [Execution](../EXECUTION.md) · [Worked prices](../WALKTHROUGH.md)

**Is there any benefit in acting during a violation before price has proved the breakout false?** This chapter deliberately allows the painful case of buying into a decline that never recovers.

## Recover the provenance first

The title has a history outside ICT. The publisher's [Street Smarts listing](https://store.tradingmarkets.com/products/street-smarts-immediate-download-selected-by-technical-analysis-of-stocks-and-commodities-magazine-as-one-of-the-classics-for-trading-books-written-in-the-20th-century) should be read alongside [TradingMarkets' 2003 account](https://tradingmarkets.com/recent/How_To_Use_TMs_Indicators_The_Turtle_Soup_Plus_One_Lists-665446). The latter distinguishes the base pattern from Plus One despite the heading. Its base long illustration uses a new twenty-day low, a prior low at least four sessions earlier and a same-day buy stop several ticks **above** the old low after penetration. Initial protection is placed below the day's low. Reverse the sides for sales. A separate next-day version has different timing. Those futures rules cannot simply be transplanted into a five-minute spot FX chart.

Huddleston discusses the influence of Laurence Connors and Linda Bradford Raschke in [Month 12 around 30:20](https://www.youtube.com/watch?v=Oec_0NM_OeY&t=1819s) and in an [archived conversation](https://ictarchivist.com/2022/06/18/cuz-you-cant-eat-your-pnl/) with [indexed text around 1:21:42](https://edgeofict.com/learn/mentorship-2022/cuz-you-can-t-eat-your-p-and-l). At [42:46 in Episode 38](https://www.youtube.com/watch?v=36184dDAqtM&t=2566s), an undercut, retracement and discount gap can coexist. The [episode notes](https://edgeofict.com/learn/mentorship-2022/2022-ict-mentorship-episode-38) allow the reader to locate the alternatives. There is no single mandatory weekly close or twenty-day clock in that illustration.

[A later discussion from January 2026](https://www.youtube.com/watch?v=1X0A-Lgf9RY&t=1901s) also uses the name for a completed failure followed by gap analysis. That label can only be assigned later. The lab chooses one **intraday anticipatory** interpretation. The price beyond J must enter an already marked higher-timeframe area. The order must be possible before knowing the eventual low or high of the sweep. Calling an excursion a failure only because it later won would remove the primary risk from the sample.

## Build the older area without looking ahead

1. Use the same T, J and K as [A](A.md). At 08:30 inspect H1 gaps with the third bar ending from 00:00 through 06:00 inclusive that morning, already published. Require the full three bars to be continuous. Use [the shared geometry](../RULES.md), no extra force test. A purchase needs a bullish interval [a,b] with b < J. A sale needs a bearish interval with a > J.
2. Require the entire area beyond the relevant half boundary of the reference session. For a purchase require L ≤ a < b < (H + L)/2. For a sale require (H + L)/2 < a < b ≤ H. From the end of its formation to 08:30 require all subsequent bids strictly above b for a purchase or below a for a sale. The formation candle's own boundary is excluded. Choose the nearest eligible gap to J, ties to most recent completion. Never change it after 08:30.
3. As in A, a prior break toward T through K ends the route. Start on the first strict breach of J from 08:30. For a purchase take the **first** bid at or below b, for a sale at or above a. Contact can be the initial breach quote or later in that same M5 bar S. A return to or through J before contact, a jump past the far edge or no contact within S ends the attempt. No second gap.
4. Make one market decision strictly after contact and processing, still inside S and before 10:30. From contact through decision require every bid in (a,b] for buys or [a,b) for sales. A favorable escape before the decision is a miss. Require protection beyond a for buys or b for sales. The slipped buy may be above b because the zone is read on bid. Log this. Use full T and the common 2R gate.
5. Do not require a later close through J, a new gap, displacement or a confirming K break. S is unfinished at entry. Its eventual extreme cannot supply the initial stop. No later cancellation based on how S closed. Existing protection and time exit govern the live obligation.

## One rushed entry and a slower alternative

Suppose the prior range is [800,2000]. An already formed untouched hourly gap is [1150,1200], wholly below the midpoint 1400. J = 1220. Bid falls through J, reaches 1195 and remains inside. With a delayed quote of 1190/1200, the base purchase is **1202** with stop **1149** and T **2000**. That is 53 points of gross risk. A later ask under 1200 is irrelevant to this market decision. A first quote below 1150 instead would not supply a fill at the skipped boundary.

On the mirror chart the reference range is [1000,2200], gap [1800,1850], J = 1780. A delayed 1810/1820 gives a base sale at **1808**, stop **1861**, target **1010**. A spread jump can stop that short even without another bid high.

The [recovery comparison](../BENCHMARKS.md) uses the same old gap and contact but waits for a quote beyond J in the intended direction. It is an intraday control inspired by the difference in timing. It is not a historical replication of the book. [Marco A](../../inter-equity/strategies/A.md) also acts during a breach but requires an outer recovery and a smaller participation break. [Mayne A](../../trader-mayne/strategies/A.md) waits for a completed week and the next opening.

Measure continuation through protection, favorable moves lost to the delay, extra cost relative to a short stop and maximum loss on a gap. [Currency stop research](https://www.newyorkfed.org/research/staff_reports/sr150.html) provides a competing explanation for persistent movement past the level. A brief undercut cannot certify exhaustion.
