# ICT-D · Judas Swing

[Overview](../README.md) · [Sources](../SOURCES.md) · [Published examples](../CASEBOOK.md) · [Shared rules](../RULES.md) · [Execution](../EXECUTION.md) · [Worked prices](../WALKTHROUGH.md)

**When an early breakout attracts traders in the eventual plan direction, can a later run through the other side offer a better entry?** The first move is easy to miss when explaining a completed daily candle.

## Reading the opening price correctly

The [Forex lesson around 02:01](https://www.youtube.com/watch?v=xJMbva8SjzE&t=121s) uses midnight New York and discusses the period to around 05:00. In the [EURUSD illustration](https://www.youtube.com/watch?v=xJMbva8SjzE&t=198s), a bullish premise precedes a push through the Asian high. Price then falls below the midnight open. A trip below the Asian low is desirable in that explanation. [Around 05:44](https://www.youtube.com/watch?v=xJMbva8SjzE&t=344s) and [the recap](https://www.youtube.com/watch?v=xJMbva8SjzE&t=498s) distinguish the opening level and the full range. [The later sale](https://www.youtube.com/watch?v=xJMbva8SjzE&t=630s) reverses direction. See the [caption record](https://info.quagmyre.com/xwiki/bin/view/Forex/The-Inner-Circle-Trader/srt/ICT-Market-Maker-Primer-Course-12-Understanding-The-ICT-Judas-Swing-srt/).

Use the separate [Asian range discussion at 04:21](https://www.youtube.com/watch?v=JA0mLNJeytY&t=261s) for a 19:00 to midnight reference. The exact quietness threshold and required second crossing below or above the full range are stricter choices. The lesson allows more discretion near support and resistance. A ten-to-twenty-pip example does not imply an identical overshoot or fixed stop every day. [Conditions for avoiding London](https://www.youtube.com/watch?v=stK2gNqhLaM&t=76s) warrant a separate review before any news or exhaustion filter is added.

## One sequence for the lab

1. For the current New York date's active plan take the **20 complete M15 bars** from 19:00 on the preceding date through midnight exclusive. Let a be the range low, b its high. Require positive width and `4 × (b − a) ≤ H − L` using the reference session in [the common rules](../RULES.md). A five-hour range can be quiet by this definition and volatile inside. Record its path independently.
2. O is the first observed scheduled bid from midnight, subject to [clock quality](../CLOCKS.md). Require a < O < b. Check the first strict boundary breach after midnight using actual quotes, including the time awaiting publication. A breach before the box and O are available consumes the plan. No redrawing the Asian range after the excursion.
3. To buy, require the **first** breach to be above b. Later require a bid below a, which also puts price below O. To sell, the first breach must be below a, then price above b and O. Equality is not a breach. Multiple touches of the first side are allowed. The two excursions may occur inside one M15 candle only with proven order. The sequence must be complete before 05:00.
4. Call the candle of the second breach S. For a purchase require its final close strictly between O and b. For a sale require the close strictly between a and O. No rescue by the next candle. Y is the adverse extreme of S. Use its actual low for buys or high for sales. A return only through the near boundary fails the extra midnight condition.
5. At the first eligible delayed quote following the completed S take one market decision before 05:00 and within the next M15 bucket. Require all bids since S's end to stay in the same open interval as its qualifying close. Do not buy a second breakout beyond b or sell one below a. Protect beyond Y. Require at least 2R gross room to T. The previously taken Asian extreme cannot supply a fresh objective. Use the full daily objective or the common time exit.

## Why the same day can produce opposite conclusions

In chart points the Asian range is [1300,1450] with midnight bid 1380. The prior reference width is 1200. A first bid of 1451 trips the upper edge. A later drop to 1260 undercuts the lower edge. Suppose this candle closes at 1390 at 03:15. After processing, a stable 1390/1400 allows the base-model purchase at **1402**, stop **1259**, target **2000**. A close of 1379 would be back inside but below the opening reference. It fails.

The sale has [1550,1700], O = 1620. A first bid of 1549 is followed by 1740, then a close at 1610. With 1610/1620 the base sale fills at **1608**, stop **1751**, target **1010**. A first high of 1740 without the earlier downside event disqualifies the sale.

[Mayne E](../../trader-mayne/strategies/E.md) fixes a London range, treats a visit to the intended far side as consuming the target, and waits for a separate turn. Even if the two boxes happened to agree, the opening high needed by this purchase could already have killed Mayne's. London and New York also change summer time on different dates. Compare actual UTC intervals.

**Evidence against this reading** includes very few eligible double excursions, slippage near European releases, failures around spread changes, or results concentrated on one unusually large reversal. Record first-side failures, second-side misses and lost room separately. Defining the setup by the eventual low of the day would discard exactly the failed reversals of interest.
