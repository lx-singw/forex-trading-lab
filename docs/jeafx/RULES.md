# Reading JeaFx charts without hindsight

[Research guide](README.md) · [Source audit](SOURCES.md) · [Direct](strategies/A.md) · [Confirmed](strategies/B.md) · [Sweep](strategies/C.md) · [Swing](strategies/D.md)

**Research specification for review, 21 December 2026.** A reviewer should be able to stop a replay, hide all future candles and explain whether a setup exists, what price would interest it, which facts are still missing and what cancels it. The procedures here are one proposed translation of discretionary teaching. No settings have been selected by examining laboratory market returns.

## The trading idea

In a rising market several small consolidations can precede a rally. A return to the nearest one offers an earlier trade. A return to the deeper one might offer a shorter distance to the protective stop or never happen. James asks which area was associated with the **break of the prior structure**, whether price left an imbalance there, and whether it has already returned. His [supply and demand sheet](https://jeafx.com/wp-content/uploads/2024/03/Supply-Demand-Cheat-Sheet.pdf) and [market efficiency guide](https://jeafx.com/wp-content/uploads/2025/02/Market-Efficiency-PDF.pdf) support those distinctions.

A and B ask what to do with **the same candidate zone**. C asks whether a stalled approach and a failed push through a local extreme help time the turn. D asks how much changes when the larger direction comes from whole weeks and the setup must survive several chart intervals. A chart may support no trade, even if direction was correctly anticipated.

| Source term | Visible feature used here | What remains unknown |
| --- | --- | --- |
| Structure and substructure | Successive confirmed swings on separate intervals | Which swing degree a discretionary trader would choose |
| BOS, break of structure | Completed close beyond a previously confirmed extreme | Whether price will continue |
| ZTBS, zone that broke structure | The most recent compact base immediately preceding a qualifying break | Causation or who traded there |
| POI, point of interest | A recorded price interval available at a particular time | Whether price reaches it with an executable spread |
| IMB, imbalance | A measurable space between the base and the far side of the departure move | Volume traded there, surviving orders or any obligation to return |
| Efficient range | In the teaching, an area already traversed or rebalanced | This use differs from financial economics' efficient-market hypothesis |
| First tap | First observed return to the near boundary after departure | Queue position and likelihood of a resting order filling |
| RE, risk entry | Place an order in advance of the return | Any assurance of a bounce |
| CE, confirmation entry | Require new structure after the first return | A universal confirmation interval or trigger |
| Liquidity | Earlier extremes and repeated price levels as proxies | Actual stop positions, intent or coordinated action |
| Momentum | Size, direction and speed of successive price changes | The identity or resources of buyers and sellers |
| Accumulation or distribution | A balance, an excursion and a reversal through the other side | Institutional inventory |

## Reading order

```mermaid
flowchart TD
    P[Completed observations and published bars] --> H{Source of context}
    H -->|H4| Z[Trend break, base, departure, fresh objective]
    Z --> A[Direct H4 order before the first visit]
    Z --> B[Wait for first visit and M15 turn]
    B --> R[Retest of a new M15 base]
    H -->|H1| C[Parent break with nested M10 zone]
    C --> S[Slowing approach, balance, sweep and later reversal]
    H -->|W1| D[Weekly direction, frozen daily zone and objective]
    D --> T[First visit, H4 turn and later H1 retest]
    A --> Q[Independent account and executable quotes]
    R --> Q
    S --> Q
    T --> Q
```

Every branch can terminate early. Preserve the first failed condition and other observable flags. Do not make a successful descendant a condition for retaining its parent in the opportunity count.

## 1. Clock, geometry and history

Use a single ordered bid/ask tape. Chart prices are **bid** throughout these four experiments. The other side remains essential to [execution](EXECUTION.md). Use decimal or integer tick arithmetic. A tick `q` is the minimum valid price change in the pinned instrument specification. A price near a threshold is compared exactly after the specified rounding. Touch includes equality, a break requires strict passage.

- Use half-open time buckets. An observation at the right edge belongs to the next bucket. Intraday bars start on the UTC grid, including 00, 10, 20, 30, 40 and 50 minutes for M10 and 00, 04, 08, 12, 16 and 20 hours for H4. M10 and M15 require independent aggregation. Neither partitions the other. Build from ordered quotes or reconciled common five-minute children for geometry only.
- Use complete daily FX sessions ending at 17:00 America/New_York under a pinned timezone database and a verified source calendar. Label sessions by the local closing date. W1 combines that venue week's scheduled sessions ending with its last scheduled close. Exclude an independent Sunday stub. A documented shortened holiday session may be complete as a daily session. A missing expected session invalidates the input. This is a lab convention, subject to actual feed qualification.
- Build daily bars directly from the same tape. A New York close can cut through a UTC H4 bar. Never include the remaining hours of that H4 candle in a daily close or assign the whole candle to one day. Use only complete UTC intraday buckets for chart decisions. A partial bucket cannot supply an intraday pivot, departure or confirmation. Preserve its observations for fills, exposure, freshness, gaps and protective actions.
- Source stamp, receipt, bar end, final publication and effective action are separate events. A bar needs all scheduled inputs and finality evidence. Only observations known at the stated cutoff can be used. At a tied publication process larger charts before smaller ones. A setup recognized at that event cannot claim a just-finished child bar as a later confirmation. No chart can be revised backwards to enter an earlier trade.
- Five-bar pivots and four-bar formations require consecutive full intervals. Intraday formations cannot span a closure. For D1 and W1 consecutive means adjacent complete sessions or venue weeks, including documented scheduled breaks between them. Keep the actual gap in the record. A pivot can remain relevant over a weekend. Never fabricate flat bars to connect the sides.
- Before scoring, use a common eligible warm-up with at least **120 completed bars of W1, D1, H4, H1, M15 and M10**, plus at least 201 H1 bars for the slow comparison signal. A warm-up of 120 weeks is substantial. A smaller panel needs a separate declaration. Maintain the history of pre-existing touches and targets, but no funded trades, queued orders or retrospective parent setups. Respect the [date exclusions](STUDY.md) during warm-up too.

## 2. Confirmed swings and trend

At the specified cutoff use the latest 120 fully published bars of that grid. A high at i must exceed all four highs at i−2, i−1, i+1 and i+2. A low must be below all four corresponding lows. Require all five within the window. Earliest possible confirmation is publication of i+2. Equal extrema do not qualify. Discard both if an outside candle would qualify as both. Use separate chronological lists. Do not replace a point after seeing a better turn.

For long context require the last two confirmed highs to rise and the last two confirmed lows to rise. For shorts both must fall. Require alternating types among those four when sorted by center time. Reject a mixed or flat sequence. Call the latest high for a long or latest low for a short **K**, the continuation boundary, and the latest opposite pivot **P**, the protected extreme. A later close strictly beyond P against the trade cancels unfilled work. A missing trend does not grant the opposite direction.

For A/B and C freeze this reading immediately **before the departure bar starts** on H4 or H1. At this pre-departure snapshot the newest member of the four must be P. Subsequent trend maintenance accepts either alternating order provided both comparisons still agree. K must have been confirmed earlier. Require the first close through K after K's confirmation to be the departure bar itself. Check every intervening completed close, including late publications before accepting the formation. A close equal to K keeps it intact. A new wick through K is recorded but cannot by itself create the break. Parent selection occurs only after the following separation bar becomes final. Do not require the new impulse to turn into a confirmed pivot before arming.

D uses the last complete weekly reading at the review cutoff, in either alternating order. It does not wait for an extra weekly breakout after selecting the daily zone. The [D card](strategies/D.md) specifies the lower charts and renewal rule.

## 3. A reproducible supply or demand zone

The publisher shows areas of consolidation followed by decisive movement. He leaves the rectangle, size and break significance open to judgment. The following **four-bar proposal** makes departure, imbalance and freshness independently inspectable. It is deliberately narrower than many drawn examples.

| Feature | Demand, leading to buys | Supply, leading to sells |
| --- | --- | --- |
| Base b1, b2 | Two consecutive nonzero ranges overlapping by at least one tick of width | Same |
| Bounds | L is the lower of the two lows, H the higher high, width W = H − L | Same |
| Departure d immediately after b2 | Close above H, positive body at least W | Close below L, negative body magnitude at least W |
| For a required BOS | H < K and d closes above K | L > K and d closes below K |
| Separation e immediately after d | Entire range above H, with low(e) > H | Entire range below L, with high(e) < L |
| Imbalance interval | H to low(e) | high(e) to L |
| Near edge X, far edge Y | H, L | L, H |

For the overlap require `min(high1, high2) − max(low1, low2) ≥ q`. Require d to open within the base including its edges. A gap-open departure without an observed launch inside the base fails. A doji within the two base candles is permissible if it has positive range. Reject nonpositive W, missing ticks and invalid candles. The fourth bar may be a different color from d. An e wick touching the base fails. This definition uses the **whole consolidation** and differs from both a single last opposite candle and a three-candle gap taken anywhere in a leg.

Distinguish two uses of this geometry.

1. **Catalogued zone.** The base, departure and separation are enough to record a supply or demand interval. Catalogue both sides independently of the current trend for later target selection, nested refinement and D's daily scan.
2. **Structure-breaking zone.** Add the applicable already known K and a qualifying close at d. A/B and C need this on their parent charts. B's new M15 zone needs a break of the opposing child pivot, without a separate continuation-trend requirement on M15. A reversal of the correction is the point of that test.

Record each occurrence by immutable input, pair, grid, direction and the four source bar identities. Do not merge similar overlapping zones by eye. At each selection use only formations with all four bars in the latest 120 published bars of their own grid. Once selected, retain the original values to their own deadline, even as the rolling window advances.

## 4. What counts as used?

Begin observing freshness immediately after e ends, including time before publication. For demand, the first move from above to a bid at or below H consumes the approach. For supply, the first move from below to a bid at or above L does so. Record whether it lands inside the closed interval or jumps entirely through it. A bid gap across a previously unarmed zone consumes the opportunity without proving any executable visit inside. For an already active limit, the [committed fill rules](EXECUTION.md) take precedence.

Using the near edge means the defined open space has been traversed by price level on a normal return. It does not require a print at every price. A return only halfway through that space is a partial imbalance fill. It does not spend the base. A zone visited before it could be selected is unavailable. A first touch at the exact near edge spends that zone for **future setups**, even if the ask never fills a buy.

B, C and D can continue observing their original turn after first contact. That event starts a single finite opportunity. It never grants a second independent trial. B's later entry concerns a new lower base. D's concerns the broken H4 level. Repeated movement around the original area cannot redraw it. After contact, a completed bar on the **contact chart** closing strictly past Y against the trade cancels the unfilled attempt. Use M15 for B, M10 for C and H4 for D. Keep checking the parent's P at its own publication. Open positions retain executable stops even when the chart thesis changes.

## 5. Select the destination before the entry

Use the nearest untouched opposite zone, frozen at initial parent selection, on D1 for A/B and D, H4 for C. For a long, select the supply zone with the smallest lower edge strictly above both current bid and the planned parent top. For a short select the demand zone with the largest upper edge strictly below both current bid and the planned parent bottom. Use the latest separation end to break ties, then ascending zone identity. For D use the final observed bid of the completed review week. Use no mark from the next open.

Call the near edge of that opposing area **T**. If no candidate exists, retain a `NO_TARGET` record and take no risk. Do not substitute a farther objective to pass the reward screen. The bid returning to T before an order fills exhausts the idea, even for an unfilled short whose ask has not yet reached the projected exit. After fill, settle exclusively by the executable quote side. A new opposing zone cannot move the objective on an existing setup.

The [systems lesson](https://jeafx.com/lesson/building-trading-systems-2/) illustrates targeting an opposing imbalance. Other examples use a range extreme. The single choice here lets A and B share an objective and shows how often closer levels remove otherwise attractive trades.

## 6. Setup state and competition

| Event | Ledger consequence |
| --- | --- |
| New parent passes direction and base tests | Record the parent before target, timing, contact or account filters. A/B receive the same H4 key. |
| Parent published too late, no target, already spent, invalid context | Retire with reason. No hindsight attempt on a nearby area. |
| First return | Stamp first receipt and bid sequence once. Record direct fill eligibility and any confirmation clock separately. |
| Confirmation or expiry | Preserve pivot and zone identities and earliest valid availability. A signal that fails an account gate is consumed. |
| Order activated | Reserve one slot and the planned risk. A later signal cannot enlarge or replace it. |
| Entry, exit, cancellation, lapse | Reconcile one terminal disposition per intent and at most one funded trade per setup and candidate. |

For the descriptive A/B comparison keep a parallel observation record for **every** common key through its original chart deadline, irrespective of supersession, position or cancellation in either account. Count first visits on that record. A recorded visit cannot restore eligibility in a funded account.

Within a candidate, allow independent chart observations on overlapping parents for research. A newer eligible parent on the same grid supersedes **uncommitted** monitoring from an older one, with a reason. An already activated resting order keeps priority until its own cancellation or fill. Keep observing other keys for the signal ledger. Process simultaneous fresh attempts by earliest parent publication then ascending stable identity. Never retry a blocked attempt. A/B run separate accounts. A holding in A cannot veto B.

For A/B and C, retire unfilled work on a confirmed loss of the original parent direction, a close against P, a pre-fill target visit, the next scheduled session break or the end of the eighth full parent bucket following e, whichever comes first. A newly mixed swing sequence counts as lost direction. D has a weekly deadline. All child windows are upper bounds within those deadlines. Hard clock expiry precedes a quote exactly at the boundary. The first eight bars **after** B's contact exclude the contact bar. Only B's resting order expires at the end of the fourth M15 bucket after separation. D can confirm on its fourth eligible H1 retest bucket and enter in the next contiguous hour within its weekly cutoff. Publication arriving after an earlier deadline cannot revive a setup.

## Where this design could be wrong

The two-bar base omits longer consolidations. The strict e gap can reject a heavily traded area a human likes. An exact one-tick breach may be spread noise. The feeding venue may show a different high. New York sessions and UTC intraday grids can disagree on the weekly story. A single fresh target may remove nearly all of D's candidates. These are measurable sources of attrition. Report them before interpreting a return. Relaxing any condition after seeing the outcome creates another experiment.
