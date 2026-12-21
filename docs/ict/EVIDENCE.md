# What independent evidence would make an ICT trade convincing?

[Research guide](README.md) · [Teaching and attribution](SOURCES.md) · [Claims audit](CLAIMS.md) · [Study design](STUDY.md)

**Independent evidence review · 21 December 2026**

**The hardest part is knowing what the trader could still earn when the evidence arrived.** A trader acting during an excursion can be hurt by a continuing break. A trader waiting for a strong recovery can be right about the direction and find that most of the recovery has already happened. Counting both traders as winners whenever price eventually reaches the other side rewards hindsight.

This review looks for tests of the named ideas and for independent explanations of what the lessons show. I found no independent replication of the exact eight lab proposals with complete executable EURUSD observations, all costs and untouched chronological validation. There are relevant observations, including several negative results. Their strength varies.

| Evidence | What it can establish | What remains open |
| --- | --- | --- |
| Actual currency orders, dealer transactions and event studies | Some levels, hours and releases matter for trading activity and price dynamics | The current orders behind a particular candle and which side a retail trader could profitably take |
| Published research on other technical rules | How results change with market, horizon, comparator and search procedure | Whether the exact ICT decision sequence adds information |
| Researcher and commercial reconstructions of named models | Examples of implementable readings, contradictory results and pitfalls | Whether the implementation matched the lesson, the trade ledger reconciles and the winning choices were specified beforehand |
| Arithmetic on invented prices | A drawing can support multiple incompatible outcomes | How often any path occurs |

The questions and comparisons below are diagnostic ideas. Only the [study plan](STUDY.md) defines the proposed primary runs. The calculations here use published summaries or invented examples. No price series, evaluation window or order history was opened.

## The evidence for liquidity at an old high or low

Three findings by Carol Osler explain why two trades on opposite sides of the same line can both have a rationale.

