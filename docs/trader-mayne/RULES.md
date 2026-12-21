# How to read a Mayne setup without hindsight

[Research guide](README.md) · [Source index](SOURCES.md) · [Worked examples](WALKTHROUGH.md) · [Execution](EXECUTION.md)

The review starts with a chart that ends **before** a possible entry. Can two readers identify the same relevant range, the price that would make their idea wrong and the earliest decision they could legitimately take? A line drawn after the reversal answers a different question.

A through E are interpretations for research. Every numerical convention here is a proposed lab choice unless expressly attributed. The published material permits different timeframes, several valid areas, varied confirmation and discretionary management. Preserve those alternatives in [the review register](REVIEW.md). Do not search among them during an evaluation.

## 1. What each idea contributes

| Name in the teaching | Measurable interpretation | What a chart cannot establish |
| --- | --- | --- |
| Draw on liquidity | A preselected prior extreme still available as a target | Which orders will activate or whether that target will be reached |
| Market structure break | A closed candle strictly through a previously confirmed swing | Why the move occurred or that a new trend will persist |
| Premium and discount | Upper and lower halves of a selected range, excluding equality at its midpoint | Whether an instrument is fundamentally expensive or cheap |
| Order block | A particular opposite-color candle before a structural break | Participants, size, remaining orders or an institutional footprint |
| Breaker | An old block crossed with force, then visited from the other side | Whether the prior traders reversed their positions |
| Displacement | A directional candle meeting the specified relative size and close conditions | Identity or intent of the trader who initiated the move |
| Fair value gap | Non-overlap of first and third wicks in an ordered three-candle pattern | An absence of trades between those prices during the middle candle |
| Swing failure | A prior swing is penetrated and the testing candle closes back inside | A later profitable reversal |
| Power of Three | A bounded range, a false move beyond it and evidence of movement the other way | Deliberate manipulation or the eventual direction of the whole session |

