# S29 · Reconciling the settled account with the study

[Rehearsal](README.md) · [S27 dispatch](../s27/CONTRACT.md) · [S28 outcome definitions](../s28/OUTCOMES.md) · [Conversion](../../../src/forex_demo_lab/program23/settled.py) · [Tests](../../../tests/program23/test_s29_settled.py)

## One funded path per account

The [S27 runner](../../../src/forex_demo_lab/program23/panel.py) supplies its private delivery receipts and the sealed result of a single policy at a single cost. `convert(partition, result, rows)` translates those receipts to an immutable S28 ledger. It consumes no files, credentials, account service or market observations. Only the two artificial roles `development` and `validation` are accepted. The rehearsal supplies the permitted role and master fingerprint. A ledger cannot establish the provenance of its own input.

1. Verify the local event digest, count, ordinal sequence and terminal watermark. Check that pre-funding equity remains at USD 10,000 with no commitments or cash flows. A funded lane cannot return to warmup.
2. Preserve the prior ticket, account and event identity through each funded observation. Retain publication, activation, actual entry and final exit times separately. A full or partial exit gets its master's delivery number by adding the history offset to its local order.
3. Recover original quantity, executable stop, risk and margin from the initial allocation. At 0.01 lot per step, initial gross R is the absolute point distance to the original stop times lots. Planned cash risk adds stop slip and round-trip commission. An amended stop cannot rewrite those quantities. A gap can exceed planned risk.
4. Rebuild each closed parent's signed gross from the actual fill prices and quantities. Reconcile the entry and exit commissions, remaining quantity, executable liquidation mark including unpaid exit fees, and every financing charge. A partial exit preserves the residual inventory. Two exits of one parent still count as one trade.
5. At each UTC boundary retain the previous day's marked equity before debiting overnight financing. Recompute the debit on remaining lots at the elapsed weekday's weight. The new day's contribution includes that debit once. The last mark must agree with a flat account's settled cash.
6. Independently run [S28 reconciliation](../../../src/forex_demo_lab/program23/outcomes.py) on the transferred ledger. Require exact agreement on entry count, gross, commission, financing, final net, maximum event drawdown and pauses. The daily differences must sum to final USD cash minus USD 10,000. Mismatches fail the lane.

Spread attribution uses the quoted ask minus bid on the ask leg, weighted by quantity. That is the entry for a purchase and each exit for a sale. Slippage attributes the profile's points on market entry and on clock or stop exits. Capped objectives and limit entries add no slip. These diagnostics are already reflected in actual fill prices. Gross is adjusted only for commissions and overnight financing when computing net.

## Common observations and simultaneous decisions

The H1 controls share hourly campaign keys constructed from the artificial master and the closing bar's endpoint. Direction qualifies the origin. An abstention shares the campaign while retaining a separate neutral origin. A busy account retains its skip, and CASH has neither decisions nor positions. The [S28 pair definitions](../s28/CONTRASTS.md) count only exact origin matches.

The bridge retains proposals delivered to the execution engine for other policies. It qualifies these by master, policy, origin, side and parent time. This conservative choice prevents unrelated chart counters from being treated as the same setup. Cross-policy chart matches require evidence like the [S27 funnel checks](../s27/FUNNELS.md). A market clock, a quote or an identical local counter alone cannot establish a common parent. Earlier chart rejections stay in the source traces. The conversion does not reconstruct chart-level opportunities that never reached execution.

## ICT/V08 arithmetic witnesses

The [source obligation](../../ict/VERIFICATION.md) requires daily changes, charges and settlement to reconcile without counting a carried position twice. The [test](../../../tests/program23/test_s29_settled.py) uses the real policy implementations on additional invented paths, separate from the artificial panel counts.

- ICT-C on the paired Silver Bullet drawing closes two parents and records a cancelled attempt. Its three daily changes are 0, 0 and −1.05 USD. Gross 1.89 less commissions 2.94 leaves −1.05. The strategy closes intraday and financing is zero.
- C01, an hourly opponent, opens at 23:00 UTC on a Wednesday and exits at the liquidation deadline one second before the exclusive cutoff. A marked gain crosses midnight. An adverse price change, financing on Wednesday's triple weight and terminal settlement affect the next day. Each row below has two active dates, one closed parent and one exit. All amounts are exact USD.

| Profile and side | Volume in lots | First change | Second change | Gross | Fees | Financing | Final net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base buy | 0.22 | +4.18 | −5.28 | 2.42 | 1.54 | 1.98 | −1.10 |
| Base sell | 0.22 | +4.18 | −4.29 | 2.42 | 1.54 | 0.99 | −0.11 |
| Adverse buy | 0.21 | +2.10 | −6.93 | 1.05 | 2.10 | 3.78 | −4.83 |
| Adverse sell | 0.21 | +2.10 | −5.04 | 1.05 | 2.10 | 1.89 | −2.94 |

For the base buy, the first mark is 19 net points times 0.22 lots. On the second date, final gross of 11 points times 0.22 less fees of 1.54 and financing of 1.98 leaves a cumulative −1.10. Subtract the 4.18 already recognized to obtain −5.28 for that date. Booking the entire final net as the second change would count the earlier gain twice.

A separate gap on the same terminal quote triggers protection before the clock exit. A planned 23.98 loss becomes 61.60 including financing. A separate CL-A witness exits 0.11 lots twice from one 0.22-lot parent, on two different master deliveries, with net 58.63. Negative tests break source and entry identities, alter UTC marks and funding, omit a debit, remove protection, falsify floating value or gross, or present an unsupported partition. Each defect blocks conversion.

## Interpretation limits

S28 stores one post-event open mark per timestamp and uses whole UTC dates for elapsed-time denominators. The two rehearsal tapes provide distinct executable mark times. A path requiring distinct open marks with identical receipt times would need a finer identity before it could be represented. The original receipt preserves funding and cutoff times, event durations, protection and exact posting order. Session, spread-band and volatility group labels retain S28 defaults for these drawings. They cannot establish market-regime effects. No historical account, custody or statistical qualification follows from this reconciliation.
