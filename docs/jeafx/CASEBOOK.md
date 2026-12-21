# What the examples actually show

[Research guide](README.md) · [Source catalogue](SOURCES.md) · [Test rules](RULES.md) · [Study design](STUDY.md)

The most revealing part of James's public EURUSD material is that a **miss**, an extra entry on a winning idea and a scratch trade are three different things. A strategy can look much better when one trade is counted several times. This chapter reconstructs the reported categories from his teaching notes. No historical tape was loaded, no returns were simulated and no outcome below belongs to this lab.

## How to read the casebook

The [2023 higher-timeframe EURUSD PDF](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf) identifies the exercise as a backtest on its cover. Pages 2–14 contain numbered chart examples. Page 15 summarizes the platform output, page 16 changes the counting convention and page 19 gives a second summary. Page numbers here count the cover. Links open the requested page where the reader supports PDF fragments.

The table uses the trade headings and written explanations, including indexed PDF text. A chart arrow or a projected target does not verify an actual fill. The notes give no complete quote sequence, amendments, contemporaneous ledger or independent verification. Numbers that disagree across text extractions remain unresolved. **The lesson-to-model mapping is analytical.** A case can illustrate a feature of an experiment without satisfying all its rules.

| Case and reported outcome | What the author describes | What a mechanical replay would need to decide |
| --- | --- | --- |
| [1 · Win](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=2) | A buy limit at four-hour demand during a rise, protection below it, daily supply overhead. | Closest precedent for [A](strategies/A.md). Freeze the entry before the first visit. A close-only detector arriving after the visit cannot claim that price. |
| [2 · Loss](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=3) | Price returns to daily supply, takes liquidity and breaks hourly structure. A short from supply seeks demand lower down. | A sweep and a break can both appear before a losing trade. Save the actual reference pivot and failure level. |
| [3 · Win](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=4) | Another sweep and a larger structural break precede a short towards the same higher-chart demand. | Record the two attempts separately. A rule for a more significant break must be set before seeing which attempt worked. |
| [4 · Win](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=5) | A return through a four-hour imbalance and a key level leads to a sale from hourly supply towards the range low. | A range objective differs from a fixed multiple of stop distance. Record which objective was available at decision time. |
| [5 · Miss](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=6) | Demand fails. The author identifies a fifteen-minute supply area for a continuation attempt. | Separate absent confirmation from a confirmed order that never filled. A later move does not resolve that distinction. |
| [6 · Break-even](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=7) | The first relevant return to four-hour demand leads to an hourly confirmation buy. | Clear evidence for a slower confirmation example. [B](strategies/B.md) fixes M15 as a lab choice. A scratch at the original entry can still lose fees. |
| [7 · Loss](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=8) | After four-hour demand fails, a downside break leads to a sell limit with protection beyond supply. | A lost buy thesis does not create an automatic sell. Require a complete, independently confirmed opposite setup. |
| [8 · Win](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=9) | A bearish shift after a sweep produces a sale from the zone associated with the break. The position is enlarged in stages. | One directional thesis can generate several profitable tickets. No scale-ins in the proposed four tests. Never import its reported return into them. |
| [9 · Break-even with a small gain](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=10) | A confirmed buy at demand is followed by another discretionary entry on a pullback. | Retain the author's category for this audit. A future lab ledger classifies by the exact net sum of all fills and costs. |
| [10 · Loss](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=11) | A sweep of lows, an upward break and a strong move prompt a demand limit. | Even a forceful departure can fail. Record losing retests and adverse gaps alongside clean continuations. |
| [11 · Win](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=12) | A fifteen-minute confirmation and a later thirty-minute break and demand retest participate in a rise. | A successful example of confirmation does not choose M15 over M30. Count the shared thesis and expose any additional risk. |
| [12 · Miss](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=13) | After upside objectives are reached, a possible sale in the new direction goes unexecuted. | A missed sell remains an observation. A hypothetical target hit cannot be booked as income. |
| [13 · Miss](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=14) | A further bearish confirmation opportunity is marked as missed. | Similar explanations may refer to related setups. A persistent origin key is needed to distinguish a second signal from a repeated annotation. |

## Three denominators for the same presentation

