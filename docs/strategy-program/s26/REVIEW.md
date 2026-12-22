# Compatibility findings for the ten conditional accounts

[Sprint 26](README.md) · [Individual decisions and tests](coverage.csv) · [Archive](ARCHIVE.md) · [Frozen commitments](../s02/adaptations.csv) · [Prior coverage](../s03/coverage.csv)

## Decision standard

Each of these ten accounts has a recorded decision of **WITHHELD** for both costs and both partitions. This preserves the S02 `defer` decision after review. `COMPONENT_ONLY` means specific calculations or transitions matched their stated behavior on invented inputs. A whole-account parity claim would also require matching native histories and opportunities, independent common execution, recovery, costs, risk and settlement across complete paths. S26 exposes no new execution policy.

The coverage file distinguishes the original S03 grid from dependencies found in the frozen definitions. Its evidence and boundary fields name methods in `tests/program23/test_s26_<module>.py`. Test methods may cover several cases. The source names below refer to the [pinned files](sources.sha256) at [343f1a0](https://github.com/lx-singw/forex-trading-lab/tree/343f1a0ba6d7b2fafca901af1c6067751e9ae99a), including older protocols and their later implementations. Tests use small, in-memory records and selected pure definitions. They neither import a previous project nor invoke an archived study.

## Shared counterexamples

The [cross-program tests](../../../tests/program23/test_s26_boundaries.py) isolate differences before comparing money.

| Question | Invented witness | Consequence |
| --- | --- | --- |
| Can a bid chart substitute for midpoints? | Bid points 110000, 110003, 110001 produce a +1 close change. Spreads 11, 11, 11 give +1 midpoint change. Spreads 15, 3, 1 give −6 and move the high to the first observation | The same S06 bid bar supports opposite midpoint directions. Preserve exact half points and chronological two-sided updates |
| Does a regular day guarantee the same bars? | Synthetic Monday weeks beginning 8 January and 9 July 2001 open at 22 and 21 UTC on the preceding Sunday. Each has 120 H1 periods and five D1 closes. S06 has 29 complete UTC H4 bars and two partial buckets. A four-hour schedule aligned to each session open has 30 whole bars | Compare UTC and venue boundaries explicitly. Do not rename the closing date, merge the partials or assume a daily close implies finality |
| Do 120 earlier weeks always cover active state? | 120 ideal five-day weeks supply 600 daily sessions. Removing one declared session leaves 599. Both exceed 253, only one covers a dependency reaching back 600 D1 bars | Preserve every required predecessor and publication. The calendar count alone proves neither coverage nor eligibility |
| Does the current simulator have historical capacity? | 253 complete 24-hour sessions already need 6,072 H1 observations at one per open hour. S05 accepts at most 4,096 deliveries per tape. An ideal 120-week history needs 14,400 H1 periods, exceeding the S06 per-frame grid limit of 8,192. A further 156 weeks takes the session count to 1,380 versus 1,024 supported | The bounded simulators are suitable for short witnesses. Future larger runs need verified state continuity, resource checks and closed access controls. Never join short runs by dropping state |
| Does common funding preserve native size? | Hold entry at 150000 points, distance 20 and spread 12. At USD 10,000 the ordinary USD 25 budget allows 86 steps base and 71 adverse. A 30-to-1 deposit can cover those sizes. At 10 to 1, 66 steps use USD 9,900 before opening fees under either profile | Equal risk percentages cannot establish equal capacity. This is an isolated deposit calculation |

The archived 117 hypothetical costs use a 12-point adverse spread floor, 30-to-1 leverage and adverse overnight debits of USD 4.50 / 2.25 per lot on buys / sales. Common 003 uses observed spread, 10-to-1 leverage and USD 6 / 3. Both use two or five points of slip and round-trip commission of USD 7 or 10 per lot. Spread applies once. A native budget, margin, cost, day boundary or latency difference needs a separate reconciliation before extending the common comparison. Stops can lose more than planned through gaps and costs.

## Daily references

[Daily checks](../../../tests/program23/test_s26_daily.py) cover the 117 declaration, selected 118–122 functions, both directions, finality, both cost profiles and duplicate deliveries. All three need completed qualified venue midpoint sessions. They share the 253-session minimum, an original stop distance of twice simple ATR14 including prior-close gaps and a 2R target.

| ID | What the witness establishes | Why it remains withheld |
| --- | --- | --- |
| T12_D | Compare the latest close with the one 252 trading sessions earlier. A tie abstains. A declared closure contributes no trading bar. 252 bars are insufficient. A later suffix leaves the completed decision unchanged | The 118 interface requires consecutive whole UTC-midnight days with explicit closures. A shifted or shortened day fails. A venue-aligned 252-session change cannot be inferred by relabelling |
| MR20_D | Consecutive 20-close population z windows offset by one. Buy on return from below −2 to at least −2, sell on return from above +2 to at most +2. Prior equality gives no crossing. Either zero deviation vetoes. A gap changes true range | The windows need exact midpoint and publication histories. A different close can change both populations. No common history or numeric conversion has been qualified |
| MIX50_D | All nine signed pairs give the expected score `(trend + reentry) / 2`. One agreeing pair takes full risk, one abstention with one direction halves it and opposition cancels. One account | Both constituents must be simultaneously available. Missing history cannot be interpreted as a zero vote. Quantity, margin and capacity diverge under changed costs |

**Timing.** A 1.12500 / 1.12501 quote produces a 1.125005 midpoint. The 121 fixture checks quote count, spacing and first and last coverage. At 1,999 ms after close it cannot publish. Proof at 2,100 ms publishes then. A later eligible source quote must pass freshness and spread. In the 120 example a pre-feature quote and a wide quote precede the entry. Once the session is consumed it cannot retry. A position held on arrival blocks the next opportunity even when that quote closes the position at target. The 122 endpoint must be unique and fresh with receipt strictly before the partition end. Overlap fails. No inherited capital or pause passes into the next partition.

**Sizing.** At 1.12500 / 1.12510 a 97.65625-point native distance gives a base buy at 1.12512 and an adverse buy at 1.12517. Full and half budgets of USD 25 and 12.50 permit 0.23 / 0.11 lots base and 0.22 / 0.11 adverse. A separate common-cost probe would use 1.12515 adverse. Its hypothetical grid distance of 98 illustrates a representation choice. S26 approves no such conversion.

**Capacity.** The 118 envelope spans invented years 2000–2003 and at most 800 sessions. The 119 and 121 fixtures bound risk events at 256 and messages at 5,000 respectively. Those are separate interfaces. The prior 24-month and 50-active-trade screen cannot replace the P23 chronology or acceptance rules.

## Elliott references

[Elliott checks](../../../tests/program23/test_s26_elliott.py) separate the daily pullback detector, the session-aware strategy and the restricted comparison bridge.

**EWPB_D124 — withheld.** The path confirms alternating daily close pivots at indices 248, 249 and 250 only after indices 249, 250 and 251. Impulse must reach 1%. Corrections of 38.2% and 61.8% pass, 38.1% and 61.9% fail. The completed close must cross the first impulse pivot's observed extreme strictly and agree with the 252-session direction. The tenth subsequent trading bar can break out. The eleventh is expired. Invalidation at the intervening structural extreme precedes both expiry and breakout. A competing nested setup leaves the active slot intact.

The 125 base buy fills at 101112 points with stop 100490, target 102356 and 0.03 lot. The mirrored base sale fills at 98898 with stop 99510, target 97674 and 0.04 lot. The target uses actual slipped entry, while the structural stop stays fixed. No free margin rejects the proposal. These detector and sizing checks leave the eligible venue-day sequence, carried pattern history and full two-cost exit paths unresolved.

**EW_FULL_V1 — withheld.** Require D1 and H4 context, H1 prospective wave 3 or 5, at least 253 bars per frame and every required prior state. In a full-day example, 253 / 1,518 / 6,072 D1 / H4 / H1 bars satisfy scheduled coverage. A missing or late parent publication, lost agreement or incomplete search blocks the setup. Radii 2, 4 and 8 wait for all right-hand bars and reject ties. The test supplies invented wave-count summaries. It cannot certify the complete wave search or its persistence.

The setup tests distinguish ages 10 and 11, structural invalidation with a 10% ATR buffer, the original 2R objective and the 60,000 ms pending interval. At 60,001 ms the pending signal expires. A source time exactly 250 ms after formation in base or 1,000 ms in adverse is too early. One millisecond later passes. At 72 elapsed hours a closed-session quote cannot settle. The first executable quote a millisecond later closes for time and consumes the competing opportunity without re-entry.

**Bridge limitation.** The 146–148 session components can describe schedules the 149 legacy-control bridge refuses. That bridge requires full UTC-midnight days with complete H1 and H4 partitions and exactly 2,000 ms finalization. A one-hour shift, partial day, 2,001 ms delay or lossy float round trip fails its relevant check. The common clock cannot be forced to match the bridge. Neither a standalone 148 check nor an old shared comparison resolves that mismatch.

## Trendline references

[Trendline checks](../../../tests/program23/test_s26_lines.py) use supplied line geometry, original predicates and invented quote records. Line construction, discovery across complete histories, deduplication over restarts and common account parity remain unresolved. The frozen plan is a Level B metadata draft. Source, intervals, calendar, geometry and cost support remain unassigned or incomplete. None of the five rows has an eligible observed count.

| ID | Distinguishing check | Unresolved dependency |
| --- | --- | --- |
| TRL_BRK3_E1 | At least three touches on a mature H4 line. A one-tick close through the line qualifies where half a tick fails. Buffered protection uses the current safety line | Complete line and safety history, missing-safety denominator and ordered Level Q exits |
| TRL_FXR_M | At least three touches, 90-bar formation, 390-bar angle history, safety projected four indices forward, fixed support or resistance target with at least 2R | The target finder also consumes confirmed D1 extremes. H4 alone cannot reconstruct the search |
| TRL_BRK2_E1 | Exactly two touches. The same line cannot also qualify as BRK3 at that instant | Independent as-of membership, duplicate suppression, safety and resulting E1 capacity |
| TRL_BNC_E1 | Contact on an existing line with at least two prior touches. Five indices since the last contact fail where six pass. A formation-bar contact cannot borrow future confirmation | Pre-contact line membership, availability, safety and later exit chronology |
| TRL_BRK3_E1_D1 | BRK3 with the most recent completed daily context agreeing. A due but missing D1 update yields unavailable. Neutral or contrary context cannot authorize entry | Daily publication and independent daily line history in addition to H4 |

**Grid correction.** Retain the [S03 grid column](../s03/coverage.csv) as recorded. The [S26 dependency column](coverage.csv) adds H1 midpoint construction to the five Level Q paths. It also records D1 on FXR_M for target selection, separate from the D1 directional filter on the last variant. The archived 165 panel preflight requires 253 H1, 390 H4 and 253 D1 bars across its joint study. Preserve each active line's full history up to 600 H4 or 600 D1 bars as applicable. A cap of 256 pivots per kind cannot justify silently truncating the search.

**Target evidence.** Within the last 500 scheduled H4 indices, a daily extreme needs a unique matching H4 occurrence. Incomplete coverage, a tie or a price mismatch cannot supply that occurrence. A daily and H4 record of the same physical event do not count twice. With entry 1.10012 and stop 1.09912, a level of 1.102119 rounds short. The 1.10212 level just meets 2R.

**Orders and capacity.** Consume a trigger even when skipped. Respect the next declared H4 close as exclusive expiry. A quote age of 2,000 ms and effective spread of 15 points pass the respective limits. A millisecond or a point more fails. Retain the position limit on the quote that closes the old trade. E1 trails only in the favorable direction and latches a close beyond the line for a later eligible exit. An entry-overlapping H4 cannot contribute whole-bar trailing evidence.

**Opportunity screen.** The original 60 entry-eligible development opportunities per strategy precede occupancy, sizing, realized equity and loss pauses. Retain separate cost records. In a fabricated FXR_M tally, 65 consumed groups include two missing-safety abstentions, a share of 2/65. The 63 attempts comprise 60 eligible, two skips and one pending. The six filters record evaluated / passed counts of 62/62, 62/61, 61/61, 61/61, 61/61 and 61/60. A second tally has 59 eligible. These prove threshold and denominator arithmetic only. Historical counts remain unavailable. A blank denominator has no measured ratio. The original validation screen and any separate paired-exit analysis remain parked.

## What would change the decision

Any future extension needs a separately reviewed native and common implementation, qualified midpoint and executable evidence, aligned calendars with full active state, original gate and trial histories, independently checked risk and settlement, and proof of recovery across interruptions. Preserve the [common horizon and access rules](../s03/ELIGIBILITY.md#chronology-and-minimum-history). Use the original comparison interval. Do not shorten it, invent missing observations or turn an unavailable entry into cash. Only the separate [GD decision](../GATES.md) can admit development after the required release and authorization. S26 has no authority to resume the prior studies.
