# ICT-H · SMT divergence

[Overview](../README.md) · [Sources](../SOURCES.md) · [Published examples](../CASEBOOK.md) · [Shared rules](../RULES.md) · [Execution](../EXECUTION.md) · [Worked prices](../WALKTHROUGH.md)

**When EURUSD has already swept a low and turned, does GBPUSD making a fresh low while EURUSD holds its own add information?** H is an admission test on [A](A.md). It trades EURUSD only. It cannot create a position when A has no raw setup.

## Two very different comparisons

[ICT's original SMT lesson](https://www.youtube.com/watch?v=isXicdayBwA&t=185s) discusses a currency versus the U.S. Dollar Index. An inverse comparison can ask whether a new index high has a matching low in the currency. Switching the sign changes the hypothesis. In [Trading Plan Development 5 at 13:56–14:54](https://www.youtube.com/watch?v=FZ6QIWBu688&t=836s) and its [caption record](https://info.quagmyre.com/xwiki/bin/view/Forex/The-Inner-Circle-Trader/srt/ICT-Trading-Plan-Development-5-srt/?viewer=content&xpage=print), Huddleston also describes comparing the pound and euro in the same direction at important levels.

[Episode 29 around 04:21](https://www.youtube.com/watch?v=QkokVv0owSE&t=261s) and the [indexed example](https://edgeofict.com/learn/mentorship-2022/2022-ict-mentorship-episode-29) show a useful distinction. One equity index makes a lower low while the other holds. The stronger instrument can be the one of interest given an existing upside premise. Pair relationship, instrument chosen, observation interval and intended side all matter. A simultaneous opposite position in another instrument would be a different strategy.

In [Mayne's SMT lesson](https://www.youtube.com/watch?v=oiaI1nlxqjk&t=472s) the concept also serves as an extra check. The five current Mayne lab proposals do not trade this filter. The [casebook](../CASEBOOK.md) covers the risk of obtaining contradictory indications from different contract series. A spot pair avoids contract rolls but still depends on quote construction.

## A filter with an exact observation window

Use every step of A without changing EURUSD's underlying clock, pivot rule, target, order timing, stop, costs or expiry. The earlier comparison used an illustrative EURUSD new low against a holding pound. This particular test trades the **holding** member, EURUSD, after a first EURUSD raid. The asymmetric choice is deliberate and fixed in advance.

1. Let S be A's completed EURUSD raid bar. The GBPUSD reference is the low for a buy or high for a sale **inside the identical scheduled M5 interval S**. Use each market's own bid grid. This is a timestamp pairing, not a search for a convenient GBPUSD pivot near S.
2. In both markets take the consecutive complete M5 intervals strictly after S through the end of N inclusive. This includes all intervening bars, M and N. The reference and comparison windows cannot overlap. On a buy require the lowest later EURUSD bid strictly above S's low and the lowest later GBPUSD bid strictly below the pound's own S low. On a sale require the highest later EURUSD bid strictly below S's high and the highest later GBPUSD bid strictly above the peer's S high.
3. A already requires the EURUSD part. A peer tie is a valid negative. Neither market extending, both extending or the opposite relation does not qualify. An EURUSD failure invalidates A too. Record whether the peer printed the new extreme before M, during M or in N, never reaching outside these fixed endpoints.
4. All required GBPUSD observations and finality must be available **by A's signal publication**, inclusive under proven ordering. No waiting for the next peer tick to improve the comparison. Genuine late finality on a qualified feed is a missed timely opportunity. Unsupported coverage, ambiguous order or a stale interval is unknown, as specified in [clock qualification](../CLOCKS.md). Never encode missing quotes as a higher low.
5. When admitted, issue A's exact EURUSD instruction with A's original earliest eligibility and deadline. Ignore subsequent GBPUSD changes. No peer trade, hedge, re-entry, extra risk or second vote. Under equal account state the same accepted instruction must yield the same units, charges and fills. A previous rejection can leave H available on a later event when A is busy.

## Check the sign before looking at outcomes

The examples use independent scales. Do not compare the numerical levels across markets. Only each instrument's change versus its own earlier mark matters.

| Planned side | EURUSD S → later | GBPUSD S → later | Decision with other A conditions satisfied |
| --- | --- | --- | --- |
| Buy | Low 1180 → 1210 | Low 5300 → 5290 | Retain the purchase |
| Buy | Low 1180 → 1210 | Low 5300 → 5300 | Peer tie, skip |
| Buy | Low 1180 → 1179 | Low 5300 → 5310 | Opposite disagreement, A itself fails |
| Sell | High 1820 → 1790 | High 5700 → 5710 | Retain the sale |
| Sell | High 1820 → 1790 | High 5700 → 5690 | Both hold, skip |
| Sell | High 1820 → 1790 | High 5700 → missing | Unresolved evidence |

The first row inherits A's **1340 ask**, stop **1179 bid**, target **2000 bid**. The fourth inherits **1660 bid**, stop **1831 ask**, target **1010 ask**. Every realized difference on a truly common trade with identical starting state would be a defect. The value of the filter must come through omitted opportunities or later account availability.

## How to try to disprove it

Compare all A opportunities on paired coverage, the subset retained, negatives, late peer data and unknowns. A conditional win rate can rise while the account earns less. Report the cost of missed winners and losses avoided, common dollar exposure, effects of UK-specific releases, divergence size in native points and simultaneous spread changes. Check whether a one-point difference exists only on the bid side. These diagnostics cannot change eligibility.

A persistent relationship between the pairs cannot be assumed. Competing explanations include the EURGBP cross moving, independent news, different quoting venues and nonsynchronous observations. Selecting whichever peer, sign, alignment or market looks strongest afterward would multiply the search. An independent relative-value system would need direction, exit, risk and execution for each leg and a different study. H contributes a new input to the 15 proposals, not evidence for a seventh independent setup family.