[Breakout's structure guide](https://www.breakoutprop.com/guides/trade-market-structure/), [SMC companion](https://www.breakoutprop.com/guides/smart-money-concepts/), [Mayne's range lesson](https://www.youtube.com/watch?v=u5efn3IWCG0) and [the swing playbook](https://www.chartfanatics.com/strategies/structure-ote) motivate the distinctions. The exact field definitions below belong to this proposal.

## 2. Clocks and visibility

- Proposed initial pair EURUSD in USD. All chart levels and candle open, high, low and close values come from bid. One point is 0.00001. Ten points are one pip. Store exact grid prices. A short's executable protective price can behave differently from the chart. See [the order model](EXECUTION.md).
- M5, M15, H1 and H4 mean five minutes, fifteen minutes, one hour and four hours. Use UTC quarter-hours and five-minute multiples. H4 starts at 00, 04, 08, 12, 16 and 20 UTC. Intervals include their start and exclude their end. A boundary quote belongs to the next interval.
- For A, construct W1 from the scheduled FX week between Sunday 17:00 and Friday 17:00 in `America/New_York`. For E use civil time in `Europe/London`. Pin a time-zone database and convert each boundary by date. Retain local date, UTC instant and offset. The US and UK do not always change clocks on the same weekend. These are research calendars, subject to dated feed evidence.
- Use a declared venue schedule. Full intraday buckets require continuous scheduled availability and complete evidence. Never pad a weekend, gap or shortened bucket. Partial intervals may retire levels and affect open positions. Skip them for new swings. A requires a complete normal scheduled week with all planned sessions evidenced. Omit exceptional shortened weeks as candidates and neighbors. A confirmed historical structural reference, including H, a previous swing, or the older pivots used to assess trend and targets, may span scheduled closures. Require every neighbor in each individual intraday pivot triple to be contiguous, as well as the ten-bar strength window through its candidate. The active H4 pattern from R onward and its nested M15 and M5 events cannot bridge a closure. Missing or contradictory quote evidence during an expected open period is a data failure.
- A candle is known only after its scheduled end **and** the receipt establishing finality. An event that publishes a break cannot be used to fill or trigger a new decision based on that break. A later-timestamped quote is necessary. Preserve interactions during publication and processing delays. Evaluate existing orders first and finalize simultaneous bars from largest to smallest. Require all component evidence before releasing a dependent state.
- Warm the comparison with at least 120 full eligible W1, 120 H4, 201 H1 and 240 each of M15 and M5, plus continuous component quote history. Rebuild confirmed swings, prior visits and calendar state. Require the first testing week open for A, J's start for B through D, and the London date's midnight for E to be at or after funding. Each reference frozen before a bucket must be published strictly before that bucket starts. A right neighbor ending at that boundary is too late. The long weekly warmup is for consistent coverage, not a 120-week trading indicator.

## 3. Reusable definitions

### Swings and freshness

A high at candle i must exceed both immediately adjacent highs. A low must be strictly below both adjacent lows. A tie does not qualify. Discard a candle qualifying as both a high and a low. The right neighbor must be complete and published. Record the center and confirmation separately. No replacement of a pivot because a more attractive one becomes visible later.

For reference selection search the last 40 completed eligible bars of that timeframe by center unless a chapter gives a shorter limit. Include neighbors outside the window for confirmation. For a still-untouched high, every subsequent observed bid after its center candle must remain strictly lower. For a low reverse the test. Check partial sessions as well. A tie at the old level counts as a visit, though a required penetration still demands a strict crossing. **Freeze** a selected reference with its status before the test bar or first approach. The test itself is then evaluated against that frozen price.

Closest means smallest positive price distance in the specified direction, with latest center breaking a tie. Latest means most recent center by time regardless of distance. Exclude levels whose publication was too late. If a required reference is missing, record an abstention. An already visited reference cannot be added back just because price later retreats from it.

### Directional strength

For an impulsive break, fix the identities of the ten immediately preceding full contiguous bars by the start time of the candidate. Strength is a close-only calculation. Evaluate it at the candidate's publication once all ten prior bars are final. The last predecessor can publish after the candidate opened. This calculation never licenses an intrabar action and does not change the pre-bucket freeze on reference prices. Compute the median of their absolute close-minus-open bodies, averaging the middle two. Require a positive reference median. The candidate body must point in the proposed direction, be at least 1.5 times that median and cover at least 60% of its own high-low range. Require a positive range. A bullish close lies in the top quarter of that range, a bearish close in the bottom quarter. Boundary equality passes. Use exact arithmetic.

These thresholds quantify an ambiguous drawing. They are deliberately identical on H4 for C and M5 for D. They do not prove aggressive buying by a particular institution. A wick, a choppy multi-bar cross or a close one tick through a pivot may look different to a human reader. In A the primary decision uses the completed weekly failure alone. The stronger displacement reading stays a distinct research possibility.

## 4. A shared H4 origin for B, C and D

Start by identifying a directional move, not by choosing the prettiest subsequent pullback. This paragraph describes an up move. Reverse highs and lows, inequalities, candle colors and premium/discount for a down move.

1. **Before a possible break bar J**, select the latest confirmed H4 pivot high H which has not yet been closed above since its center. This structural test allows an earlier wick. Select the latest confirmed H4 pivot low R centered after H and before J. Require R to be intact to J and strictly above the preceding confirmed swing low before H. The prior low, H and R must all be in the search window. This establishes a rising base. For a down move seek a lower high after the reference low.
2. **Break.** Require J to open at or below H, stay above R and close strictly above H. An earlier price gap entirely beyond H cannot count. If the same key H would otherwise create multiple origins, use only its first eligible close through it. Retire H on any such close even when the rest fails.
3. **Origin candle.** From R's center up to but excluding J, take the last bearish H4 candle, with close strictly below open. Reject if none. Use its full low-to-high interval [a,b], with positive width. Require J's close above b for a purchase plan, below a for a sale. No selection among multiple zones, wick trimming or fallback to another area.
4. **Departure and objective.** For the up move take the first confirmed H4 swing high T centered on J or later. Its center must be J or one of the next five H4 bars. Require T above H. Reject if a bid has returned to b or lower after J ends through the publication of T, including within the confirming candle. Require no breach of R in this interval. For a decline freeze the first qualifying swing low and reject a price reaching a or higher before publication. No later high or low rescues a failure.
5. **Location.** R and T define the completed range. Require the entire original [a,b] inside the range including its endpoints and strictly in the cheaper half for proposed buys, strictly in the dearer half for sales. Exact midpoint contact by the zone fails. The location is measured in the original trend direction even if C later trades the opposite way. The M15 and M5 patterns do not redraw this H4 range.
6. **First return.** After T is known, wait up to 48 elapsed hours from its publication for the first bid at or through the near edge, b for the up move and a for the down move. Before that visit, a touch of T spends the objective. Retire on a scheduled interruption. Observe bids even while other positions block entry. One origin gives one first visit, never a series of interchangeable attempts.

Require uninterrupted full H4 evidence from the R center through T confirmation. The first-return expiry is a strict deadline. After an eligible visit use the branch clocks below. No pending plan may survive the common study entry cutoff or cross a scheduled closure. An intrabar contact skipping the entire block, after opening on the original side, can still be evidence of failure for C if the containing H4 candle satisfies its full test. It cannot supply a continuation entry inside a zone which was never available.

| Original direction | Continuation B and D | Failure C |
| --- | --- | --- |
| Up, first bid ≤ b | Investigate a purchase. Any bid below a or reaching T ends the uncommitted plan | Investigate a sale if the first-return H4 bar closes decisively below the whole block |
| Down, first bid ≥ a | Investigate a sale. Any bid above b or reaching T ends the uncommitted plan | Investigate a purchase if the first-return H4 bar closes decisively above the whole block |

The shared origin explains why C is a reversal of a previously reasonable idea. No earlier B or D fill or loss is required. Once a limit is committed, use its own price, expiry and protection. Never cancel a committed loss using a fact a later H4 close reveals.

### Freeze the smaller chart before the first touch

For B and D use the last completed and published smaller pivots **before the start of the child bucket containing first contact**. Require the bucket to start at or after T's publication. Finalize eligibility using only information available at that start. For a purchase choose the latest confirmed intact smaller swing high K. For a sale choose the latest intact swing low. K must lie strictly between the block's near edge and T. Require it still intact up to the contact quote. Use a separate K for M15 and M5. Do not use a later pivot seen after contact as the original entry hurdle.

For B also choose the latest intact opposite swing L centered before K, from the same last 40 M15 bars. For buys require b < L < K, for sales K < L < a. Freeze both from the same pre-bucket snapshot. Since this places L on the approach to the zone, its breach may precede contact within that bucket. Require the first strict penetration of L to be in that bucket. A spent L from a prior bucket does not qualify. There is no L condition for D.

## 5. Five commitments and the extra comparison

| Record | Earliest new information | Decision requested | No further attempt when |
| --- | --- | --- | --- |
| [TM-A](strategies/A.md) | The testing week closes back inside a swing | Market at the following week's first eligible decision | No eligible opening or spent objective |
| [TM-B](strategies/B.md) | M15 sweep extreme in the OTE band, then a close through the near breaker edge | Rest at K on the first return | Wrong location, no timely reversal or lost retest |
| B50 | Same evidence as B without the narrow Fibonacci gate | Same price and order as B | Same as B except the narrow band |
| [TM-C](strategies/C.md) | Failure confirmed at the end of the H4 first-return bar | Rest at the newly reversed edge | Choppy failure, dead target or missed visit |
| [TM-D](strategies/D.md) | Three M5 candles confirm a gap around a strong structural break | Rest at the midpoint of the gap | No first-break gap or no pullback |
| [TM-E](strategies/E.md) | Separate M15 confirmation after a London false break | Market in the morning window | Range, sequence or clock fails |

B50 is a comparison account to answer whether the narrower retracement gate helps. It is not a sixth Mayne strategy. B and C use the word breaker for different levels. In B a smaller failed area helps confirm continuation. In C the larger original zone itself fails. D may form a gap even without an eligible B breaker.

```mermaid
flowchart TD
  H["H4 break and intact zone"] --> V["First return"]
  V --> B["M15 sweep and reversal"]
  B --> G{"Inside OTE band?"}
  G -->|Yes| Both["B and B50 can wait at K"]
  G -->|No| One["B50 only"]
  V --> D["M5 displacement and three-bar gap"]
  D --> Wait["D waits at gap midpoint"]
  V --> F["H4 closes through the original block"]
  F --> C["C can wait on the other side"]
  W["Closed weekly failure"] --> A["A checks the next opening"]
  L["London range and false move"] --> E["E waits for separate confirmation"]
```

## 6. Preserve every path

Key a shared origin by source revision, symbol, original direction, H and J centers and block identity. A uses the week and chosen pivot IDs. E uses the London date. Record first visit, every decision time, selected levels and publication times, order state, rejection, conflicts, settlement, timing uncertainty and source version. An early failure remains part of the count. Record raw pattern eligibility independently of available capital. Do not treat overlapping accounts as independent votes.

For two simultaneous candidates in one account, prefer the earlier published origin, then earlier origin center and then lexical key. A pending order or position consumes the only slot. Never replace an earlier rejected trade with a runner-up on the same event. A change to a future observation must leave all earlier known decisions unchanged. [Verification](VERIFICATION.md) turns these commitments into proposed acceptance cases.
