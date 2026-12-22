# S28 · Signed account comparisons

[Joint design](../EVALUATION.md#3-measure-every-pair) · [Outcome measures](OUTCOMES.md) · [Pair calculations](../../../src/forex_demo_lab/program23/contrasts.py) · [Tests](../../../tests/program23/test_s28_contrasts.py)

## Dates, sign and units

The descriptive row reads **left minus right**. Its policy IDs give the order. The [S27 shared-parent illustration](../s27/FUNNELS.md) used right minus left. Reverse that illustration's sign when checking the same ordered pair here. The [57 directed questions](../s01/questions.csv) keep their registered orientation regardless of descriptive ordering.

Both accounts must have settled on the same partition, cost, funded interval and ordered UTC dates. Retain all eligible idle dates. The caller establishes the common calendar and supplies both reconciled [outcomes](../../../src/forex_demo_lab/program23/outcomes.py). A missing or invalid member prevents calculation. No intersection of partially available calendars can rescue a pair. Missing cells keep their own status in the report.

At USD 10,000 initial capital, a dollar of marked daily change contributes one basis point. Keep exact differences, total, arithmetic mean and sample variance with divisor `n − 1`. One date gives a mean but no sample variance. Net changes of equal size against different initial dates are incomparable. The sample size is the length of `days`. The active diagnostic uses `active_days`, the union of dates with actual exposure in either account. Retain shared losing dates where both contributions are strictly negative.

Compute Pearson correlation from centered cross-products on all dates and again on active dates. Fewer than two dates or either constant vector gives an undefined correlation. The test for variation of **differences** is separate. Identical nonconstant accounts have correlation one while their difference is constant. A variable account versus constant CASH can have a variable difference and undefined correlation. For display, compare the exact scaled square of the correlation with squared rounding boundaries using integer square root, round to 12 decimal places with ties to even and restore the sign. This decimal display never enters a test.

| Invented changes in basis points | Difference | Mean | Sample variance | Correlation on all dates | Active correlation |
| --- | --- | ---: | ---: | ---: | ---: |
| `(1, −2, 0, 4)` twice | `(0, 0, 0, 0)` | 0 | 0 | 1 | 1 |
| `(0, 0, 4, 0)` versus cash | `(0, 0, 4, 0)` | 1 | 4 | Undefined | Undefined |
| `(0, 2, −1, 0)` versus `(0, −1, 2, 0)` | `(0, 3, −3, 0)` | 0 | 6 | −17/19 | −1 |

The single winning outlier accounts for the entire four-point gain. Removing it arithmetically leaves zero. The reversed active path has two shared idle dates. Its correlations differ with the denominator. Neither example establishes a market effect.

## Elapsed exposure

Split a supported interval at entry, exit and scored-day boundaries. Holds are half-open. An exit and a new entry at the same instant hand the next interval to the new position. An immediate round trip can change cash while contributing no holding time. The checker rejects overlapping holds within a single account. It reports time both hold the same side, both hold opposite sides, and only one holds, with the latter split by account. Each duration has a share of full elapsed time and, when defined, of time either account holds a position. Time overlap divides all simultaneous exposure by time with either active.

The closure columns concern scheduled **whole UTC dates** omitted between scored dates. They include no intraday venue-break estimate. Retain closure elapsed time, exposure by either and simultaneous exposure. Overnight counts use UTC boundaries with exposure immediately before the reset. A boundary exit can still incur financing. The sole final endpoint adds no new overnight observation. Pair stops by quote identity and date, and separately intersect unique stop dates. Intersect event-based underwater intervals and the two deepest drawdown intervals, retaining duration in milliseconds. Individual depths and recovery details stay with the outcomes.

A 72-hour interval witness omits the middle date. Left buys over hours [1, 30) and sells over [33, 50). Right buys over [2, 10) and sells over [15, 28) and [40, 54). The sides agree for 18 hours, oppose for 13 and only one holds for 19. Overlap is 31/50. Of the 24 closure hours, 21 have exposure and 12 have simultaneous exposure. Both hold through two midnights. A separate exhaustive four-step check covers `3⁴ × 3⁴ = 6,561` pairs of flat, long and short paths.

## Common origins and campaign dependence

Origin IDs must already identify the chart evidence, including feed, instrument, interval, side and reference. The pair joins the exact tuple of UTC day, campaign and origin. Two known opposite sides exclude a match even when identifiers coincide. A skip without separate side data relies on the qualified origin ID. One shared campaign may contain different opportunities. Accounts can overlap in time without sharing even one origin. Keep unmatched origin counts separate. For example, two filled trades on the same day with unrelated origins supply no shared-origin payoff comparison.

At each shared origin retain the left and right reasons, realized cash and size in steps. Trace the first differing recorded field from signal, timing, attempt, activation, execution, price, size, partial exits, final exit or settlement. Each stage records both, left only, right only, neither and unknown. An optional observation without payoff evidence marks the origin unknown throughout this comparison. Such an observation cannot provide a joint success, a zero payoff or a valid skip. Missing required ICT-H peer evidence invalidates the cell. A negative or late peer retains its own reason. Overlap is both divided by the union of known positives, undefined for an empty union. A one-sided gain or loss belongs only to the filled account. Its partner's actual skip remains zero. This arithmetic cannot estimate a hypothetical alternate execution.

The [ICT/V09 witness](../../ict/VERIFICATION.md) uses A, F and H on two shared origins in one campaign. It produces three pair descriptions. Each preserves the same four calendar dates, two common origin keys and one campaign ID. The [resampling procedure](INFERENCE.md) reuses common date indices across the questions. Additional account labels supply no new observations or independent votes.
