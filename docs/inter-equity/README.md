# Marco Accettone and Inter Equity Trading

**Forex Demo Lab · Public research for review · 21 December 2026**

[Source audit](SOURCES.md) · [Published examples](CASEBOOK.md) · [Independent evidence](EVIDENCE.md) · [Worked example](WALKTHROUGH.md) · [Decisions before implementation](REVIEW.md)

**The three ideas can describe one trade.** In [Inter Equity's EURUSD lesson](https://www.youtube.com/watch?v=PoONcoyUVAI), price has crossed a daily extreme and a possible buying area has been drawn. The presenter still has no entry. A later decline takes smaller lows and reaches the earlier area. The presenter interprets that decline as trapping impatient buyers and attracting sellers. The narrated purchase targets highs. The [timestamped case review](CASEBOOK.md#41-one-long-with-several-explanations) explains what the sequence establishes and which prices remain unknown.

Marco Accettone, also known as Marco Trades, is one of the two founders listed by [Inter Equity Trading](https://interequitytrading.com/Home), alongside Abid. Its public education covers forex and futures. Marco's [Da Vinci appearance](https://www.youtube.com/watch?v=T_djSNBmV00) and [liquidity curriculum](https://www.chartacademy.com/masterclass/liquidity-trading-system) link direction, inducement and entry. Credit for a team presentation stays with the channel unless its speaker can be established. The [source audit](SOURCES.md) explains attribution, paid offerings, referral disclosures and the limits of public performance claims.

## Three questions for the lab

| Read the chapter | What changes | What it can cost |
| --- | --- | --- |
| [A · Da Vinci](strategies/A.md) | Start with a prior target and a larger sweep. Require a convincing smaller break, then act when price crosses the pullback level the other way | The move through the level can accelerate and hit the stop |
| [B · Engineered liquidity and inducement](strategies/B.md) | Ask for one additional visible defense before taking A's entry | A strong move may leave without supplying that extra evidence |
| [C · Liquidity-block precision](strategies/C.md) | Keep A's context, identify a block in the original sweep and wait deeper for its first touch | The better-looking entry may never trade. A larger position can lose more in a gap |

**Da Vinci is the named model.** A, B and C are the lab's labels. B and C change separate parts of A. B can qualify when no usable block exists. C can qualify without B's additional defense. A simple sweep control S shares the same larger opportunity with no requirement for a smaller breakout. These are four proposed decision paths across three research questions. They never represent four votes for a larger position.

### Watch the same low four ways

In the [invented purchase](WALKTHROUGH.md), a visible low is at 1.11100. The original block starts at 1.11040. A high at 1.11600 was chosen beforehand as the objective.

- **S** can act on the first bid below 1.11100 once the low is confirmed.
- **A** can join S only if a completed upward break preceded the undercut.
- **B** also needs a fresh pullback toward that low and a strong close before the undercut.
- **C** waits for the lower area at 1.11040. A turn one point above it can leave C flat.

The bid reaching a level does not ensure a buyer can pay that price. The worked tape includes the actual hypothetical ask, delay, slippage, sale mirror, missing entries and a gap beyond protection. Market charts and observed returns have not been used to construct the example.

## Three findings that matter for review

1. **The earlier trade might never have existed.** A JeaFx demand entry or a ComLucro confirmation might occur before Marco's entry. The [comparison design](BENCHMARKS.md) checks actual simulated exposure, stop side and event order before calling it a shared event. Even a perfect match cannot identify who supplied another trader's fill.
2. **A sweep can continue.** [New York Fed research](https://www.newyorkfed.org/research/staff_reports/sr150.html) finds rapid currency moves near stop clusters. The [independent review](EVIDENCE.md) also shows how the bid can cross a low while the midpoint never moves. A picture of a trap cannot establish intention or a profitable reversal.
3. **Precision changes risk.** In the [invented gap calculation](EXECUTION.md), the earlier purchase loses USD 45.57 and the deeper one USD 67.51 despite both initially budgeting under USD 25. The latter took more units. Neither stop guarantees a maximum loss.

## Reading map

| If you want to check | Document |
| --- | --- |
| Exact publications, transcript quality, instructor identity, conflicting statements and reported payouts | [16 source groups and prior exposure](SOURCES.md) |
| Examples across euro, Dow, Nasdaq, gold and USDJPY, including skipped entries and what cannot be reconstructed | [Casebook](CASEBOOK.md) |
| Whether price clusters, stops or order flow support the reasoning | [Independent evidence](EVIDENCE.md) |
| When a swing, break, reaction and block actually become usable | [Rules and decision diagram](RULES.md) |
| The same full purchase and reflected sale, with changed observations | [Worked tape](WALKTHROUGH.md) |
| Spreads, fees, size, protection, financing, pauses, gaps and restart behavior | [Execution and account arithmetic](EXECUTION.md) |
| How to compare earlier entries, common losses and missed winners | [Benchmarks and shared opportunities](BENCHMARKS.md) |
| Controls, data eligibility, chronological separation, primary comparisons and statistical limits | [Proposed study](STUDY.md) |
| What a future implementation must demonstrate on invented inputs | [64 acceptance cases](VERIFICATION.md) |
| Where a different reader might choose a different target, timeframe or candle | [Review register and blind reading exercise](REVIEW.md) |

## Proposed choices and limits

The initial design fixes four-hour and fifteen-minute UTC bars, EURUSD, one position, a three-risk-distance minimum to an existing objective, one full exit, 0.25% planned loss budget and a 1% daily entry pause. It uses two existing lab cost scenarios. These are research choices. Published examples also use other timeframes, partial exits and moving protection.

Three candidates, S and twelve controls under two costs and two chronological partitions yield **64 proposed study cells**. The three [ComLucro](../comlucro/README.md) and four [JeaFx](../jeafx/README.md) proposals require compatible implementations and qualified data before comparison. No dates have been assigned. The [project constraints](../../AGENTS.md), [context](../CONTEXT.md), [plan](../PLAN.md) and prior exposure exclusions remain in force.

Public descriptions and accessible transcripts leave some chart labels, dates and discretionary decisions unresolved. The review did not inspect private training, independently reconcile the advertised payouts or verify a complete broker ledger. **No implementation, strategy tests, market replay, terminal changes or orders were performed. No after-cost advantage is established.** The work is ready for research review.
