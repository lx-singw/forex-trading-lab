# What do the five traders do differently?

**Forex Demo Lab · 21 December 2026 · Comparison of 23 proposals before implementation**

[ComLucro](comlucro/README.md) · [JeaFx](jeafx/README.md) · [Marco and Inter Equity](inter-equity/README.md) · [Trader Mayne](trader-mayne/README.md) · [ICT](ict/README.md)

**My count is eight entry families across 23 distinct rule sets.** I grouped trades by what price must have done at the decisive level before the trader can take risk. The five educators often identify similar locations. They can disagree so completely about timing that one buys during a decline, another waits for a recovery and a third prepares to sell a retest from below.

There are three broad ways these rules treat a level. **Eight** trade a return in the intended direction without requiring a move through an opposing extreme. **Fourteen** require such a move and trade against it, either during the breach or after a turn. **One** requires the original larger area to fail decisively and trades the retest from the other side. These are counts of proposed rules. The number of independent, profitable strategies is unknown.

## Why the order of events matters

Suppose a range runs from **100 to 110**. Assume a bullish plan, a farther objective of 135 where applicable, and all other conditions satisfied. The numbers are invented. Use the same box to isolate the decision even though the three actual rules build their boxes at different times.

| Proposed purchase | What must happen to 110? | What would make the other reading wrong? |
| --- | --- | --- |
| [Mayne E](trader-mayne/strategies/E.md) | **Still ahead.** Price goes below 100, closes inside, then confirms upward while 110 remains untouched. The trader aims for 110 | A prior touch of 110 has already consumed the destination |
| [ICT D · Judas Swing](ict/strategies/D.md) | **Already taken first.** Price trades above 110, then below 100 and recovers through the midnight reference. A farther high is the objective | A downside breach first disqualifies this version even if the day later rallies |
| [ICT E · Power of Three](ict/strategies/E.md) | **Broken afterward.** Price trades below 100 first, recovers inside and a separate strong candle closes above 110. The trader seeks the farther high | A move through 110 before the downside excursion invalidates this sequence. A return inside alone is insufficient |

The same bullish forecast can therefore produce three different trades. In one, 110 is the exit. In the second it is evidence of an earlier move. In the third it is a threshold that must be cleared to enter. This is why comparing only directions or marked zones overstates agreement.

## How the eight families were counted

A **sweep** here means a required move through a prior low on a proposed purchase, or a prior high on a proposed sale. An ordinary break in the intended direction does not count. A sweep need not close back inside. A rule that tolerates a sweep but can qualify without one is counted with the latter group. A limit is an instruction to trade only if the price subsequently becomes available. A market attempt uses an eligible quote once its conditions are known.

| Family | Decisive price sequence | Members | Count |
| --- | --- | --- | ---: |
| 1 | Rest an order at a newly formed area before any separate turn on its return | JEA-A, ICT-C | 2 |
| 2 | Confirm a directional break, then trade a pullback. No adverse sweep required | CL-A, CL-B, JEA-B, JEA-D, TM-D, ICT-B | 6 |
| 3 | Trade while the adverse level is still breached, before it recovers | IE-A, IE-B, IE-C, ICT-G | 4 |
| 4 | Recover inside and aim for the still untouched opposite boundary | TM-A, TM-E | 2 |
| 5 | Take both boundaries in order, recover inside and aim beyond the range | ICT-D | 1 |
| 6 | Sweep, break back through a smaller swing and await a passive retest | CL-C, TM-B, ICT-A, ICT-F, ICT-H | 5 |
| 7 | Sweep, recover, then enter at market after expansion through the opposite edge | JEA-C, ICT-E | 2 |
| 8 | Break decisively through the entire original area and trade its retest from the other side | TM-C | 1 |

Resolve the larger zone failure first. For the remainder, separate the eight rules without a mandatory sweep into direct returns and confirmed pullbacks. Of the fourteen requiring a sweep, four can act during the violation and ten wait. Of those ten, three trade a recovery inside a range, five require another return to a limit and two enter on expansion. Split the three inside-range entries by whether the opposite boundary is still a viable target. Every label is counted once.

**Why this refines the earlier estimate.** The [15-rule study](STRATEGY-COMPARISON-15.md) grouped by the bigger market idea and then the entry. The [initial ICT crosswalk](ict/BENCHMARKS.md) tentatively added Silver Bullet and Turtle Soup to those six families. Applying one entry test across all five traders still gives eight, with different membership.

