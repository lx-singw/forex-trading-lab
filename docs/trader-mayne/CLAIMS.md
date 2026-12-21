# What did Mayne's numbers actually measure?

[Guide](README.md) · [Source trail](SOURCES.md) · [Swing failure chapter](strategies/A.md) · [Evidence](EVIDENCE.md) · [Study](STUDY.md)

**The distinction that matters most is the order of events.** A market can eventually travel in the anticipated direction after going far enough the other way to close a position at a loss. That one fact separates a statistic about a chart from a statistic about a trading account.

This is a paper audit of published descriptions and arithmetic on 21 December 2026. No raw market observations were requested or evaluated. The publisher's statements, secondary accounts, calculations and proposed future measurements are distinguished below.

## 1. The weekly Bitcoin headline

[Mayne's video of 5 January 2026](https://www.youtube.com/watch?v=pmiSf7txM60) uses a 91% win-rate headline for a four-year Bitcoin swing failure pattern study. [Benzinga's account](https://www.benzinga.com/crypto/cryptocurrency/26/01/49703712/this-bitcoin-chart-signal-has-91-accuracy-but-heres-why-it-could-be-different-this-time) describes 22 weekly occurrences since March 2021, 20 followed by a move exceeding 10% against the failed break and 16 associated with major turns. [Webull's copy](https://www.webull.com/news/14151323543749632) is syndication of that account. Count the story once.

| Question | Calculation from that report | What remains unknown |
| --- | ---: | --- |
| How often did the reported opposite move occur? | 20 / 22 = **90.91%** | Starting price for the 10%, elapsed time allowed, stop path and exact event list |
| How often was a major turn labelled? | 16 / 22 = **72.73%** | Prospective definition of major, window used and whether the label was assigned after the outcome |
| How many observations lack the reported move? | 22 − 20 = **2** | A missing move need not mean a realized loss. A position could expire or never open |
| How often did a net profitable trade close? | Unavailable | Fill, size, losses, financing, fees, exits and treatment of conflicting signals |

The two reported classifications are not disjoint. If both refer to the same 22, at least 14 and at most 16 cases belong to both groups. Without the cross-tabulation one cannot assert the exact intersection. The four-year language is also approximate. March 2021 through early January 2026 would span more than four years if the end date were publication. Establish the actual first and last included observations, including censoring of recent signals, before quoting an annual frequency.

**Sensitivity to one label.** With the denominator fixed, changing one of the 20 successes to a failure gives 19/22, or 86.36%. Changing one failure to a success gives 21/22, or 95.45%. As a scale illustration only, the [Wilson interval](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm) at z = 1.96 for 20 independent successes out of 22 identically distributed trials would be about 72.2% to 97.5%. Independence, complete inclusion and a fixed endpoint are unverified. Nearby weekly events can share one long trend. That interval cannot be assigned to a strategy's future profitability.

### A counterexample with no market data

Suppose a hypothetical failed upside break closes at 100. A subsequent sale is available at 100 and the protective level is 103. The two following sequences contain exactly the same extremes.

| Ordered path after entry | A fall beyond 10% from 100 occurs | Which exit happens first with an objective at 89? |
| --- | --- | --- |
| 100 → 104 → 89 → 96 | Yes | Stop on the initial rise |
| 100 → 89 → 104 → 96 | Yes | Target on the initial fall |

The path that stops first can still meet the reported excursion criterion. If those prints were the only tradable quotes, a stop at 103 might be filled worse than 103. The lesson is especially important for a weekly candle. Its high and low do not disclose the sequence or the executable side.

### What a replication would need

1. Obtain the selection rule and complete annotated event list, including rejected pivots, overlapping weeks, simultaneous failures on both sides and periods without a trade. Lock venue, spot versus derivative, price index, time zone, weekly cutoff, history revision and start and end dates.
2. Identify when the original swing became known. Record the failing candle's close and the first subsequent executable price. A wick visible on Wednesday cannot certify a weekly close. Report the gap between chart close and entry.
3. Freeze the exact reference price, direction, strict inequality, horizon and whether a stop terminates the observation. For sales a strict move beyond 10% from a positive price P requires a price below 0.90P. For purchases it requires above 1.10P. A recovery from the extreme and a return on an executable entry are different measurements.
4. Keep separate counts for occurrence, opposite excursion by deadline, objective before stop, net profit, no fill and unresolved tail. Show a complete ordered trade ledger with venue fees, funding and any leverage constraints. Retain right-censored cases and declare how they affect every denominator.
5. Do not replace unavailable definitions with our EURUSD assumptions. A replication would be a separate Bitcoin research project. [TM-A](strategies/A.md) is a proposed FX transfer with its own objective. It cannot reproduce the headline by design.

## 2. Yesterday's high or low

In [Episode 22](https://www.youtube.com/watch?v=VBkNvQCaAMM), Mayne describes five years of Bitcoin, Ethereum and Solana evidence. The publisher's description says roughly four days in five trade past at least one prior daily extreme, roughly five weeks in six do the corresponding weekly version and the monthly rate is higher. The accessible description does not supply a full table of counts by venue, instrument and period. Do not turn the fractions into a claimed sample size of five or six.

The [automated chapter summary](https://videohighlight.com/v/VBkNvQCaAMM) gives figures whose weekly and monthly ordering differs from the description. It also discusses close location, timing of a sweep and triggers in premium versus discount. The original chapter markers at [13:44](https://www.youtube.com/watch?v=VBkNvQCaAMM&t=824s), [21:19](https://www.youtube.com/watch?v=VBkNvQCaAMM&t=1279s), [34:01](https://www.youtube.com/watch?v=VBkNvQCaAMM&t=2041s) and [41:26](https://www.youtube.com/watch?v=VBkNvQCaAMM&t=2486s) are useful pointers. The summary does not resolve the denominator, weights, hours or journal selection. Its extra percentages are excluded from the proposed rules.

Let H mean today's high strictly exceeds yesterday's high and L mean today's low strictly undercuts yesterday's low. A count of H or L equals H only plus L only plus both. Counting H and L separately and summing them double counts outside days. A claim about either boundary leaves direction, order, available reward and the path from entry unresolved.

| Invented 100-day population | H only | L only | Both | Neither | At least one | Upper side first |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Balanced with upper side first on five of ten outside days | 35 | 35 | 10 | 20 | 80 | 40 |
| Directional with upper side first on all ten outside days | 60 | 10 | 10 | 20 | 80 | 70 |

Even with 80 in both rows, a forecast that the high will be first succeeds on 40 versus 70 days out of 100. Restricting to the 80 moving days would give 50% and 87.5%. Selecting only those days before entry would require advance knowledge of which ones move. The example assumes unambiguous order. Unknown ordering needs its own column.

For future research keep the full calendar, scheduled early closures and separate neither, high-first only, low-first only, both high-first, both low-first and ambiguous classes. Record opening gaps, previously spent targets, equality, previous range width and prior close location. A zero prior range has no defined relative closing location. Condition only on information already available at the forecast time. A reference level reached before a setup becomes tradable is no longer an available target for that setup.

A continuous crypto day and an FX trading day have different boundaries. The same FX quotes can produce different extremes under UTC and New York closes. A similar rate after converting clocks would still be a descriptive observation. [TM-E](strategies/E.md) asks a different question involving a false move and a later directional confirmation inside a specified London session.

## 3. Personal performance, reward multiples and selection

[Chart Academy](https://www.chartacademy.com/instructors/trader-mayne) advertises aggregate profits. [Breakout's companion guide](https://www.breakoutprop.com/guides/smart-money-concepts/) discusses a broad personal hit-rate range and planned reward multiples. The [September breakdown](https://www.youtube.com/watch?v=Io9iQUWdq54) explicitly selects successful recent trades. A personal total, a journal subset, a pattern count and a series of examples all answer different questions. Kraken's [acquisition announcement](https://blog.kraken.com/news/kraken-acquires-breakout) documents a corporate transaction. It conveys no strategy audit.

For a toy account with every win exactly +2 gross risk units and every loss exactly −1, averaging c units of additional costs per trade, net expectation per trade is `3p − 1 − c` for win probability p. At zero cost break-even is one third. At a hypothetical 0.12 units of cost it is 37.33%. At a fixed +3 instead it would be 28% at that cost. Variable targets, partials, gap losses and financing break the simplified assumptions. The actual denominator must include all closed trades and cash flows. An attractive gross multiple alone cannot make those assumptions true.

For an audit request gross and net ledgers, complete loss and fee history, funding and withdrawals, size changes, overlapping positions, unrealized losses, personal versus business income, and evidence distinguishing investment holdings, funded evaluations and trading accounts. Avoid personal identifiers in research records. No such reconciliation is established by the reviewed public material.

## 4. What happened when others tried to formalize the method?

Two independently authored reconstructions deserve separate treatment. They selected different instruments and encoded different parts of the teaching. The following numbers belong to those authors. We inspected their written reports only.

**Failure to obtain a useful sample.** [Does It Repeat's August 2026 report](https://doesitrepeat.com/blog/ict-trader-mane-whiteboard) studied a Nasdaq proxy from 2018 into 2026 and a GBPUSD comparison covering portions of 2024–2026. Its stricter five-minute continuation layered weekly, daily, four-hour and hourly conditions. From 781 aligned Nasdaq days the author counted 74 with a fresh qualifying hourly area, ten timely visits, three triggers and one admissible order. The four strict variants recorded 1, 1, 0 and 3 Nasdaq trades respectively. Multiple variants could respond to the same market episodes. Removing location from the first yielded 109 trades averaging −0.198R. The report used one-minute fill logic and a different cost approximation. These numbers cannot settle TM-D. They give a specific reason to preserve *where* opportunities disappear, before inspecting returns.

**A strong dependence on instrument and clock.** [The Trade Method's reconstruction](https://thetrademethod.com/setups/ict-made-simple.html) reports 13 winners among 28 daily Bitcoin trades, with +68.6R total before costs. That is 46.43% winners and +2.45R mean in its illustrated specification. The publisher's broad US-stock result is −0.05R per trade over 26,629 trades. Its five-minute versus hourly pairing on a smaller group also has negative mean results. The author's defaults include a different trigger and 1.5R threshold. There is no common portfolio, order model or EURUSD sample tying the rows together. Overlapping shares are not independent market histories.

The first study can be too selective while a broader variant loses after costs. The second can have a positive Bitcoin average with fewer than half its trades winning. Neither contradicts a different claim about weekly opposite excursions. Require exact definitions, signed after-cost results, counts and dates side by side before claiming a contradiction or a replication. Record exposure to the reported Nasdaq and GBPUSD periods, Bitcoin since 2016 and US-market summaries alongside the [other prior knowledge](SOURCES.md). No underlying bars or protected lab data were opened.

## 5. Disposition

Preserve the 22-event report as previously seen Bitcoin evidence. Treat the multi-asset directional claims as prior knowledge even if the dates cannot be pinned down. Neither was used to set a return target, choose a winning threshold or qualify a validation period. No advertised percentage belongs in the lab's expected performance field.
