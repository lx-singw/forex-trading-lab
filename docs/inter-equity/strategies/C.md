# IE-C · Liquidity-block precision entries

[Research guide](../README.md) · [Common rules](../RULES.md) · [Entry arithmetic](../EXECUTION.md) · [Worked tape](../WALKTHROUGH.md)

**Does waiting for a smaller, pre-existing level inside the first sweep compensate for the moves that leave before it trades?**

## The role of the block

There are three prices to distinguish in a prospective purchase. The low of an older, swept area marks where the initial move went furthest. A more recent pullback low above that area is where the new trap may be. The boundary of the old area is where a more selective buyer might try to act. Merging these prices is an easy way to manufacture a perfect entry.

The [Inter Equity point-of-interest lesson around 04:22](https://www.youtube.com/watch?v=vzie72bAALo&t=262s) describes an initial sweep low, a subsequent pullback above it and a later return through that pullback toward the original area. [The short illustration](https://www.youtube.com/watch?v=vzie72bAALo&t=356s) runs the other way. The [NQ lesson at 08:25](https://www.youtube.com/watch?v=aKoGbAe-xTE&t=505s) illustrates a wide block and an available refinement. Later the presenter discusses covering the low with the stop and using higher targets. The [EURUSD lesson](https://www.youtube.com/watch?v=PoONcoyUVAI&t=41s) uses a 30-minute block with smaller-chart reasoning.

The [dedicated block lesson](https://www.youtube.com/watch?v=GIYrW7FC06M) and [candle-based entry lesson](https://www.youtube.com/watch?v=yIYY_jYy3sE) motivate focusing on an extreme that swept an earlier one and then held. The [available summary of the latter](https://videohighlight.com/v/yIYY_jYy3sE) covers an undercut of one candle, a later low and a subsequent penetration. Its long-stop descriptions are inconsistent. Treat those labels with caution. A lower-timeframe zone, the whole wick, the nearest untouched candle low and a later trap price need not be equivalent.

**Boundary of attribution.** The sources support refining an area and looking for a trap on the approach. They do not establish one universal pair of candles, price boundary, compulsory candle color, preferred fraction, expiry or side-of-quote convention. The construction below is one falsifiable reading. It does not require a fair value gap, the last opposite-colored candle, an additional change of character or a 50% retracement.

## A block that can be drawn in advance

Require the common H4 parent. Reuse its M15 children for block formation. The subsequent smaller swings K and L are formed **after** that parent. All times below are in the same evidence clock as [A](A.md).

1. Among the 16 M15 children of O, exactly one must print the H4 extreme Y. Call that child Q. Require it to be child 2 through 15, numbering from 1. A tied extreme, first-child or last-child extreme fails C. Several quotes at Y within Q remain one child.
2. P immediately precedes Q. N immediately follows Q. All three must be full and final. For a buy use the low of P as Z and require Y < Z ≤ E. Q has therefore undercut P. For a sale use the high of P and require E ≤ Z < Y. Q has taken P's high. In this construction P itself can be the first excursion through E.
3. For a buy require the low of N strictly above Z. For a sale require N's high strictly below Z. This forces visible separation. No candle body, color or minimum wick length is inferred. The closed block is [Y,Z] for buys or [Z,Y] for sales. Preserve the full H4 extreme for protection.
4. Require every quote **from the start of N** until the old block is eligible for an entry to stay strictly clear of Z on the departure side. Check the remainder of O, the interval before O becomes known and the entire smaller setup. The pattern can only be published with O. Already revisited means spent, even if an attractive reaction appeared after the touch.
5. Apply all [A requirements through I and U](A.md). No extra defense F is needed. No contact with Z through the event publishing I qualifies. The first subsequent contact W at or beyond Z must occur at U or later, before any invalidation or cutoff. A jump over L into the previously fixed block can supply both crossings in one quote since the levels are strictly ordered. There is no presumption of trading at L or Z during the jump.
6. After U, require W within **strictly less than 60 minutes**, before the H4 parent's deadline. A bid returning to K or beyond in the direction of T before W ends the attempt. For a buy this is bid ≥ K, for a sale bid ≤ K. Do not cancel merely because the bid recovers across L. A second breach of L starts no new clock.
7. One delayed market decision follows W. Require the bid to stay inside the block, strictly on the safe side of Y, until that decision. A bounce away, invalidation or missed deadline consumes the opportunity. A crossing that also reaches Y provides no safe entry. An existing position from another parent can block the account. There is no retroactive limit or second visit.

The one-hour clock applies to entry as well as contact. In all other respects retain A's planned 3R minimum, protection, full exit and [execution rules](../EXECUTION.md). C changes price selection. Tightening the stop again to the last M15 reaction would change risk and requires a separate study. Marco discusses market entries, and the exact fill behavior of each team example is uncertain. The primary procedure models one market attempt.

## Worked purchase

The H4 candle takes out 1060. P has a low of 1040, Q reaches 1000 and N stays above 1040. No later bid touches 1040 before the plan is ready. A high at 1180, pullback at 1100 and close of 1186 complete the smaller setup. A bid of 1099 permits A to act. C still has nothing to buy.

A later bid of 1040 reaches the block. After processing, the first usable quote is 1036/1046. The modeled purchase is 1048 under base costs. A fill **above** the block boundary is possible because the chart tracks bid and a purchase pays ask. The initial stop is 999. The target at 1600 leaves 552 points versus 49 points of gross risk. A had 492 versus 109. A better ratio comes with a different entry time and greater vulnerability to a fixed spread, stop gap and size constraint.

If price instead turns from 1041 and rises through K, C records a miss. Do not credit the move, allow a later second opportunity or include that move only in A's winning count without recording C's zero.

## Worked sale

Reflect the bid chart around 1300. The outer high is 1540. P reaches 1560. Q reaches 1600 and N stays below 1560. The internal high is 1500. After the close below 1420, a bid of 1501 takes the internal high. C waits for 1560. At 1564/1574 the modeled sale is 1562. With a ten-point spread the ask stop is 1611 and ask target 1010. Gross distances are again 49 and 552. If the spread widens to twelve points, 1599/1611 can stop the position even with a bid below 1600.

If Q has a second matching high elsewhere in O, there is no unique origin for refinement. A and B may still be valid. If the same bid jumps directly from 1499 to 1601 while flat, Y has already failed. A claimed sale exactly at 1560 in that gap would assume a nonexistent quote.

## How to judge precision

Compare all A and C parent keys. Distinguish no unique block, premature return, missing U, no W, bounce during processing, price too close to a stop, risk rejection, blocked capital and actual fills. On parents both trade, show the signed difference in paid prices, elapsed time, gross room, available lot step, adverse excursion from each fill and net cash. Report all-account performance including zero outcomes.

A and C can both lose on one decline. C can earn a larger return per filled winner yet lose overall through missed moves. A lower gross risk distance may allow more units, increasing exposure to gaps. Mark how often a one-point advantage is smaller than the spread and how often the apparent precision is unavailable on the executable side. An advantage confined to imaginary fills at the wick, or one absent after the adverse cost case, weakens the claim.

The [benchmark design](../BENCHMARKS.md) separates block eligibility from waiting for the price. The [evidence review](../EVIDENCE.md) considers selection, spread and continuation effects. No performance has been measured.