- Silver Bullet and JeaFx A place orders for the first return to a formed area. Their clocks and definitions of the area differ. Neither requires a separate reversal after the return begins.
- Turtle Soup and Marco can take risk below a broken low. Marco first needs an outer recovery and an apparent smaller setup to fail. ICT G needs an older gap. That difference remains important for identifying opportunities.
- The previous sweep-and-turn group separates when the trader must still wait for a retest versus enter after price has already cleared the range. The two-sided Judas sequence also separates from a recovery aimed at an untouched boundary.

Eight is a practical convention. Merging the two kinds of inside-range recovery gives seven. Making Marco's prior trap a separate family from ICT G gives nine. The 8 / 14 / 1 rule counts above survive either change. Family numbers refer to this document only.

## All 23 rules on the same terms

Each ID links to the complete proposal. The letters after the hyphen are local to the educator. M5, M10 and M15 mean five, ten and fifteen minutes. H1 and H4 mean one and four hours. A gap refers to the space between first and third candle wicks in a specified three-candle formation. It does not prove that no trades occurred there. The stop column names the reference beyond which protection is placed. Each chapter defines quote side and buffer.

| Rule | Family | Sweep required | Order | Trigger and price | Stop reference | Objective |
| --- | ---: | --- | --- | --- | --- | --- |
| [CL-A](comlucro/strategies/A.md) | 2 | No | Limit | H4 gap return, M15 turn with a new gap, opposite candle edge | Turn extreme | Half at 2R, balance at H4 extreme |
| [CL-B](comlucro/strategies/B.md) | 2 | No | Limit | Same H4 return, no directional M15 gap, 70.2% of the turn | Turn extreme | Half at 2R, balance at H4 extreme |
| [CL-C](comlucro/strategies/C.md) | 6 | Yes | Limit | H1 plan, M5 reclaim and later break with gap already complete, midpoint | Turn extreme | Half at 2R, balance at H1 extreme |
| [JEA-A](jeafx/strategies/A.md) | 1 | No | Limit | Rest at a fresh H4 base before the first visit | H4 base | Opposing daily zone |
| [JEA-B](jeafx/strategies/B.md) | 2 | No | Limit | Same H4 visit, M15 turn and separation, return to the new base | M15 base | Opposing daily zone |
| [JEA-C](jeafx/strategies/C.md) | 7 | Yes | Market | H1 area, slowing M10 approach, failed push and forceful exit through the other side of the consolidation | Farther of nested edge and sweep | Opposing H4 zone |
| [JEA-D](jeafx/strategies/D.md) | 2 | No | Market | Weekly direction, daily area, H4 turn and closing H1 retest that holds | Daily zone | Opposing daily zone |
| [IE-A](inter-equity/strategies/A.md) | 3 | Yes | Market | H4 recovery, smaller participation break, then breach of the pullback level | Outer H4 extreme | Opposing H4 swing |
| [IE-B](inter-equity/strategies/B.md) | 3 | Yes | Market | A plus a further defense of the level before the breach | Outer H4 extreme | Opposing H4 swing |
| [IE-C](inter-equity/strategies/C.md) | 3 | Yes | Market | A through the breach, then first contact inside a deeper old block | Outer H4 extreme | Opposing H4 swing |
| [TM-A](trader-mayne/strategies/A.md) | 4 | Yes | Market | Weekly failure closes inside, enter in the next opening hour | Failed weekly extreme | Opposite weekly swing |
| [TM-B](trader-mayne/strategies/B.md) | 6 | Yes | Limit | H4 depth qualifies M15 sweep, later shift, return to breaker | Smaller sweep | H4 swing |
| [TM-C](trader-mayne/strategies/C.md) | 8 | No | Limit | Strong H4 close through the entire old block, return from the opposite side | Other edge of block | H4 swing in new direction |
| [TM-D](trader-mayne/strategies/D.md) | 2 | No | Limit | H4 area, forceful M5 shift, next candle confirms gap, midpoint | Pre-break extreme | H4 swing |
| [TM-E](trader-mayne/strategies/E.md) | 4 | Yes | Market | London range, first failed breach, separate M15 turn while inside | Failed excursion | Far edge or 16:00 London exit |
| [ICT-A](ict/strategies/A.md) | 6 | Yes | Limit | M5 sweep, strong shift and next candle confirms gap, near edge | Sweep extreme | Prior session extreme |
| [ICT-B](ict/strategies/B.md) | 2 | No | Limit | Strong M5 break, 62% retracement of the measured leg | Leg origin | Prior session extreme |
| [ICT-C](ict/strategies/C.md) | 1 | No | Limit | First aligned gap within a specified hour, same-hour return to near edge | Three-candle extreme | Prior session extreme |
| [ICT-D](ict/strategies/D.md) | 5 | Yes | Market | Both Asian edges taken in sequence, close through midnight reference | Second excursion | Prior session extreme |
| [ICT-E](ict/strategies/E.md) | 7 | Yes | Market | Quiet 08:30 New York setup, failed excursion then strong close beyond opposite edge | Failed excursion | Prior session extreme |
| [ICT-F](ict/strategies/F.md) | 6 | Yes | Limit | Break through the intervening swing after a sweep, return to its candle edge | Sweep extreme | Prior session extreme |
| [ICT-G](ict/strategies/G.md) | 3 | Yes | Market | First violation reaches an untouched older H1 gap, act while inside | Old gap far edge | Prior session extreme |
| [ICT-H](ict/strategies/H.md) | 6 | Yes | Limit | A retained only if EURUSD holds while GBPUSD extends its own extreme after the raid | Sweep extreme | Prior session extreme |