1. [Support and resistance levels published by six FX firms](https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html) predicted some intraday interruptions. Results varied by currency and firm. A pause at a known level is a much less demanding outcome than a profitable reversal to a distant target.
2. [Customer orders at a large FX bank](https://www.newyorkfed.org/research/staff_reports/sr125) clustered around round prices. Buy stops, sell stops and take-profit orders had different distributions. Closing positions can slow a move near a reference. Stops beyond it can reinforce the move. A setup near a round price can mix both effects.
3. [Stop-loss cascades in currencies](https://www.newyorkfed.org/research/staff_reports/sr150.html) were associated with rapid moves and effects that could persist for hours. Even a correctly anticipated concentration of stops can work against an immediate reversal trade.

The [BIS account of FX execution in 2025](https://www.bis.org/publications/qr-202512/fx-trade-execution-landscape-through-prism-2025-bis-triennial-survey) describes a fragmented market where dealers match more than four fifths of customer trades internally. One broker's chart cannot reveal the full inventory of orders behind an old swing. The [BIS investigation of sterling's 7 October 2016 flash event](https://www.bis.org/media-releases/20170113-report-sterling-flash-event-released-markets-committee) attributed a sharp decline followed by a substantial recovery to several contributors, including thin conditions, option hedging and stops. Even that investigation used evidence beyond candles.

**Use observable descriptions.** Record which side crossed, by how much, when it recovered, which quote side moved and whether a position could have existed at the time. A targeted stop hunt, deliberate manipulation, a unique price-delivery algorithm or unfilled institutional inventory cannot be established from the path alone.

### The most directly relevant adverse finding

The [indexed abstract of Shepherd Mahadzva's September 2026 SSRN preprint](https://doi.org/10.2139/ssrn.7430998) describes six independently specified ICT or SMC rules on EURUSD, GBPUSD, AUDUSD and USDJPY. Across three ways of identifying sweeps, 65 of 66 combined selections in the reported evaluation favored continuation. A structural turn with a gap retracement also favored taking the other side in the author's tests.

Those **66 are selections across evaluation folds**. They supply neither a trade win rate nor 66 independent replications. The full event definitions, overlap, cost calibration, direction search and code could not be verified from the accessible abstract. The paper also reports a block detection error found by chart review and an example where tight stops made commissions decisive. It supplies reasons to test for implementation mistakes and continuation risk. Reversing a signal after learning its historical sign would produce a new hypothesis requiring its own evidence.

## A · Can a sweep, strong shift and fresh gap all earn their place?

[A](strategies/A.md) needs a particular sequence. A crossing against the plan must precede the first qualifying strong close in the planned direction. The gap centered on that shift becomes observable only after the following candle completes. A later order still needs a return. A wick below a low followed immediately by a rally is insufficient.

**A chart gap may contain many traded prices.** Suppose the first candle's high is 1.10000, the middle candle trades from 1.09990 up to 1.10080 and the third candle's low is 1.10040. The outer candles leave four pips between them. Every price in that interval could have traded during the middle candle. A visit to the upper edge *during* the third candle helped define the area and could not fill an order conditional on the completed formation.

Even on a later visit, a bid/ask of 1.10040/1.10052 does not fill a resting buy limit priced at 1.10040. That example assumes the number is the actual order price. Check the [lab quote conversion](EXECUTION.md) when translating from a chart line. [MetaTrader's order conventions](https://www.metatrader5.com/en/terminal/help/trading/general_concept) distinguish the executable sides. [CME's comparison of retail FX and exchange limits](https://www.cmegroup.com/articles/2026/the-limits-of-limit-orders-in-retail-fx-cfd-trading.html) also explains why an exchange queue and a dealer quotation cannot be treated as one mechanism. CME operates an exchange and has an interest in that comparison.

**A measured reaction can survive a placebo while the trade fails.** [Dhaval Barot's FVG study](https://mpmmarkets.com/research/does-the-fair-value-gap-strategy-work) reports reactions about five percentage points above matched random levels in four US index and metal futures. The apparent advantage in a coarse hourly simulation largely disappeared when exits were ordered using one-minute data. His procedure starts checking exits in the minute after the fill. That still leaves possible losses and gains inside the entry minute unresolved. The study tests different trades and markets. It motivates reconstructing the quote order before trusting the return.

For interpretation, retain the counts lost at each decision. Start with intact references, then raids, first shifts, strong shifts, completed gaps, activations, executable returns, stops and objectives. To isolate the gap, compare strong shifts with and without one at the **same available time**, including the extra candle and missed moves. A signal allowed to act one candle earlier has a separate timing advantage. [ComLucro C](../comlucro/strategies/C.md) requires its gap by the break. [Mayne D](../trader-mayne/strategies/D.md) centers the gap on the break but can proceed without a sweep. Neither alone isolates A's gap condition.

## B · Is the retracement depth special?

[B](strategies/B.md) fixes a 62% pullback into a defined move. A choice of anchor, width, order price, stop and holding rule can each change the observed payoff. A screen on where a prior low occurred, as in [Mayne B](../trader-mayne/strategies/B.md), changes eligibility. It does not place the same order. [ComLucro B](../comlucro/strategies/B.md) uses another leg, price and gap condition.

[Tsinaslanidis, Guijarro and Voukelatos](https://www.sciencedirect.com/science/article/pii/S0957417421012495) automated retracement identification across three equity markets. Wider zones increased the chance of identifying a bounce. Fibonacci and alternative zones showed no statistically distinguishable difference in price behavior in that test. In a [separate futures study](https://mpmmarkets.com/research/do-fibonacci-pullbacks-actually-make-money), Barot reports a positive result under a time exit that matched random purchases held the same way. His 50% and 38.2% constructions concern other ratios and long trades in other markets. Neither study determines the value of the proposed EURUSD rule.

**A mechanical reward improvement.** Take a rise from 100 to 200 with a hypothetical stop at 100 and objective at 200. Ignore all buffers and friction to isolate geometry.

| Depth measured back from 200 | Purchase | Loss distance | Gain distance | Gross reward per unit of risk | Chance of target first under a fair unit-step walk |
| --- | ---: | ---: | ---: | ---: | ---: |
| 50% | 150 | 50 | 50 | 1.00 | 50% |
| 62% | 138 | 38 | 62 | 1.63 | 38% |
| 70% | 130 | 30 | 70 | 2.33 | 30% |

Under the [two-boundary random walk result, theorem 2](https://web.stanford.edu/class/cs265/Lectures/Lecture17/l17.pdf#page=3), each filled trade in that artificial market has zero expected gross gain. The boundaries are fixed, steps independent and equally likely up or down, and there is no deadline. In practice deeper entries can also go unfilled. A reward floor can mechanically exclude shallower entries. A fixed cash-risk policy can increase units and therefore fees as the stop distance shrinks.

Keep the impulse and its endpoints frozen before the return. Count which depths were available, whether an order could be live and the fraction of initial opportunities that survive the risk screen. Comparing only filled trades at hand-picked ratios cannot separate price improvement, selection and trend exposure.

## C · Does the Silver Bullet clock contribute beyond activity?

[C](strategies/C.md) combines a prior destination, a gap and a time window. The first part is easily lost. In its [revised reconstruction](https://doesitrepeat.com/blog/ict-silver-bullet-backtest), Does It Repeat explains why inferring direction from the last swept side changed the question. The author instead chose among potential destinations before the gap. Several formulations produced different results. See the [claims audit](CLAIMS.md) for the distinction between a specific proxy and ICT's discretionary choice.

There are strong reasons for different FX behavior across the three windows even without a special trading pattern.

| New York local hour | Independent explanation | What would separate the explanations |
| --- | --- | --- |
| 03:00–04:00 | European participation and domestic demand. [Breedon and Ranaldo](https://www.snb.ch/en/publications/research/working-papers/2011/working_paper_2011_04) report local-hour currency and order-flow effects over ten years | Compare the clock with European business hours and holiday status. Keep the cases where the two local clocks shift relative to one another |
| 10:00–11:00 | In [1999–2004 interdealer EBS observations](https://www.federalreserve.gov/pubs/ifdp/2007/903/ifdp903.htm), euro-dollar and dollar-yen volume was elevated during the European and North American overlap. Spikes near 10 and 11 were plausibly associated with option expiry and the London fixing | Record distance to announcements, expiry conventions and actual benchmark time. Volume alone gives no direction. Historical conventions require rechecking for the scored period |
| 14:00–15:00 | Some afternoons include major scheduled information. The [Federal Reserve calendar for 28 January 2026](https://www.federalreserve.gov/newsevents/2026-january.htm) scheduled a 14:00 statement and 14:30 press conference | Keep release and ordinary days distinguishable using the schedule available then. Do not eliminate losing news trades afterward |

The [US](https://www.nist.gov/pml/time-and-frequency-division/popular-links/daylight-saving-time-dst) and [UK](https://www.gov.uk/when-do-the-clocks-change) change clocks on different dates. On 16 March 2026, 03:00 New York corresponded to 07:00 London. On 30 March it corresponded to 08:00 London. In those same two cases a 16:00 London fix corresponded to 12:00 and 11:00 New York respectively. Preserve the [named clocks](CLOCKS.md). A constant offset changes the question.

**The afternoon inherits the morning.** A prior objective may already have traded, or the account may be occupied. Report how many original plans remain eligible before each window. A later window's average among survivors cannot be compared casually with the morning's average across all plans. A separate clock test would need comparable opportunities outside the window, identical gap and destination rules, equal time to act and accounting for missed earlier signals.

## D · Does the Judas Swing identify a reversal early enough?

For [D](strategies/D.md) the ordering of the Asian range, midnight reference, excursions and recovery matters. A purchase requires an initial break of the upper edge, then a break of the lower edge and a close back above the midnight open inside the range. A single downside failure cannot qualify. An opening price is a clock convention. If the directional case is chosen by the end of the day, a move against it earlier in the day becomes easy to label as a false move.

The [NatTrade EURUSD Judas Swing exercise](https://nattrade.com/en/learn/smc-judas-swing.php) provides a useful nearby test. Across its stated 344 eligible days, the range broke on 326 and the author identified 275 signals. The reported fraction reaching 2R was 29.5% against 29.6% in a randomized comparison. These answer three different questions. Approximately 94.8% of eligible days had a breach, 84.4% of those produced a signal, and fewer than one third of signals reached that particular reward.

Several qualifications limit transfer. The report looks for a return after a breach of one side. It uses H1 bid observations, describes entry at the confirmation close and lists an Asian range ending at 09:00 UTC alongside a search beginning at 08:00 UTC. The overlap needs exact candle conventions before treating the reference as knowable at every decision. The opposite-direction comparison also uses a different stop. The study cannot establish the value of our two-sided sequence, midnight-open condition or result on executable quotes.

For a true comparison record every eligible date, including one-sided runs and the cases where the objective has already gone. Separate the time when price returned through an opening reference from the time it returned inside a range. An opening price near the edge and one near the center require very different recoveries. A market quote after a recovery must still offer enough distance to the destination.

## E · Can the three phases be identified before the third is over?

In [E](strategies/E.md) the range and adverse excursion precede a separate expansion test. The earlier range proxies accumulation, while the wrong-way excursion proxies manipulation. Neither observes ownership or intent. Measuring the length of the final phase from the adverse extreme gives the trader credit for the very evidence needed to recognize that phase.

**A path that looks purposeful can arise by chance.** Consider the same fair walk as in B, starting at 100, stopped at 96 or 104, whichever it reaches first. In this simplified illustration a dip means a visit to 99. There is no time limit, no drift, no spread and no trader choosing a side.

- The chance of reaching 104 before 96 is 4/8.
- The chance of first reaching 99 before 104 is 4/5. Once at 99 the chance of reaching 104 before 96 is 3/8.
- The chance of both dipping and then finishing at 104 is therefore 3/10. Among paths selected because they eventually finished at 104, **60% had dipped first**.

Yet at the dip the chance of the upside finish was only 37.5%. Buying there would gain five units or lose three, giving zero expected gain before costs. This is a counterexample to reading completed upward days backwards. It estimates no market frequency and omits E's real timing, range and confirmation requirements.

**A separate economic mechanism exists.** [Krohn, Mueller and Whelan](https://onlinelibrary.wiley.com/doi/full/10.1111/jofi.13306) report that the dollar tended to appreciate before FX benchmark fixes and depreciate afterward across nine currencies over 1999–2019. Timing moved with reference-rate arrangements. A flow tied to a benchmark can produce a recurrent turn without an engineered false start. A quiet interval followed by a scheduled announcement can also produce a sharp increase in both directions of movement. The [Federal Reserve's EBS study](https://www.federalreserve.gov/pubs/ifdp/2007/903/ifdp903.htm) records volume responses even to news close to expectations.

The [Websites and Systems Power of Three study](https://www.websitesandsystems.com/trading/strategies/po3-power-of-three) reports profitable US equity index results for a selected version but no profitable setting among the 48 examined for EURUSD and GBPUSD after costs. The publisher tests a range formed from 20:00 to midnight New York time, a London excursion, a later structural break and a resting order. That resembles parts of D and A as well as E. Pooling the three US indices would also count related moves. Neither their positive example nor their FX result settles the lab's separate morning expansion test.

Measure all eligible ranges and what follows the **first** qualifying excursion. Include days with no expansion, expansion before confirmation, both sides crossed, little room left, an unaffordable spread and a return to the wrong side. A permissive rule allowing any of those days to acquire a new direction afterward would make an apparently complete three-phase story far too easy to find.

## F · Which price changes roles after a failure?

For [F](strategies/F.md), an intervening swing and its specific candle must be recognizable before the raid and shift. The subsequent return to that candle is the trade under review. [Mayne C](../trader-mayne/strategies/C.md) instead starts with an entire older H4 area breaking. The word *breaker* can refer to quite different evidence.

[Chung and Bellotti's intraday barrier study](https://arxiv.org/abs/2101.07410) finds that more prior bounces can make another bounce likelier and that the effect can decay over time. That is useful evidence for recording age and visit history. It addresses defense of a level. The stronger proposition that failure transfers support or resistance to the other side still requires separate evidence.

The [Websites and Systems comparison of block types](https://www.websitesandsystems.com/trading/strategies/ict-order-breaker-mitigation-blocks) offers a useful warning about endpoints. Its one-hour table reports 67.5% bounces among returning breaker zones against 65.4% for comparison zones. The event there was a move of one average candle range before an adverse **close**. In the separate trading table the corresponding breaker variant with a 2R target won only 32.2% of trades and lost an average 0.22R after costs over 20 pooled markets. A stop can trigger intrabar before a successful closing-price test. The report uses its own interpretation of educational cards and aggregates markets, with no independent check here of individual orders. The 2.1 percentage point bounce difference is neither a net gain nor evidence of statistical significance.

**F places the order at the swing itself.** Its chosen candle's high for a purchase or low for a sale is K by construction. A plain retest of K under the same conditions would therefore pay exactly the same price. The incremental question is which candidates the candle's direction and range **exclude**. Start with the same eligible shifts, relax only those candle conditions in a separate comparison and track skipped signals as well as missed orders. A and F also differ in the required strength of the close and the time taken to finish the gap. A direct performance difference cannot be attributed solely to the rectangle.

## G · Can a trader act before the false break is known?

[G](strategies/G.md) combines a prior hourly gap with a move beyond a known smaller level. A trader entering during that move cannot require the same bar to finish back inside. That close is future information at the time of the decision. [Inter Equity A](../inter-equity/strategies/A.md) can likewise act during a breach, given a different preceding sequence. [Mayne A](../trader-mayne/strategies/A.md) waits for the completed weekly failure. The word *failure* hides a major difference in exposure.

**Historical evidence for the namesake deserves a careful reading.** In [*Are the Streets Still Smart?*, IFTA Journal 2023, Tables 4 and 5](https://www.ifta.org/assets/docs/journal_23.pdf#page=9), Davide Pandini tests daily interpretations of strategies from Connors and Raschke's 1995 *Street Smarts*. The September 2005 to September 2021 study reports a 37.0% cumulative EURUSD return and a 1.02 Sharpe ratio for its Turtle Soup variant. It also reports very low daily correlation with the breakout strategy. This is a positive result in a related market, with material differences.

- That version uses a Donchian channel and a trailing stop once profitable. The paper discusses closing unresolved FX trades after three days. Its general study rules permit changing direction and rolling positions. G has different eligibility and execution.
- The article presents multiple-testing and bootstrap analyses. Its daily observations do not resolve the order of an intraday penetration, gap entry, rebound and protective exit. I could not establish equivalent executable sides, financing, publication latency or a sealed later replication for the lab's rule from the report.
- A low daily correlation between a breakout and an infrequent reversal can reflect many dates when one account was flat. It cannot establish diversification during their worst common episodes.

**The competing explanation is a real breakout.** Keep every qualifying penetration, including those that never come back. Within the observable set, record whether price reached the old gap before the opportunity ended, whether an actual quote allowed entry and when a later recovery would first have been knowable. A later recovery can be a diagnostic outcome. Making it a retroactive eligibility test would selectively erase the risk G takes.

## H · Does the second instrument add information?

[H](strategies/H.md) asks whether GBPUSD adds information to an otherwise identical EURUSD opportunity from A. For a purchase EURUSD has already taken its own reference on the raid candle S. **After S**, the euro must hold above that extreme while sterling trades through its own S low by the specified confirmation point. Reverse the sides for a sale. Looking for sterling to hold during the original euro raid asks a different question. [Mayne's SMT lesson](https://www.youtube.com/watch?v=oiaI1nlxqjk&t=472s) was already in the [prior review](../trader-mayne/SOURCES.md), but the earlier fifteen proposals do not require this paired decision.

### A genuine disagreement can have an ordinary explanation

EURUSD and GBPUSD both express the value of one unit of foreign currency in dollars. At synchronous, frictionless prices, dividing the first by the second gives pounds per euro. Consider invented comparable prices at two instants, assuming both initial prices also mark the relevant reference lows.

| Instant | EURUSD | GBPUSD | Implied EURGBP |
| --- | ---: | ---: | ---: |
| Reference | 1.10000 | 1.25000 | 0.88000 |
| Later | 1.10010 | 1.24900 | approximately 0.88078 |

Sterling goes through its reference while the euro holds. The euro has strengthened against sterling. That statement alone cannot identify a future appreciation against the dollar. Both USD pairs could fall next. A sterling-specific shock could explain the disagreement without any new information about euro demand. The calculation uses simultaneous scalar prices for clarity. Dividing two separate candle lows that occurred at different times does not reconstruct an executable cross. [Fenn and colleagues](https://people.maths.ox.ac.uk/~howison/papers/fenn_fx_arbitrage.pdf#page=1) document the importance of executable pricing and short-lived discrepancies in actual FX triangles.

### A disagreement can also be entirely artificial

[Lan Zhang](https://www.sciencedirect.com/science/article/pii/S0304407610000540) shows how noisy, nonsynchronous observations bias a common covariance estimator based on the latest tick. The measurement problem deserves attention even though its size in H is unknown. [Basnarkov and colleagues](https://www.sciencedirect.com/science/article/pii/S0378437119316887) find no detectable one-minute lagged effects for most exchange-rate pairs in their study but some significant relationships. A fixed assumption that one pair always leads the other is hard to defend.

Suppose the last GBPUSD observation before an interval ends is above its old low. A delayed update then arrives bearing an earlier source timestamp and a lower price. Granting the old update to the decision before receipt creates foresight. Treating a demonstrably incomplete interval as proof that the old low held creates a different error. Preserve both clocks, both scheduled intervals, quote age, spreads, holiday coverage, gaps and the publication sequence. A peer bar known to have been finalized too late on a qualified feed misses the decision. Unsupported coverage remains unresolved. Forward-filling a missing peer bar cannot establish either agreement or divergence.

### How to separate the value of the filter from the value of A

The [Websites and Systems paired-market study](https://www.websitesandsystems.com/trading/strategies/irl-erl-smt-divergence) reports that imposing a divergence condition did not rescue its two multi-timeframe constructions. The authors disclose an earlier sequencing bug. They examine a peer **failing** to make the corresponding new low during a sweep and require an inversion gap. This differs from H's later extension by the peer. There is a further denominator ambiguity. The daily table's paired-market row counts 1,562 trades, exactly the 740 in its FX row plus all 822 in its three-index row, while the note excludes the Dow from the paired test. A symbol-level ledger would be needed to resolve the scope. The published aggregate cannot supply the incremental return of H.

1. On qualified common coverage, match the A and H opportunities before account restrictions. A shared admitted signal must retain the same planned trade. Waiting beyond A's signal publication for another peer update would violate the paired design.
2. Distinguish admitted, rejected by the filter, too late and unknown. A missing peer history is a data limitation. Count it separately from a valid signal left out deliberately.
3. In a hypothetical independent opportunity ledger with identical timing and size, H's gain over A equals the negative of A's net results on the trades deliberately excluded. For example, dropping two losses of 1R and one gain of 3R improves the count of avoided losses while costing 1R. Funded results can also change through later availability, drawdown limits and position size.
4. Evaluate the whole account against A on aligned dates, including inactivity and simultaneous losses. H can improve the average among filled trades and still earn less in total. Passing the same opportunity twice through related dollar pairs also supplies no second independent trade.

## How to weigh the whole set

The broader technical-trading literature offers evidence in both directions. [Hsu, Taylor and Wang](https://www.cicfconf.org/sites/default/files/paper_412.pdf#page=1) report predictability and profitable rules after adjusting for a search of over 21,000 rules across daily currency series. [Neely and Weller](https://files.stlouisfed.org/files/htdocs/wp/1999/99-016.pdf#page=2) report stable intraday patterns without excess returns for their tested rules under realistic hours and transaction costs. Scale, implementation and comparison group matter.

Three precautions are especially important here.

- **Measure the common daily premise.** All eight proposals inherit the [directional proxy and destination](RULES.md). A strong common result might be attributable to yesterday's close location. An apparent failure might stem from a destination already consumed before the trading window. Count those cases by date and direction before interpreting any entry rule.
- **Keep related opportunities together.** A, B, F, G and H can involve the same morning. A late C attempt can also depend on the same underlying move. Use matched calendar observations and preserve serial dependence. Repeated trades during one market shock do not supply independent tests. Web reports from the same publisher can share code, history and flaws across articles.
- **Count the decisions tried.** Choosing among ratios, gap edges, sessions, displacement thresholds, peers, targets or even the two directions after seeing results introduces selection. Preserve all trials and failures, control the declared comparison family and evaluate on untouched dates. A revised model belongs to a later study. A favorable gross number without executable net value is insufficient.

## Search boundary and prior exposure

The review sought the named models, their observable components, competing mechanisms and contradictory findings in public material. It includes research articles, institutional reports, author manuscripts, indexed abstracts and third-party reconstructions. Several commercially published analyses provide summaries only. The SSRN finding above was available through indexed text. No private account was audited and no external ledger, trade list or software implementation was independently reproduced.

Record exposure to reported aggregates and methods alongside the [casebook](CASEBOOK.md) and [claims audit](CLAIMS.md). Relevant source coverage includes historical daily currency work through 2015, 1999–2004 EBS activity, 1999–2019 FX fixings, the 2016 sterling episode, 2005–2021 daily Turtle Soup results, the 2025 BIS survey, 2019–2026 index and metal futures work and 2018–2026 Silver Bullet comparisons. The commercial summaries include the following periods.

| Published comparison | Scope visible in the report |
| --- | --- |
| NatTrade Judas Swing | EURUSD H1, June 2025 through September 2026 |
| Websites and Systems Power of Three | 19 markets, 20 November 2024 through 19 November 2026 |
| Websites and Systems blocks | 20 markets, some histories from 2002, through 3 December 2026. Coverage differs by symbol |
| Websites and Systems SMT | Seven markets, 2019 through 15 December 2026, with divergence evaluated on selected pairings |
| Mahadzva | Four major FX pairs, exact exposure dates unresolved from the abstract |

These are literature exposures. A reported aggregate, a chart example, prior lab use and a newly inspected quote archive are distinct forms of exposure. Preserve those distinctions and check the [project context](../CONTEXT.md), [plan](../PLAN.md) and [study](STUDY.md) before making any eligibility decision. This review releases no dates and changes no risk or account permissions.
