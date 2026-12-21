# How a chart becomes a decision

[Research guide](README.md) · [Primary sources](SOURCES.md) · [A](strategies/A.md) · [B](strategies/B.md) · [C](strategies/C.md)

**Draft for review, 21 December 2026.** These definitions make one interpretation testable. The named source lessons leave several choices to a human. A swing width, clock, entry lifetime or price rounding convention below is a lab proposal unless specifically attributed. Nothing here has been optimized or run.

## What the trader sees

Imagine a rising four-hour market selling off on the fifteen-minute chart. There are two trends. The plan seeks the **end of the smaller decline inside the larger rise**. The large chart answers which direction and where. The small chart answers when the decline might have failed. A pullback can also become a full reversal, so every setup needs a failure condition.

| Term | What can be observed | What the observation cannot establish |
| --- | --- | --- |
| Swing high or low | A local price extreme confirmed by later completed bars | The turning point in real time at the extreme itself |
| Break of structure (BOS) | A close beyond a prior swing in the prevailing direction | That continuation is certain |
| Change of character (CHoCH) | The smaller move first closes through its opposing swing | A change in the entire higher-timeframe trend |
| Liquidity pool | A prior high or low where stops might cluster | Actual stop quantities or owners |
| Sweep | Price trades beyond a prior level and closes back through it | Deliberate stop hunting or manipulation |
| Fair value gap (FVG) | A gap between the ranges of bars one and three around a directional move | Fair economic value, an untraded interval in bar two, or an obligation to revisit |
| Order block | A selected opposite candle near the start of a move | The presence, size or survival of institutional orders |
| Mitigation, fresh zone | A revisit or the absence of a revisit since formation | A particular institution filling or cancelling a position |
| Inducement, premium and discount | Possible traps, or position relative to a chosen range midpoint | A separate entry signal in this study |

