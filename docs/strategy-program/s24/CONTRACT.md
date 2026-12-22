# P23-S24 · TM-C and the two continuations

[Sprint overview](README.md) · [F8 strategy card](../STRATEGIES.md#f8) · [Source chapter](../../trader-mayne/strategies/C.md) · [S04 case links](coverage.csv)

## Scope

P23-S24/invented/v1 implements the P23-G0.1 interpretation of the [Mayne rules](../../trader-mayne/RULES.md) and [execution contract](../../trader-mayne/EXECUTION.md). The examples use invented EURUSD quotes, UTC, a point of 0.00001 and integer price offsets above 1.10000. Each account starts with USD 10,000 and its own single position or pending commitment. The rule permits one passive order per eligible original block. No account can reverse another's position.

The experiment asks whether the first four-hour return to a previously identified block can establish a reversal on its own evidence. [TM-B](../s22/README.md) and [TM-D](../s15/README.md) can already have acted inside the same bar. C sees neither their capital nor their results. The three comparisons are descriptive. [CASH and C00](../s01/questions.csv) remain the registered comparisons for TM-C.

## From the original map to a reversal

1. Reuse the [shared map](../../../src/forex_demo_lab/program23/mayne_map.py) with H4, M15 and M5 derived from the same observations. Preserve H, the swing crossed by break bar J, the protected range endpoint R, the opposite-colored block and the first confirmed continuation objective T. The map enforces freshness, location, the 48-hour first-visit limit and session continuity. Keep rejected origins.
2. Fix F as the H4 interval containing the first bid reaching or passing the near edge after the map is public. Require a complete interval beginning strictly after the target proof. The [failure detector](../../../src/forex_demo_lab/program23/mayne_failure.py) reconstructs the snapshot available before F opened. It searches the last 40 eligible H4 centers for the nearest confirmed untouched opposite pivot strictly past the old far edge. Freeze this T2 with its center and publication. R can qualify. The old T cannot serve as T2.
3. A failure of a buying block must open strictly above the high and close strictly below the low. Reverse both inequalities for a selling block. A jump after a valid open can cross the whole interval. An open already through, a wick, equality or a later stronger H4 bar cannot repair a failed first return. Require both T and T2 untouched through F. A visit to T2 during F retires the opportunity even when a farther pivot remains available.
4. Apply the [Mayne displacement test](../../../src/forex_demo_lab/program23/mayne_shift.py) on the ten consecutive full H4 predecessors. Require positive median absolute body, directional body at least 1.5 times the median and at least 60% of F's range. The close must be in the final quarter in the new direction. Use exact arithmetic and the scheduled bars even when the last predecessor and F share a publication.
5. At the proof of a valid F, offer a limit on the former far edge. The former near edge supplies the stop reference. The order watches price from F's scheduled end, including the proof delay. Expire at the end of the sixth following H4 interval or the earlier common cutoff. Use [attempt-first priority](../s02/PRIORITY.md) and immediate protection. A touch during F cannot be a fill.

The [chart tests](../../../tests/program23/test_s24_chart.py) change one condition at a time on both sides. A map published one millisecond before F can qualify. Publication at the open or one millisecond later is too late, even with first contact two hours later. A low at 350 qualifies as the 40th eligible center and ages out at 41. In another history the pivot at 1100 becomes knowable after J but before F. It replaces 500 as the nearest eligible objective at the freeze. In the spent-target example 500 is touched during F and 350 remains untouched. No second search is permitted.

| Strength check on a sale | Exact passing boundary | First failure |
| --- | --- | --- |
| Ten-body median 170 | Open 1381, close 1126, body 255 | Close 1127, body 254 |
| Body 540 | Range 900, high 1880 and low 980 | High 1881 |
| Close 1000 | Range 720, high 1540 and low 820 | Low 819 |

## Both retests

The [single-origin examples](../../../tests/program23/failure_tapes.py) have J beginning Wednesday 10 May 2000 at 20:00 UTC. F runs Thursday 08:00–12:00. Both sale examples share the same nominal 1150–1380 buying block but use different earlier ranges. The purchase reflects the wider bids around 1500. The rows show executable stop and target levels with ten points of spread at activation.

| Original R → T | F open / high / low / close | Chart T2 | C side and limit | Stop | Target | Distance | Reward | Decision |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1000 → 2000 | 1520 / 1540 / 1030 / 1070 | 1000 | Sell 1150 | 1391 | 1010 | 241 | 140 | Reject, need 482 |
| 500 → 2500 | 1520 / 1540 / 930 / 980 | 500 | Sell 1150 | 1391 | 510 | 241 | 640 | Reserve |
| 2500 → 500 | 1480 / 2070 / 1460 / 2020 | 2500 | Buy 1850 | 1619 | 2500 | 231 | 650 | Reserve |

[Execution](../../../src/forex_demo_lab/program23/failure.py) checks the one permitted activation on the first eligible quote with source and receipt strictly beyond the last proof plus two seconds. On the wide example the original price jumps through the block at 10:00 and returns to the proposed edge at 10:00:10. No order exists during either move.

| UTC | Sale | Purchase |
| --- | --- | --- |
| 12:00:00.100 | F publishes. One claim | Reflected F publishes. One claim |
| 12:00:02.100 | Equality, wait | Equality, wait |
| 12:00:02.101 | Reserve on 1040/1050 | Reserve on 1960/1970 |
| 12:01:00 | 1150/1160 fills on bid at 1150 | 1850/1860 touches on bid only. Keep working |
| 12:01:02 | Position already protected | 1840/1850 fills on ask at 1850 |
| 12:03:00 | Ask 510 exits | Bid 2500 exits |

The [retest tests](../../../tests/program23/test_s24_retest.py) distinguish a visit during F from a lost entry after its end. An intervening bid reaching the limit before activation consumes the attempt, including on the readiness tie or the activation quote. A prior objective visit or a 16-point opening spread also consumes it. An active purchase can wait through a bid-only touch. On Friday at 12:00 the exact sixth H4 boundary cancels before a crossing quote. One millisecond earlier can still fill. No event can revive an expired order.

## Costs and settlement

The limit is the chart price for both directions. A purchase protects one point below the old low and exits on bid. A sale protects one point above the old high plus the activation spread. Its objective adds the same frozen spread. Risk includes modeled exit slippage and round-trip fees. Base uses two points and USD 7 per lot. Adverse uses five and USD 10. [The review](../../../src/forex_demo_lab/program23/failure_review.py) checks reward from executable levels even when the room test rejects an order before reservation.

| C side | Profile | Lots | Planned risk USD | Gross at target USD | Fees USD | Net USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sale | Base | 0.10 | 25.00 | 64.00 | 0.70 | 63.30 |
| Purchase | Base | 0.10 | 24.00 | 65.00 | 0.70 | 64.30 |
| Sale | Adverse | 0.09 | 23.04 | 57.60 | 0.90 | 56.70 |
| Purchase | Adverse | 0.10 | 24.60 | 65.00 | 1.00 | 64.00 |

- **TM/X10** keeps bid at 1378 while ask moves from 1388 to 1391. The frozen ask stop triggers and the base cover at 1393 loses USD 25.00 including fees. A 20-point spread with the same final ask still triggers protection.
- **Gaps** cross both an active limit and its stop on one quote. A sale fills at 1150 and covers at 1572 for −42.90 USD. The reflected purchase fills at 1850 and exits at 1448 for −40.90 USD. Both exceed the planned loss.
- **Clock exit** on the surviving sale charges USD 0.15 overnight and covers at 1052 for +8.95 USD. With no executable liquidation quote the result remains unresolved with 0.10 lots and the 1391 stop retained. The run cannot seal as settled.

## Simultaneous and staggered origins

The [two-origin generator](../../../tests/program23/rival_tapes.py) uses chronological quotes for every case. The [priority tests](../../../tests/program23/test_s24_rivals.py) keep all raw offers visible. They check the selection before activation and the later reservation separately.

| Case | Evidence | Disposition |
| --- | --- | --- |
| Same failure bar | Newer block 1550–1750 visited at 16:05, older block 1150–1380 at 16:10. Both qualify on one H4 publication | Earlier map 87 wins over 103 despite later contact. Sell at 1150 only |
| Reflected failure | Proposed purchases at 1850 and 1450 | Earlier map 88 gets the only reservation |
| Same T publication | Origins 97 and 103 share T at 3500. J centers differ by 12 hours | Earlier J wins despite the order of visits and string sorting of local numbers |
| Insufficient room | Earlier reward 140 against distance 241. Later reward 540 against 211 | Earlier order fails. Later raw offer stays blocked |
| Wide spread | Winner observes 16 points at activation | No fallback and no second attempt |
| Different failure bars | Newer map 103 sells 0.11 lots at 1550 before the older map qualifies | Hold the 1761 stop across midnight. The older offer records occupied |

Order by map publication, J center and stable origin key. The adapter independently checks the S08 selection against this ordering. One map has at most one origin per J and direction. Opposing failures cannot both qualify on the same F. The last tie-break is defensive. The occupied example debits USD 0.165 once. Its USD 113.465 settlement reconciles to the last two UTC changes of 60.61 and 52.855.

## Direction and opportunity keys

The [three-account tests](../../../tests/program23/test_s24_origins.py) retain the original direction in the H4 key. The key binds the map version, symbol, original side, H and J centers and block identity. B and D continue in that direction. C alone reverses it. Each account has its own order, price, exposure, balance and outcome for the shared opportunity. The numeric origin is local to the execution ledger.

The join requires the same ordered input digest, panel, profile, daily dates and H4 history. It compares complete origin records, then joins by structural key. Reordering final outcome rows preserves the join. Missing keys, duplicates, incompatible references, changed direction or a different order ID are errors. The narrower and wider examples deliberately have the same structural key because the source event identities occupy the same slots. Their prices, full origin records and input digests differ. Pooling those histories would silently substitute a target.

| Original side | Local origin | Shared H4 key |
| --- | ---: | --- |
| Buy | 99 | `80c95d1bf2a1b0327d3e7233ae74197326ba7ae3902bc23073bed9e321249b8b` |
| Sell | 100 | `efd90328177f1ce0bc45e98f7a85b2d297778d3baafab6a3905a29998281d513` |

In the nested purchase-origin example the M15 sweep reaches 1250, or 62.5% of the wider leg. B and D activate at 09:45:02.101, fill at 09:46:02 and 09:47:04 and both stop at 09:48. C cannot confirm until 12:00:00.100. Its first available retest fills at 12:01. On the reflected path the continuation trades are sales and the later reversal is a purchase.

| Shared history and costs | TM-B | TM-C | TM-D |
| --- | --- | --- | --- |
| Buy origin, base | Buy 1460, exit 1247, −24.20 USD | Sell 1150, exit 510, +63.30 USD | Buy 1420, exit 1247, −23.40 USD |
| Same path through activation, no later retest | Same −24.20 USD | Expired, 0 USD | Same −23.40 USD |
| Sell origin, adverse | Sell 1540, exit 1766, −23.60 USD | Buy 1850, exit 2500, +64.00 USD | Sell 1580, exit 1766, −23.52 USD |
| Jump through the block, base | Skipped | Sell 1150, exit 510, +63.30 USD | Skipped |

Changing the later retest leaves every earlier receipt through activation and both full continuation outcomes unchanged. On the first row, B minus C is −87.50, B minus D is −0.80 and C minus D is +86.70 USD. The three daily differences reconcile to their respective per-key totals. No account is netted against another. These selected paths do not establish a hedge, relative performance or an edge.

## Recovery and reproducibility

[Replay](../../../src/forex_demo_lab/program23/failure_replay.py) binds the S23 release, panel, policy, profile and entire input. [Restart tests](../../../tests/program23/test_s24_replay.py) interrupt at the first visit before F closes and after the winning reservation in a competition. Duplicating the last delivery at recovery produces no second action. The uninterrupted and reconstructed rows, balances and decisions match. Conflicting event identities, a changed plan, profile or tape and a stale journal tip fail closed.

[The verifier](verify.py) rebuilds these S05 fingerprints. They identify invented inputs only. The short May calendars and designed quotes do not qualify for historical evaluation or a profitability estimate.

| Example | Deliveries | S05 input digest |
| --- | ---: | --- |
| Near target | 3010 | `068542991a32bd00d87e6109ecf4f4b01be2b58894371f5767f0c80764d5670d` |
| Wider sale | 3010 | `7126c4be93b71333799eeaf014341f7e17ec48e8f4ee7e035d5432f663e41e51` |
| Reflected purchase | 3010 | `db8bcd3c4de4999fd074f05ee3947fb2f61b17b9c858d9dff0dbba0b067fedbd` |
| Ask stop | 3011 | `653d796637ab3850f009fda69de4359bd19ed2bf0d33afb25cd3ab5d61bcbe51` |
| Gap sale | 3009 | `cc50e2af3d7297de93970f1ed3dc40f3e1c195f5821ee0280098d0c5058eb729` |
| Expiry | 3007 | `c6eb6c45b5066aa0e3202c489f920b155bf1da4758c7d7255fd4c1780f36d90d` |
| Shared purchase origin | 3010 | `dff330b6b7fe639a3060aad76a354cfeb1ec9ff6845d62dd3750063700962371` |
| Shared sale origin | 3010 | `8d76701934fc1f592dda45f4c702e403e02d77307306e5318dc52b40f736a8b7` |
| Lost retest | 3007 | `46574c1d77bd6d08d4a1a2ea785f86731781d2989aa93795636de8bc79391402` |
| Two origins | 2909 | `24da3b728430a70379c2e035256fb67763b53043b66fcbe275cfef49db3278d0` |
| Reflected rivals | 2909 | `31a803d037992c1feaff01e727904791663e15652081407b62cdef4c10d3a2a7` |
| Tied publication | 2909 | `0f2c97c45561bf5f9fa1b422ca784282648ea76269dfac1b51a88ef427a6dc6e` |
| Room refusal | 2909 | `0fd5a56a5b6893d11eef3ef82eb6860be61c8a26b8b017c7b50953d3b7a5652a` |
| Occupied across midnight | 2910 | `795be52ea472915fb9a25d10ce2b2af64db02c04b9ddf8d6569ac3ab7a27f29e` |