| Question | Arithmetic using the reported numbers | Interpretation |
| --- | --- | --- |
| What does the [dashboard](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=15) appear to count? | 11 of 14 = 78.57%, displayed as 79% | Individual entries, with the author's warning about extra entries and scratch classification |
| What fraction of grouped positions explicitly classified win or loss were wins? | 5 / (5 + 3) = **62.5%** | [Author's adjusted fraction](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=16), excluding two break-evens |
| What fraction of all ten grouped outcomes bear the heading “win”? | 5 / (5 + 3 + 2) = **50%** | Literal count of labels. The small gain in case 9 makes this different from a strict positive-net test. |

These calculations answer different questions. None is a forward win probability. Changing from 79% to 62.5% requires no change to a chart. The ungrouped results alone cannot recover the risk per thesis or a distribution of outcomes. The [author's rundown](https://jeafx.com/wp-content/uploads/2023/10/High-Timeframe-Strategy.pdf#page=19) describes 149 days and five missed opportunities. Only three numbered headings among the 13 say miss. There is no justified way to invent two more events, assume all are independent or equate 14 tickets with 14 decisions. Preserve the discrepancy.

The balance text also merits caution. The indexed end of case 2 and start of case 3 differ by ten dollars. The missed cases 12 and 13 show the same before-and-after pair as case 11 in the indexed copy, even though their own result is unavailable. A reported label, an OCR or indexing error and a new cash flow are distinct possibilities. A broker ledger or corrected source would be needed to resolve them. Never add that apparent increase three times. No copying of balances, reverse engineering of lot sizes or extrapolation of the reported five-month performance can establish an annual net return.

### Why the first touch matters

Suppose 100 hypothetical parent zones form. Forty expire untouched. Of the 60 visited, 30 confirm and only 12 deliver an executable retest. If the 12 fills make six units net in total, that is 0.50 per fill, 0.20 per confirmation, 0.10 per visited parent and 0.06 per original setup. Different denominators can make the identical rule look very different. These are **invented quantities**, with no connection to reported returns. Compare A and B first on common original setups, then on independently funded simulated accounts. A filtered subset is useful for diagnosis but cannot replace that comparison.

## Where C and D come from

| Source | Details that survive scrutiny | Details left open |
| --- | --- | --- |
| [February 2024 review](https://jeafx.com/february-2024/) | One EURUSD short combines slowing movement, a local sweep, a refined ten-minute supply area and a distribution reading. The author also reports that some prepared entries never filled that month. | No numerical momentum rule, fixed parent timeframe, unambiguous sequence of every price event, complete population or independently accessible transaction series. [C](strategies/C.md) is a proposed proxy. |
| [Asia liquidity study](https://jeafx.com/wp-content/uploads/2023/10/ALS-Strategy-EURUSD.pdf#page=11) | The public summary reports three wins among five trades across 134 days. Its reference is the Asian session range. | This separate exercise cannot be pooled with the higher-timeframe cases or used to estimate C's success at a ten-minute supply or demand zone. |
| [Swing guide, pp. 1–4](https://jeafx.com/wp-content/uploads/2025/02/jeafx-swing-trading-strategy.pdf) | The weekly chart sets context, the daily view narrows the idea and the hourly to four-hour charts provide confirmation. The illustrated GBP/AUD case describes a potential route from a zone to a higher target. | An illustration supplies no portfolio, costs or guarantee of an attainable target. [D](strategies/D.md) restricts the order of charts and fixes its exit policy. |
| [Trading systems lesson](https://jeafx.com/lesson/building-trading-systems-2/) | Gives examples of structured analysis, management, risk and scheduling decisions. | Example London-only and no-overnight rules are incompatible with some swing examples. Do not concatenate independent templates into one supposed master system. |

## What a trustworthy replication would require

Request or establish a versioned, prospective rulebook, all considered instruments and dates, the exact session and chart convention, archived quotes and spreads, original contemporaneous zone drawings, time-stamped orders and cancellations, grouped fills with realized costs, and a record of every failed, discarded and superseded experiment. Distinguish live brokerage, demonstration, replay and hypothetical examples. A dashboard, testimony or selected image cannot replace that chain.

For a future manual-versus-mechanical comparison, two reviewers could independently mark a chronological **development-only** replay with future candles hidden. Record their time, chosen zone bounds, target, planned trigger and invalidation before advancing. Compare first-touch agreement, direction, overlap in ticks, confirmation delays and the share left untradeable. Keep disagreements and abstentions. Review whether a faithful transcription is even possible before comparing returns. No reviewer may alter an earlier mark after the outcome.

The review encountered public 2023 EURUSD replay examples, a February 2024 EURUSD result and the swing guide's GBP/AUD illustration. A 2023 label on a teaching exercise need not date every on-screen context candle. Treat uncertain chart dates as exposure requiring review. No historical interval is certified fresh here.
