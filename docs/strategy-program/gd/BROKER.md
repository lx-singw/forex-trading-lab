# easyMarkets MT5 and the Databento credit decision

[GD review](README.md) · [Aplus acquisition](APLUS.md) · [Evidence request](REQUEST.md) · [Other broker routes](RETAIL.md)

**22 December 2026 · Use easyMarkets as the first no-purchase inquiry. Keep the full USD 10 Databento allowance unused.** Substantial broker history is plausible. A qualifying paired archive has not been established. No login, data request, estimate against a private account, download, charge or automated order was attempted.

## What easyMarkets can supply

The international [MT5 product page](https://www.easy-markets.com/int/platforms/mt5/) names both EURUSD and GBPUSD and describes variable spreads. Its [account comparison](https://www.easy-markets.com/int/about/forex-account/) differentiates offers. These pages establish instrument marketing, not the entitlement or historical depth on a particular server. Check the actual contracting entity, server class, symbol definitions and fee regime separately. Published minimum spreads are unsuitable for historical fills.

| Possible source | What it can establish | What remains to prove |
| --- | --- | --- |
| Demo MT5 | Potentially useful history for that demo feed, using the broker's exposed symbols and history | Exact retained interval, tick versus bar availability, filtering, changes and equality to any other feed. Do not transfer demo evidence to a real-account feed |
| Real-account MT5, read-only data | The project's [read-only rule](../../../AGENTS.md) permits a separately scoped data component to read from a logged-in account of any type. A real login does not add fields to the standard quote structure | No order rights. No login switch, account identifiers, settings change, symbol selection, order function or assumed parity. No reason to access a real account just to inspect standard fields |
| Direct easyMarkets archive or independent historical capture | A separately documented route could supply the missing broker sequence, original timestamp, receiver clock and control reports | Ask whether such a product exists for both instruments, has independent verifiable receive times and can be delivered in safe, vendor-bounded slices. No such entitlement or archive is presumed |

### Why large downloads are plausible and still fail the present gate

1. **Bars.** [MetaQuotes rates API](https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesrange_py) returns bar times, OHLC, volumes and a spread column. Availability depends on accessible chart history and the terminal limit. Aplus works around request size through time slicing and symbol batches. A minute bar cannot order the first contact, stop and target, even when millions of rows exist.
2. **Ticks.** [The separate tick API](https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py) exposes bid, ask and flags. The [tick record](https://www.mql5.com/en/docs/constants/structures/mqltick) carries update time in seconds and milliseconds. These represent one time source. The structure has no independent arrival clock or durable feed sequence. Unchanged sides can be carried in a tick. An exporter must honor the flags. [TimeCurrent](https://www.mql5.com/en/docs/dateandtime/timecurrent) is generated on the trade server. Measuring today's export records transfer time only.
3. **Even a read-only history probe can exceed scope.** MetaQuotes documents [CopyTicks synchronization](https://www.mql5.com/en/docs/series/copyticks) that can fetch missing data from the starting point through the present. The [tester](https://www.metatrader5.com/en/terminal/help/algotrading/testing) can preload at least 100 earlier bars and move the start. This is a warning about specific paths, not a claim that all clients always fetch the same interval. Require positive evidence of the physical request boundary. A filter after retrieval cannot protect a holdout.
4. **Forward evidence is separate.** [OnTick](https://www.mql5.com/en/docs/event_handlers/ontick) can suppress a new notification while one is queued or handled. Counting callbacks cannot demonstrate complete delivery. A future independently timestamped feed would need permission, message reconciliation and a new program-specific enrollment. No collector or older pilot resumes.

**Invented timing counterexample.** Identical GBPUSD updates have the same bid, ask, flags and broker update time. In one history the proof completing the last required M5 bar arrives 1 ms before ICT-A publication. In another it arrives 1 ms after. A saved tick record can look identical while ICT-H has a timely opportunity in the first and a miss in the second. Overlapping uncertainty without proven order leaves it unresolved. The two-second execution assumption cannot repair this difference. See [the paired tests](../../../tests/program23/test_s31_quality.py).

### First decision for easyMarkets

Ask for a documentation-only response to [the supplier questions](REQUEST.md). Separate the two account types and the two symbols. Require a direct archival route if the terminal cannot bound synchronization. If only rates or standard ticks exist, close this route for the current GD specification. A different experiment could later study source-time-only tick replay with assumed delay. That would need a new protocol, separate exposure consent, explicit uncertainty around late evidence and a new study identifier. It would leave this GD decision and all P23 trial slots intact. No such experiment is started here.

## Databento

This fallback is conditional on easyMarkets being unable to supply the required data. The standard MT5 record is insufficient. Availability of a separate direct broker archive remains unresolved. No credit commitment follows from this review.

| Public evidence | Decision |
| --- | --- |
| [Spot FX offering](https://databento.com/tick-data) is marked forthcoming. The [dataset index](https://databento.com/docs/datasets) associates GLBX.MDP3 with futures and options | Do not buy a broadly described FX product assuming it supplies these two spot markets |
| [CME-specific schema](https://databento.com/docs/datasets/glbx-mdp3) also describes spot class X for CFI codes starting IF | A genuine exception worth checking by exact product and date. A classification alone establishes neither a subscription nor these two books over the required dates. Obtain the mapping, venue, first eligible session, data quality flags and permitted schemas |
| The same [CME documentation](https://databento.com/docs/datasets/glbx-mdp3) explains the earlier MDP 2 history before 21 May 2017. Capture time is unavailable, `ts_recv` mirrors `ts_event` and the bad-receive flag is set | This directly defeats the historical clock requirement for the earlier span. Do not infer a second clock from the column name. Later records also require flag and normalization review |
| [Aplus](APLUS.md) requests minute futures and definitions. Even properly timestamped EUR or GBP futures would have distinct contracts, maturities, rolls, sessions and basis. [CME FX Spot+](VENUES.md) has separate product history and size obstacles | Reject futures substitutions, back-adjusted series, cross-rate synthesis and minute reconstructions. Do not assume that class X refers to any particular Spot+ archive |

**Budget control.** Treat USD 10 as the aggregate ceiling on existing Databento credit across both symbols and all requests, with no cash overage. [Metering documentation](https://databento.com/docs/api-historical/basics/metered-pricing?lang=python) describes free metadata and symbology, `metadata.get_cost`, uncompressed billing and repeat streaming charges. Never estimate on a protected date range where output could disclose activity. Only if a qualifying product and separately approved scope exist, verify the immutable request, permitted schema, dates and price, reserve the full maximum including fees and duplicate risks, and refuse uncertain liability or any amount over the remaining balance. No automatic retry, upgrade, paid service or alternative subscription. The allowance does not grant provider rights, release validation or authorize Aplus credential reuse.

**Actual expenditure is USD 0.** No suitable historical request was identified. USD 10 remains unspent under this instruction. The private account balance was not checked.
