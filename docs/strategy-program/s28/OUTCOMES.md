# S28 · Invented account outcomes

[Report contract](../EVALUATION.md#4-outcome-definitions) · [Two clocks](../s02/DEFINITIONS.md#two-clocks-for-reporting) · [Calculator](../../../src/forex_demo_lab/program23/outcomes.py) · [Tests](../../../tests/program23/test_s28_outcomes.py) · [Signed comparisons](CONTRASTS.md)

## One account, one calendar

`summarize(ledger, days)` accepts a frozen ledger for one of the 42 core policies, one partition and one cost profile. The caller fixes a nonempty, strictly increasing tuple of UTC day numbers since 1970-01-01. Each ledger must supply exactly one supported equity mark on each listed date, in order. Intervening excluded whole dates represent scheduled closures. A holiday on the common grid can suppress the account's setup while preserving a supported mark. The caller must declare outages. Omitting unsupported dates from the common calendar would hide missing evidence.

| Status | Evidence | Use |
| --- | --- | --- |
| `complete-with-trades` | All marks reconcile and at least one filled parent closes | Report daily changes and defined trade measures |
| `complete-without-trades` | All marks reconcile with zero fills | Retain each eligible flat day, keep trade ratios undefined |
| `invalid` | Outage, bad evidence, conflicting chronology, unreconciled mark or unsettled liability | Withhold all quantitative account results and retain a reason |
| `unavailable` | No ledger supplied | Withhold results and disclose the missing adapter |

The caller's malformed common calendar is an input error. Invalid individual cells cannot silently shorten that calendar. CASH accepts only idle marks at USD 10,000. It has no orders, fees, turnover, drawdown or interest. An idle account and an absent adapter have distinct outcomes.

The tests use invented, already priced records. All timestamps are integer UTC milliseconds. Money accepts exact integers or fractions. `example` constructs a ledger from desired net daily changes. Each nonzero date gets one buy of 0.02 lots from 01:00 to 02:00 UTC, with invented opening liquidation value and gross proceeds chosen to leave the specified net after commission. A zero date is idle unless the fixture explicitly supplies a scratch or skipped opportunity. Origins and campaigns are policy-specific by default. Tests may specify the same cohort to represent known shared observations. The partition labels exercise routing and never indicate use of historical validation observations.

## From postings to settled return

A parent records initial steps of 0.01 lots, a positive initial gross R and planned cash risk, declared margin and cost attribution, executable floating values, and one or more exits. An exit with both prices supplied must reconcile signed point movement times lots to gross USD. Recorded exit amounts already reflect bid/ask spread and slip. The calculator reports those costs separately and deducts only commission and financing from gross. It charges half the round-turn fee on filled entry and half on each corresponding exit quantity. Floating equity includes the cost of liquidating the remainder. Every supported open date, opening stamp and nonterminal exit stamp needs an open valuation. Same-stamp legs share the post-event value. Nonoverlapping parents close in full. A stop must be terminal and give a unique positive quote ID.

Midnight resets the daily reference to the previous supported equity before any financing debit or new quote. Financing applies by remaining lots and elapsed UTC weekday, triple on Wednesday and zero on weekends, including every intervening boundary over closures. The final mark includes full settlement. Each additive daily USD change is numerically equal to its basis-point contribution on initial USD 10,000. Exact arithmetic must satisfy

```text
sum(daily) = final cash − 10,000 = gross − commissions − financing
net return = sum(daily) / 10,000
```

The tests check the following independently calculated amounts.

| Path | Expected USD |
| --- | --- |
| Friday to Monday with a 0.02-lot long | Friday closes marked at 9,999.58. Friday financing of 0.06 enters Monday's change even for a midnight exit. Changes of −0.42 and +2.36 settle at 10,001.94 |
| Wednesday partial, Thursday midnight close | A remaining 0.01 lot incurs 0.09. Wednesday's mark of 10,001.435 and Thursday's settlement of 10,003.91 yield changes of +1.435 and +2.475 |
| Two exits labelled scratch | −0.05 and +0.20 less 0.14 commission leave +0.01. This counts as one winning parent |

## Participation and quality

Keep distinct counts for setups, signals, attempts, activations, filled parents and exit legs. A skip has an explicit reason and a zero contribution for a known outcome. A missed limit requires activation. Outages invalidate the account. An optional unknown observation has undefined payoff and prevents calculation of mean payoff per origin. Required missing ICT-H peer evidence invalidates the cell. Late and negative evidence retain separate reasons. Signal and activation timestamps on holidays are rejected. Origins must be unique within an account, while campaigns can span several origins.

Each completed parent contributes once, including all partial exits and financing. Positive net means a win, exact zero a scratch and negative net a loss. Win rate divides wins by all closed parents. Profit factor divides positive net gains by absolute negative net losses. With no losses the ratio is undefined, including an all-scratch account. With only losses it equals zero. The calculator preserves each parent's initial gross R, planned cash risk, and net divided by each denominator separately.

## Event risk and concentration

Track the running equity peak from funding across supported marks and financing events. Maximum drawdown is the largest value of one minus equity divided by that peak. Duration runs from the last peak to recovery or the funded endpoint. Flat midnight marks refresh the peak clock. Underwater intervals for [pair overlap](CONTRASTS.md#elapsed-exposure) start at the first observation below peak. The earliest interval attaining maximum depth identifies the worst interval. A daily loss of at least 1% from the UTC reference latches a pause for that day. A fresh entry during that pause, nonpositive equity or a margin deficit invalidates the ledger. Existing exposure can still exit. Turnover sums filled lots on both sides.

In the stop witness, marked equity falls to 9,800 intraday and the parent closes at a loss of 120. The 2% event drawdown exceeds the 1.2% daily decline. A planned loss of 2.18 was exceeded by 117.82. A stop cannot guarantee a loss ceiling. The next day's gain of 125 brings the net to +5. Removing that winning parent arithmetically leaves −120.

Calendar summaries use UTC dates and ISO weeks. Annual, quarterly and weekday contributions use marked changes, with Monday numbered zero. Yearly trade counts use the final exit date. Entry hour, session, direction, declared spread and volatility groups, and parent contributions use whole-parent results. Removal diagnostics subtract the largest positive parent if present, the highest daily change and the highest quarterly change separately. They leave all other trades and eligibility fixed.

`first_divergence` compares valid base and adverse ledgers for the same policy, partition and dates. It reports the earliest differing recorded stage or amount. Known signal and activation times precede any later skip resolution. An undated skip has a `skip-summary` at the end of its latest recorded day, indicating the reporting boundary only. Cost differences can arise at entry commission even when net results ultimately coincide. Neither this diagnostic nor the concentration tables identify causes or supply extra independent trials.

## Evidence boundary

The [S04 register](../s04/shared.csv) assigns JEA/V04, IE/V07, TM/V08, ICT/V04 and ICT/V07 to outcome classification. The matching test methods also check missing evidence and undefined denominators. CL/V06 covers CASH here and the pair and statistical cases in the accompanying tests. These fixtures check the mathematics on the observations supplied. They cannot certify that an upstream feed contains every quote, reconstruct unsupported intraday extremes, prove strategy eligibility from chart data, or independently confirm the declared spread, slip, sizing or market conditions.