All eight ICT versions also exit remaining risk from 16:00 New York. Time cutoffs and full terminal settlement apply as specified in their respective studies.

## What the five approaches share

For each of the 23 proposals we can mark the reference area or level, the intended direction, an event that admits the trade, the point where the idea fails, and an objective that must still be available. Some start from a trend. Others start from a failed breakout or a prior session. All require enough room for a trade, even when the direction looks right. Their references to liquidity describe a possible explanation. These chart observations alone do not establish whose orders traded.

The definitions here belong to the lab. Some exact thresholds, confirmation candles, targets, filters and exits were supplied for reproducibility. Treating common risk settings as five educators independently agreeing would be circular. [Mayne's ICT interview](https://www.youtube.com/watch?v=znzq5E5K-iY) and [ComLucro's discussion](https://comlucro.com.br/esta-perdendo-dinheiro-no-trading-descubra-o-erro-e-como-corrigir/) document explicit connections. Resemblance alone does not establish who taught whom.

| Educator | The decision they emphasize in our proposals | Limits / market attempts | Mandatory sweeps | Exit differences |
| --- | --- | ---: | ---: | --- |
| [ComLucro](comlucro/EXECUTION.md) | Has the smaller correction turned, and did it leave a gap? | 3 / 0 | 1 of 3 | Half at 2R and the remainder at the larger swing, original stop retained |
| [JeaFx](jeafx/EXECUTION.md) | Is the origin of the move fresh, and is confirmation worth waiting for? | 2 / 2 | 1 of 4 | Opposing supply or demand, sometimes with a weekly plan |
| [Inter Equity](inter-equity/EXECUTION.md) | Which smaller level would earlier traders depend on, and when does it give way? | 0 / 3 | 3 of 3 | One outer swing target, shared protection beyond the initial excursion |
| [Mayne](trader-mayne/EXECUTION.md) | Which level failed, on what timeframe, and is the larger trade still valid? | 3 / 2 | 3 of 5 | One objective, with a London time exit in E |
| [ICT](ict/EXECUTION.md) | Where could price travel, and when is the entry actually available? | 5 / 3 | 6 of 8 | One common prior-session objective and New York exit clock in the lab |
| **Total** | | **13 / 10** | **14 of 23** | **20 full exits and 3 split exits** |

R is the initial gross entry-to-stop distance. Sixteen rules require at least 2R of room. The three ComLucro rules require more than 2R for a distinct second target. JeaFx D and the three Inter Equity rules require at least 3R. Nine rules have daily closing times. Neither the room requirement nor the stop specifies a realized payoff.

## When the same drawing gives a different trade

### A JeaFx base contains a gap, but the prices differ

The [JeaFx formation](jeafx/RULES.md) uses two base candles, a departure and a separation candle. For demand the last candle's low must be above **both** base highs. It is therefore strictly above the second base high. The departure between them is bullish. Those last three candles necessarily satisfy the [ICT bullish gap geometry](ict/RULES.md) on the same grid. For supply, reverse highs and lows. A gap alone says nothing about overlap of the first two base candles or the size and origin of the departure. The converse fails.

In the [invented JeaFx A example](jeafx/strategies/A.md), the base highs are 1080 and 1060, followed by a bullish departure and a separation low of 1130. That gives a three-candle interval from 1060 to 1130. A near-edge gap order would buy at 1130. JeaFx wants 1080. A later ask of 1130 could fill the first and miss the second by 50 points. This isolates the geometry. The H4 example does not satisfy ICT's M5 clock by itself.

### A gap at the break and a gap after the break

Assume the same M5 structural break closes at 09:00. CL-C must already have a completed gap at that time. ICT-A and TM-D use the breaking candle as the middle one and need the candle ending at 09:05. Those two gaps cannot be the same three bars. TM-D then wants the midpoint, ICT-A the near edge. A return at 09:02 might be available to a previously activated CL-C order and unavailable to both later rules. All times are illustrative.

### Three different uses of Fibonacci

With a hypothetical rise from 100 to 200, CL-B's 70.2% pullback gives an unrounded chart level of 129.8, subject to a no-gap turn and its spread convention. ICT-B's 62% gives 138 before rounding. TM-B asks whether the **sweep** reached 61.8–78.6% of the larger leg. A low of 130 passes that test. It still needs a later turn and can order at a different price entirely. Actual anchors differ. Agreement about a percentage band is weak evidence of identical entries.

## Which ideas can be consolidated?

**No two complete policies are identical. Two pairs do share exactly the same order on admitted signals under identical account conditions.**

| Relationship | What can be shared | What a future comparison must count |
| --- | --- | --- |
| [IE-B versus IE-A](inter-equity/BENCHMARKS.md) | The extra defense in B can remove an A event. Common orders retain the same decision, stop and target | The A trades B skipped and the later capacity that skipping them released |
| [ICT-H versus ICT-A](ict/strategies/H.md) | The pound comparison can remove an A signal. EURUSD price, trigger and expiry remain unchanged | Missing peer evidence separately from timely disagreement, skipped trades and later availability |
| [CL-A versus CL-B](comlucro/strategies/B.md) | One H4 opportunity and one M15 turn | Mutually exclusive. A directional gap disables B even when A has no valid block, so both can decline |
| [JEA-A versus JEA-B](jeafx/strategies/B.md) | Same initial H4 zone and daily objective | B changes price, activation and stop. A can already be stopped before B is eligible |
| [IE-C versus IE-A](inter-equity/strategies/C.md) | Same underlying path through the breach | C needs a different area and can become executable even if A missed its quote. No necessary B defense |
| [TM-B, C and D](trader-mayne/RULES.md) | Same initial H4 map | A smaller failure can keep the original direction. Failure of the H4 block itself creates an opposing plan |
| [All eight ICT rules](ict/RULES.md) | Same prior-session direction and target. A, B, F, G and H also share their morning swing map | On a day all eight qualify, the direction was fixed once. Agreement cannot be eight votes |

Removing the two pure filters leaves **21 order recipes** if that is all one consolidates. This is a count of potentially different orders. It does not replace the eight setup families. A filtered account can execute a later trade missed by its parent because an earlier position kept the parent busy. Nesting applies to raw signals before account restrictions.

The [nine starting conditions in the earlier comparison](STRATEGY-COMPARISON-15.md) gain four ICT starting points at the chart level — the shared morning map, Silver Bullet windows, the Asian box and the New York opening range. That makes 13 starting points. A shared starting point can generate opposite instructions, while different starting points can put two accounts into the same move. This number is useful for pairing opportunities only.

## What would establish genuine independence?

1. **Keep all 23 labels in the first comparison.** Record chart opportunities, eligible orders, actual fills, direction, exit cause and net account outcomes separately. On common origins count both, first only, second only and neither. A missed entry earns zero on that opportunity. Missing evidence stays unknown. Preserve every candidate's own clock and eligibility.
2. **Reconcile account rules before comparing money.** All five drafts propose at most 0.25% planned risk, a 1% daily entry pause and one commitment. ComLucro needs two legal halves, so 0.01 lot cannot be its total size on a 0.01 grid. The [earlier execution convention](trader-mayne/EXECUTION.md) takes the UTC day reference before charging financing, whereas [ICT's](ict/EXECUTION.md) takes it afterward. That rarely affects an intraday ICT order, but can change an overnight control's pause. For a future common run I recommend the pre-charge reference so carry counts toward the new day's loss. Preserve original results and disclose the adaptation. No execution rule was changed here.
3. **Measure the same risk at the same time.** Across all 253 unordered pairs, compare held time in the same and opposite directions, simultaneous stops, shared losing days, worst drawdown intervals and net daily equity changes. Retain flat days and also report overlap when at least one side is active. High signal overlap and high net-return correlation are different measurements. Sparse weekly trading can make correlation misleading.
4. **Test whether each extra condition pays.** Compare IE-B with IE-A and ICT-H with ICT-A first, including skipped winners and losses. Hold costs and starting capital constant. Use common eligible dates, chronological validation and a predeclared comparison budget. The 253 pairs are a descriptive inventory, not 253 tests from which to select a winner. Portfolio claims need a single risk budget and fresh evidence. The [proposed ICT study](ict/STUDY.md) sets out the data and validation constraints.

**Research status.** This is a comparison of the 23 written lab interpretations. It uses no market prices beyond already documented examples. No strategy implementation, backtest, trading activity or performance ranking was undertaken. The number of sources of independent after-cost return remains unmeasured.
