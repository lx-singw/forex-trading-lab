# Spot FX venues · Evidence for revisiting GD

[Admission decision](../s31/GD.md) · [Requirements](../s31/proofs.csv) · [Source register](../s03/sources.csv) · [Paired clock rule](../DATA.md#the-peer-is-a-separate-dependency)

**22 December 2026 · None admitted.** Public product, schema, venue and change notices were checked for spot EUR/USD and GBP/USD. This review revisits S21–S23 and adds CME FX Spot+ as a separate lead. Dates below describe catalogues and specification changes only. No private inventory, sample file, market observation, validation summary or market-data endpoint was queried. No provider was contacted. There is no new entitlement or calendar allocation.

| Priority for further metadata | Best evidence | First technical obstacle |
| --- | --- | --- |
| 1 · LSEG FX Matching via Tick History – PCAP (S21) | Documented capture at a receiving point | Identify the actual channel, both pairs, archive start, independent clock bounds and what the feed suppresses |
| 2 · Cboe FX ITCH and top of book (S23) | Detailed order-event schema and bid/offer cross-check | Separate receiver history absent from the published schema. Establish firmness and causal order |
| 3 · CME DataMine EBS Ultra Spot (S22) | Both pairs named and a longer catalogue | Periodic aggregation and send-time evidence leave event order and delivery unresolved |
| Set aside · CME FX Spot+ | Both pairs and explicit instrument constraints | Too short, with an incompatible minimum order size for native EURUSD execution |

This order reflects the chance that **further documentation** could resolve the missing clocks and order, conditional on rights. Even a technically suitable venue would still need the [exposure review](../s31/EXPOSURE.md), account and cost compatibility, safe extraction, independent custody and separate development permission.

## 1 · LSEG FX Matching

[LSEG’s September 2023 launch article](https://www.lseg.com/en/insights/fx/revolutionising-fx-price-transparency-with-tick-history-pcap) identifies FX Matching as a packet-capture source. It describes firm spot orders subject to bilateral credit. The [PCAP description](https://www.lseg.com/en/data-analytics/market-data/data-feeds/tick-history/tick-history-pcap) describes co-located capture, GPS synchronization and nanosecond precision. Announcement date, general product history and precision establish neither the first archived session for each pair nor a maximum timing error.

**Decisive question.** Which exact wire feed was captured? The [Spot and Forwards Matching API](https://developers.lseg.com/en/api-catalog/fx-venues/fx-market-data-spot-forwards-matching) describes both standard and premium binary feeds as conflated. Conflation combines changes before publication. A perfect recording may therefore omit a touch or the order of opposing crossings. Confirm whether the archival channel differs. Require proof of all decision-relevant updates before accepting a path. Keep ordinary Tick History Raw (S20) distinct from PCAP.

**Evidence worth seeking first.** A dated channel and instrument map for both spot pairs, the venue event clock, packet arrival at the specified tap, time synchronization and dropout records, sequence/reset semantics, both sides, correction lineage, and a rights statement for independent local reconstruction. Define exactly whose information set is simulated. A data-centre timestamp alone cannot establish when a different broker or lab received a message. Document credit and accessible quantities before claiming an executable book.

## 2 · Cboe FX

[Cboe ITCH history](https://datashop.cboe.com/fx-itch-feed-historical-data) describes per-order snapshots, adds and cancellations. Reconstruct the book in original order, replace state on each complete snapshot, and reconcile it against the separate [top-of-book fields](https://datashop.cboe.com/fx-top-of-order-book-historical-data). Cancellations do not identify why liquidity disappeared. A trade cannot be inferred from a removal. Both products name EURUSD and GBPUSD as symbol examples. Require dated availability by pair and engine. The standard spot listings start 2 January 2020. Earlier history is inquiry-only. Preserve S03’s unresolved archive-gap flag pending an authoritative exception register.

**Two clock problems.** The current format documents chronological U.S. Eastern timestamps. Legacy files sort by time of day across two dates, with 17:00 onward belonging to the preceding calendar date. Cboe describes overlapping spot formats through 6 November 2023. Reconcile file versions, date roll, DST, snapshot boundaries and equal-time ordering. A unique order ID cannot sequence the whole stream. The advertised fields supply no independent arrival clock. Ask whether an upstream, same-engine capture can be joined deterministically to **each** event, with loss and uncertainty bounds.

The [June 2026 market-maker standards](https://cdn.cboe.com/resources/fx/market-maker-standards-june-2026.pdf) distinguish firm and non-firm liquidity. Determine which book and firmness classes appear in the archive. Do not treat every displayed side as immediately executable or extrapolate one revision of the rules to all years.

## 3 · CME EBS Ultra

The [EBS Ultra historical specification](https://cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/457226094/EBS%2BUltra) lists both pairs for spot, 5 ms history beginning 17 January 2017 and 1 ms beginning 29 January 2024. Its no-missing-date statement is a product-level assertion. The 16 May 2022 Globex migration changed one daily file to separate New York and London engine files. Post-migration binary headers include `MsgSeqNum` and `SendingTime`. Obtain the earlier format separately. Bind each pair to its actual engine, sequence domain, schema version, cadence and session.

The [MDP channel guide](https://cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/457323048/MDP%2B3.0%2B-%2BCME%2BGlobex%2BMarket%2BData%2BChannel%2BGuide) explicitly identifies conflated EBS Ultra channels. A [June 2026 notice](https://www.cmegroup.com/notices/ebs/2026/06/20260615.html) changes **TCP** 545 and 546 from 20 to 5 ms. Verify the channel behind each historical file independently. Never apply that change to UDP by analogy. A send stamp and packet sequence cannot establish when either pair arrived. CME’s [separate packet-capture specification](https://cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/457323061/Packet%2BCapture%2BDataset) describes futures and options coverage. It supplies no proof of an EBS spot receipt archive. Require the unsuppressed source and bounded receiving record before reconsidering. [DataMine](https://www.cmegroup.com/datamine.html) describes a purchase and licensing process. No order or account setup is warranted here.

## 4 · CME FX Spot+

[DataMine’s FX Spot+ history](https://cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/1906900995/FX%2BSpot%2BPlus%2BLevel%2B1%2Band%2BLevel%2B2) lists both pairs from a catalogue opening on 13 April 2025. Even its entire elapsed span falls short of the 120-week warmup. The [venue FAQ](https://www.cmegroup.com/articles/faqs/faq-fx-spot-plus.html) describes a Chicago book combining native orders and implied liquidity from futures and FX Link, with a daily hour-long break. This is a distinct market from EBS. [CME’s order-size notice](https://www.cmegroup.com/notices/ebs/2026/05/20260511.html) reduced each pair’s minimum from 500,000 to 250,000 base units for trade date 18 May 2026. The EURUSD minimum still exceeds the [P23 maximum](../ENGINEERING.md#4-execution-and-funding-contract) of 100,000. GBPUSD is only a filter. A smaller simulated EURUSD position would need separately evidenced execution terms.

## What would change the decision

A future provider declaration must distinguish original event generation, feed release, recorded receipt and the latest time at which the interval is provably complete. Require a common sequencer or defensible bounds across both pairs and feeds. For ICT-H, complete GBPUSD evidence for raid S and every UTC M5 interval after S through N must be available by ICT-A publication. A tied local timestamp without order evidence is unresolved. Proven lateness is a missed opportunity. Neither sorting, assumed latency nor the two-second processing allowance repairs the record.

If no venue can establish those facts, stop at metadata. A study limited to what a conflated feed displayed would require an explicit change of research scope and new review. No narrower panel or amended protocol is being adopted here.