[CL1 and CL2](SOURCES.md) emphasize a top-down continuation plan. The [timeframe lesson](https://comlucro.com.br/smart-money-concepts/tempo-grafico-timeframe/) also discusses wick breaks and sweeps at a higher-timeframe area. This study chooses closes for confirmation. It records sweeps for A and B and requires one for C. Requiring one for all three would test a different hypothesis.

## Information available at a decision

- Use complete, validated, same-feed **bid** bars for chart geometry. Retain the synchronized ask for trading costs and short exits. The [execution specification](EXECUTION.md) defines quote chronology. H4 starts at 00, 04, 08, 12, 16 and 20 UTC. H1, M15 and M5 start on the corresponding UTC grid. A bar includes its left edge and excludes its right edge. A quote exactly at the boundary belongs to the next bar.
- Aggregate from the same ordered observations. Open and close are the first and last bid, high and low their extrema. Parent and child bars must reconcile. Never derive M5 from H1 or pair a bid low with a separately timed ask low. Distinguish source time, observed sequence, bar end, publication and decision. A bar label alone supplies none of the later events.
- Require an explicit calendar. Scheduled full closures contribute no bars. Reject truncated bars for setup logic. No five-bar pivot, three-bar gap or lower-timeframe trigger sequence may span a closure. Mature higher-timeframe pivots and trend comparisons may span scheduled breaks. Keep all real reopen quotes for existing stops and marks. Unexplained absences, late revisions or uncertain ordering that could affect a decision invalidate the affected run. Do not silently compress time.
- Calculate on integer price ticks with exact ratios. Use the actual tick size `q`. In the examples `q = 0.00001` and one EURUSD pip is ten ticks. Equality is a touch, never a strict break. The account, costs and price grid must be pinned before results.
- Warm up all primary participants together. Require at least 120 complete H4, 201 H1, 120 M15 and 120 M5 bars, plus valid synchronized observations for them and any longer comparator requirement. Windows count scheduled full bars. Start pivot and formation histories from a declared common warm-up boundary. No warm-up entry, carried intent or cash change. Never revive a zone whose first contact was already in warm-up. Begin scored setup tracking with the first **new** parent confirmation after the boundary. Keep older pivots for context.

## Confirming the larger move

Use the same procedure on H4 for A/B and H1 for C. Use independent rolling histories for each timeframe.

1. A high at index `i` is strictly higher than the other four highs in `i−2 … i+2`. A low is strictly lower than the other four lows. Confirm only at publication of `i+2`. Equal extremes fail that side. Discard both candidates if one outside bar qualifies as both. Maintain separate chronological lists for highs and lows. No replacement of a confirmed point by a later, more impressive one.
2. At each parent publication, inspect confirmed pivots with centers in the last 120 full parent bars and two valid neighbors on both sides within that window. For longs require the latest two highs and latest two lows to rise, with centers in the order **low 1, high 1, low 2, high 2**. For shorts require falling highs and lows in the order **high 1, low 1, high 2, low 2**. An interleaved extra same-side pivot that destroys this ordering gives no trend. Do not skip a recent pivot to find an older pattern.
3. For longs require a parent close strictly above high 1 after low 2 and by the pivot bar of high 2 inclusive. The level high 1 must already have been confirmed before that close. For shorts require the corresponding close below low 1 after high 2 and by low 2. This is the continuation BOS. A wick-only record is insufficient.
4. The latest confirmed impulse end (high 2 for longs, low 2 for shorts) is the fixed target reference `T`. Its preceding pivot (low 2 for longs, high 2 for shorts) is the protected level `P`. Arm once on confirmation of that impulse end, provided the trend and BOS pass. An impulse key contains feed, pair, parent duration, direction, and both pivot times. A/B share the **same** H4 key. C uses an independent H1 key.
5. Reject a parent setup if a completed parent close breaches P against the trade or the price has already returned to T after the impulse-end bar. While armed or waiting, retire on loss of the trend test at a new parent publication, new parent impulse, breach of P on a parent close, bid touch of T, session break, or after eight further full parent bars. A replacement parent setup starts prospectively. Open trades keep their own exits.

**Example.** In chart units, lows 940 → 980 and highs 1060 → 1150 in the required order, with a close at 1080 through 1060, can establish an uptrend. Even if 1150 appears at noon, it needs two later full bars for confirmation. A supposed setup seen at 13:00 on that same H4 bar is unavailable. If the next two completed bars include a high of 1150, the strict high test fails.

## Marking the parent zone for A and B

For three consecutive, fully closed candles `x, y, z` a bullish gap exists when `low(z) > high(x)` and `close(y) > open(y)`. Its closed interval is `[high(x), low(z)]`. For bearish gaps require `high(z) < low(x)` and `close(y) < open(y)`, with interval `[high(z), low(x)]`. Width must be at least one tick. A doji middle candle fails. The three ranges may otherwise differ in size. This definition does not impose an extra volatility or volume filter.

For A/B consider directional parent gaps with all three candles between P's pivot bar and T's pivot bar inclusive. At parent confirmation choose the one with latest third candle. Demand that it lies strictly inside the P–T range and that no later bid bar, starting after its third candle, has overlapped it through confirmation. If it fails either check, retire this key. Do not fall back to an older, untouched gap. In A/B **both** need this parent gap. B's missing gap refers only to the later M15 move.

Wait for the first full M15 bar wholly after arming whose bid range overlaps the zone, including a boundary touch. Label it `t`. A bid already touching the zone between confirmation and the first eligible full child bar consumes the opportunity. A jump completely across the zone without an observed in-zone bid retires it. A close through the far edge (below for buys, above for sells) retires it, including on t. This close rule continues until a limit becomes active. C instead looks for the [first qualifying M5 sweep](strategies/C.md) and has no mandatory H1 gap.

## Confirming the smaller reversal

Use the latest 120 full execution-timeframe bars already **published before t starts**. Apply the same confirmed-pivot definition. Freeze the candidate references at that instant. If the previous bar is still awaiting publication it cannot supply a pivot. When t publishes, also check the intervening observations through the start of t for level integrity. Reject a spent level even if its breach became known late. At initial arming include the interval from the confirmation bar end through publication in target and zone checks. No pre-arm touch can be ignored.

| Condition | Long | Short |
| --- | --- | --- |
| Opposing pullback | Last two confirmed child highs descending | Last two confirmed child lows ascending |
| Break level K | Later of those highs | Later of those lows |
| Level still intact | No child close above K from its center through t | No child close below K from its center through t |
| Sweep reference J | Latest confirmed child low before t | Latest confirmed child high before t |
| Valid sweep at t | Prior bids since J's bar stayed at or above J, low(t) < J, close(t) > J | Prior bids since J's bar stayed at or below J, high(t) > J, close(t) < J |
| Confirmation c | First subsequent child close > K | First subsequent child close < K |

Check J's prior integrity only through the bar before t. A/B may proceed with a missing J or failed sweep. Record `absent`, `failed` or `present`. C requires `present`. For A/B a first touch with no opposing pullback or an already crossed K exhausts that key. For C check the first sweep event as described in its card. Same-bar sweep/contact plus break is rejected for all three. It gives no separate later confirmation.

Allow c in bars `t+1 … t+8` inclusive subject to earlier parent expiry or invalidation. Ignore a wick across K. Never move K during the wait. No qualifying close by the eighth bar means expiry. At c freeze the leg.

- Long origin `U` is the minimum low from t through c. Short U is the maximum high. Use the **last** actual bid at that extreme for ties. Long endpoint `V` is the highest high from U’s bar through c. Short V is the lowest low. Reject a zero range. B requires the first matching V bid strictly after the selected U and through c. Reject B if V occurred only earlier. V does not extend after c.
- Count only directional child gaps with all three bars from U's bar through c inclusive. Include a gap whose third bar is c. A gap completed by `c+1` cannot influence this decision. Select the newest by third bar, then reject if any later bar through c has touched its interval. An already used gap still **exists** for classification and cannot turn a failed A into B.
- A requires an associated fresh opposite candle. B requires zero directional gaps in this leg. C requires a fresh directional gap after the sweep and uses that gap directly. The cards specify the exact prices. A gap from a different, earlier leg is irrelevant. If U is the c bar, no three-bar child gap can exist.

These windows and strict comparisons trade sample size for reproducibility. A formation that needs one more bar to become a gap is a particularly important source of disagreement with hindsight chart markups.

## One pass through the decision

```mermaid
flowchart TD
  H[Confirmed higher trend and fixed objective] --> F{Parent chart}
  F -->|H4| A[Fresh parent gap, first M15 revisit]
  F -->|H1| C[First qualifying M5 sweep]
  A --> K[Freeze the opposing swing]
  C --> K
  K --> Q{Later close through swing in time?}
  Q -->|No| X[Record reason and retire]
  Q -->|Yes| G{Gap on the completed reversal leg?}
  G -->|No, M15| B[B tests a 70.2 percent pullback]
  G -->|Yes, M15| O[A needs a fresh block]
  G -->|Yes, M5| M[C uses the gap midpoint]
  G -->|No, M5| X
  O --> L[Check risk and wait for a later fill]
  B --> L
  M --> L
```

Every edge also requires valid data and an intact context. At simultaneous scheduled closes, first handle existing quote obligations in recorded event order. Process parent publications before child publications at the same receipt. A new parent may invalidate prior work but cannot grant eligibility to a child bar that has already begun. Count only newly completed observations, never scan backwards for a missed trade. Once classified, one key can generate at most one limit per independent candidate. The [account rules](EXECUTION.md) govern fills, cancellations and exits.

## Choices that materially change the strategy

| Decision in this draft | Reason to publish it before testing | Different research question |
| --- | --- | --- |
| Strict 2+2 pivots and chronological trend | Equal highs and confirmation lag can reverse the reading | Would a one-bar swing, a close-only zigzag or a wick break help? |
| Three bars and one tick minimum | Keeps gap detection independent of later returns | Does volatility-scaled displacement justify fewer trades? |
| Latest parent gap, first visit only | Avoids choosing a surviving zone after price has moved | Does repeated mitigation weaken the result? |
| No mandatory parent block or M15 sweep for A/B | CL1 gives multiple confluences without a unique mechanical conjunction | Is a sweep useful after controlling for the same context? |
| No mandatory H1 gap for C | Preserves its distinct sweep hypothesis | Is an H1 zone necessary? |
| Single price for each band, fixed expiry | Prevents treating a whole interval as the best fill | Does a different depth alter fill probability more than net return? |
| No manual news, session, momentum, spread-history or discretionary overrides | Avoids adding filters after chart inspection | A separate calendar or session experiment would require its own evidence |

No variant listed in the final column enters the primary comparison. Record any later change as a new trial with the motivation and the evidence already seen.
