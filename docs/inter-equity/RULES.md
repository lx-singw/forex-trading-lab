# Reading a trap before the outcome is known

[Research guide](README.md) · [Published examples](CASEBOOK.md) · [Orders and costs](EXECUTION.md) · [Future checks](VERIFICATION.md)

## Start with the claim a chart can support

A price history can show an old low, a move below it and a subsequent recovery. It cannot tell us that a given trader bought the low, that a stop was waiting there, who initiated the sale or whether someone intended a reversal. In this folder the words *buyers*, *sellers*, *inducement* and *trap* sometimes refer to the educator's interpretation. Every decision below uses only a price, time or account observation.

The [Da Vinci presentation](https://www.youtube.com/watch?v=T_djSNBmV00), [earlier whiteboard discussion](https://www.youtube.com/watch?v=DAnXM7C16h0&t=499s), [Inter Equity point-of-interest lesson](https://www.youtube.com/watch?v=vzie72bAALo) and [EURUSD breakdown](https://www.youtube.com/watch?v=PoONcoyUVAI) motivate an ordered sequence. None uniquely specifies the fixed clocks, swing parameters, lifetime, boundaries or order timing here. **All precise definitions below are proposed lab choices.** The [source audit](SOURCES.md) explains where the evidence comes from and where access was limited.

| Term in a lesson | Measurable interpretation for this study | Main competing reading |
| --- | --- | --- |
| Higher-timeframe direction | A four-hour excursion through an old extreme and a close back inside, with an untouched opposite swing available | The larger trend may still continue through the extreme |
| Liquidity to the left | Previously confirmed and unvisited high or low on the chart before the setup | There may be few executable orders there |
| Engineered liquidity | Price breaks an internal level after a pullback. B asks for one more visible defense of the pullback | Persistent demand or supply, ordinary volatility, grid effects |
| Early participants trapped | Price later crosses the pullback extreme against the apparent break | A genuine new trend or a quote-side change |
| Liquidity block | A smaller candle sweeps its predecessor inside the larger excursion. Price leaves a bounded interval behind | One of many possible local extremes chosen after a reaction |
| Opposing liquidity | A frozen exit level that existed before any entry information | An intervening obstacle or a much farther weekly objective might matter instead |
| Precision | Executable distance to invalidation, entry delay and foregone opportunities | Chart proximity can improve while cash results worsen |

## One family, four decision paths

The first row is a diagnostic control. A, B and C are the three proposals the user requested. Each would run in a separate simulated account. They share a chronological register of candidate events even when an account is busy. Do not count matching signals as extra evidence or combine their stakes.

| Path | Required information beyond the common H4 context and M15 swings | First event that calls for a market decision |
| --- | --- | --- |
| S · simple sweep | None | First strict penetration of the internal pullback L |
| [A · Da Vinci](strategies/A.md) | A completed break through K before the penetration of L | Same first penetration of L |
| [B · Inducement](strategies/B.md) | A, plus a later completed near-return to L that recovers through K before L is taken | Same first penetration of L |
| [C · Liquidity block](strategies/C.md) | A, plus an eligible untouched inner block on the original excursion | First contact with the block at Z, at or following the penetration of L |

The controlled question is what changes when we require more evidence or a better entry area. A and B use exactly the same quote if both act on an event. C changes location and time, sometimes missing a move entirely. S never waits for a second chance. None of the four has a standing limit order.

## 1. Clock, price and information

- Primary instrument for the proposal is EURUSD. One point q is 0.00001, ten points are one pip. Treat all comparisons as exact grid comparisons. Off-grid quotes require source reconciliation. No floating tolerance, renormalization of a tie or inference from a rounded label.
- Construct bid open, high, low and close from the same sequenced bid/ask stream used for execution. Use fixed UTC quarter-hours and four-hour windows beginning at 00, 04, 08, 12, 16 and 20 UTC. A boundary quote belongs to the new half-open interval. No interpolated open or flat synthetic candle.
- Require a dated venue calendar. A four-hour bar for structure must have all 16 scheduled full quarter-hours, with eligible evidence for each. A known shortened bucket is unavailable. Omit scheduled closures from the swing count but keep their quote history on either side for tests of freshness. Do not bridge an unexplained hole. Process actual prices from partial sessions for invalidation and open risk.
- Require 120 completed eligible H4 and 201 H1 bars before funding for the primary comparison, with underlying M15 and ordered quotes. The 120 is a warmup allowance, separate from the 40-bar search below. Require additional prehistory for any comparator that needs it. Rebuild pivots and visit status across the warmup. No parent originating before funding is traded.
- A completed candle becomes available at the later of its end and the receipt proving it complete. Check known cutoffs and existing orders first. At a boundary, evaluate any crossing on the incoming quote using only information available **before** that quote. Publish newly completed bars afterward, larger before smaller. A breakout or defense published by that same event cannot qualify an already occurring sweep.
- A new stage normally needs a later event. An ordered jump across both L and Z can set U and W together because both thresholds were known beforehand. For C evaluate O and its child evidence at the end of the publication batch once all 16 children are final. If they are unresolved or inconsistent the comparison is unqualified. Use the first whole M15 interval whose start is at or after the H4 publication time for the first child, subject to arrival of that interval's first quote after publication. If its first quote already arrived with the publication, move to the next interval. All intervening quotes still count for invalidation and block freshness. If information arrives too late, record the lost opportunity. Never rebuild a favorable past event with an improved feed.

## 2. What the larger chart contributes

Pick both reference levels from information available **strictly before** the four-hour origin interval O starts. They must survive to its start. Do not use an extreme confirmed by O itself.

1. A strict H4 pivot low is lower than the two eligible H4 lows before and the two after it. Reverse for highs. The second right-hand close sets the earliest possible confirmation time. Discard an outside candle that qualifies as both. An equality with any neighbor disqualifies that side. No alternating-pivot compression.
2. Keep centers among the last 40 eligible H4 candles before O. Require every neighbor for confirmation, even if a left neighbor lies outside those 40. From the first quote following the **center candle**, an equal or more extreme bid retires that level. Check partial sessions too. This does not require knowing a pivot in advance. It asks about observable intervening quotes once confirmed.
3. Of the remaining lows strictly below the last pre-O bid take the highest. Of the highs above take the lowest. A tie goes to the newer center. Require both. Save IDs, values and availability times before O. No moving to a farther objective to pass a reward test.
4. For a long, call that lower price E and the upper price T. The low Y of O must be strictly below E. Require the open strictly inside (E,T), the high strictly below T and the close strictly inside (E,T). A short uses the high as E and low as T. The high Y must exceed E, the low stay above T and open and close remain between them. Contact with both sides rejects both directions. A gap opening outside rejects that origin.
5. The parent becomes usable only on publication of O. From the end of O onward, a bid reaching or crossing Y or T kills an **unfilled** plan, including any contact during publication lag. T is the intended chart destination. Y is the pre-entry failure boundary. Post-entry exits use [executable sides and a buffer](EXECUTION.md).

This choice forces a recovery for the first, larger move. At the later, smaller sweep the proposal can enter before a reversal is visible. These two different uses of a crossing resolve an apparent contradiction between advice to avoid buying every raid and examples of acting immediately on a spike.

## 3. The smaller sequence

Use only the **24** complete consecutive M15 buckets beginning at O's scheduled end. The deadline is exactly six elapsed hours after that end. Reject a new parent if its required window intersects a known scheduled break, shortened bucket or the study entry cutoff. A late publication shortens the usable window. Existing trades are unaffected by this entry deadline.

| Step | Buy case | Sell case |
| --- | --- | --- |
| First turn K | First confirmed M15 pivot high after O | First confirmed M15 pivot low after O |
| Pullback L | First later confirmed M15 pivot low. Require E < L < K < T | First later confirmed M15 pivot high. Require T < K < L < E |
| Break I | First eligible M15 close strictly above K | First eligible M15 close strictly below K |
| Extra evidence F for B | A subsequent bar dips near L and closes above K | A subsequent bar rises near L and closes below K |
| Trap U | First subsequent bid strictly below L | First subsequent bid strictly above L |
| Deeper entry test W for C | First bid at or below Z after arming | First bid at or above Z after arming |

Use one completed neighbor on each side for M15 pivots. All three candles must be usable children. An outside double pivot or equal neighbor cannot establish that pivot. K and L are chosen by center order and fixed at confirmation. Their centers may be adjacent. The pullback center must follow K's center, and its confirmation must be available after K's. If the first such pair violates the ordering, retire the parent. Additional pivots never replace K or L.

Require that no M15 candle after K's center through the L confirmation candle has closed strictly through K in the signal direction. A wick through K alone is permitted. An early close removes the parent from **all** paths. This stricter convention prevents a break already used to pick the pullback from doubling as its later confirmation. A first break on L's confirming bar is too early.

Check the time between L's center and its publication for any strict penetration of L. If one has already occurred there is no fresh opportunity. A confirmed L permits S to wait for U. A, B and C require I on a later full bar starting no earlier than the end of the L confirmation candle and published strictly after L is known. I uses only the close for the comparison with K. Its interval may already be underway when L is published. F uses a full price range and must start with I known as specified in B. Check for any prior U, including on the breaking candle. An early U consumes the opportunity for A, B and C even if price recovers sharply. Equality at L is allowed and does not constitute U. No new K or L is sought.

B requires F on a separate bar after I, fully published before U. Its exact band and close are in [B](strategies/B.md). The [C chapter](strategies/C.md) specifies Z and its freshness from formation until W. C allows one ordered jump through L into the block. Since Z is strictly beyond L, reaching Z necessarily crosses L. C has no additional requirement for F. B's evidence and C's refinement can coincide without creating another account.

## 4. Event ordering and expiry

```mermaid
flowchart TD
  O["H4 excursion and recovery with a target"] --> P["First eligible M15 K and L"]
  P --> S["S can now act on the first crossing of L"]
  P --> I{"Close through K before that crossing?"}
  I -->|No| N["A, B and C miss this parent"]
  I -->|Yes| U["Observe first crossing of L"]
  U --> A["A attempts at the crossing"]
  U --> F{"Additional defense already published?"}
  F -->|Yes| B["B attempts on the same crossing"]
  F -->|No| M["B records a pass"]
  U --> Z{"Predefined block fresh and reached?"}
  Z -->|Yes| C["C attempts at its first touch"]
  Z -->|No| X["C records reason for no entry"]
```

The diagram omits risk gates. A trigger is an observation, never a fill. Once U occurs, C must reach W before the earlier of the parent deadline or 60 elapsed minutes after U. The first observed return to or through K in the original break direction after U retires a still-waiting C. A minor recovery across L alone does not. Expiry wins all ties. For any branch, invalidate on Y or T before considering a new entry. Only the first eligible event counts. A delayed order cannot pretend it traded at an extreme.

Each H4 origin has one key consisting of source version, pair, origin interval, direction and both prior pivot IDs. All candidate children inherit it. Ties between different parents in a single account go to the oldest published parent first, then earlier origin and finally the lexical key. Earlier untriggered parents do not reserve capital. At a common trigger event select one winner of this priority rule per account, permanently log conflicts and never promote the runner-up after a rejection. Record raw chart events independently so the same H4 idea can be recognized across accounts.

### What must be retained

- All examined origins, including missing pivots, invalid geometry, no available target, schedule exclusions and the first failed requirement. Record evidence quality separately from valid abstention.
- For each eligible key, keep E, Y, T, K, L, optional Z, all defining bar IDs, extrema and publication times. Include the exact quote proving each touch. Preserve I, F, U and W where observed, expiry, overlap, branch decision and the reason for every missed price.
- Distinguish lack of a pattern from a blocked account, a missed executable price, a rejected size and a data problem. Several conditions can fail. Keep the earliest binding reason and the other flags.
- Keep a common event register and separate simulated accounts. A winner known only later never determines whether a candidate was present. An account that misses a signal stays flat for that signal even when another path fills.

[Worked OHLC example and mirrors](WALKTHROUGH.md) · [How the comparison would be scored](STUDY.md)
