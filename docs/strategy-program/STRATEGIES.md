# Implementation register for the 23 strategy proposals

[Program and delivery gates](README.md) · [Engineering plan](ENGINEERING.md) · [Basis for the eight families](../STRATEGY-COMPARISON-23.md)

This register defines the work for each strategy and the evidence required to accept it. [JEA-A passed G2 on invented inputs](s11/G2.md). [ICT-C and delayed C+1h passed S12](s12/README.md). [JEA-B and JEA-D passed S13](s13/README.md). [CL-A and CL-B passed S14](s14/README.md). [TM-D and ICT-B passed S15](s15/README.md). [IE-A, IE-B and IE-C passed S16](s16/README.md). [ICT-G passed S17](s17/README.md). [TM-A and TM-E passed S18](s18/README.md). [ICT-D passed S19](s19/README.md). [ICT-A and ICT-H passed S20](s20/README.md). [ICT-F and CL-C passed S21](s21/README.md). [TM-B and Mayne B50 passed S22](s22/README.md). [JEA-C and ICT-E passed S23](s23/README.md). [TM-C passed S24](s24/README.md). All 23 candidates have passed their individual synthetic checks. [S25](s25/README.md) completes the twelve incumbent accounts for comparison. [S27 passed G3](s27/G3.md) on invented inputs. The [cross-card checks](s27/CONTRACT.md#comparisons-across-cards) and [42 records](s27/accounts.csv) connect the cards to the integrated accounts. The linked chapters specify the lab's interpretations of public teaching. The worked prices below are invented test inputs and expected outputs. They provide no performance evidence.

## How to take a strategy through review

1. **Freeze the specification.** Record the strategy ID, family, revision of its chapter and shared sources below, and a digest of each. Resolve any conflicting interpretation in a reviewed decision before coding. Keep both the source wording and the agreed implementation choice traceable. Every new eligibility filter, expiry, stop, objective or price variant needs a new revision and a research budget decision.
2. **Draw the event sequence.** Define the immutable origin, observations available at each cutoff, required order of events, terminal reasons, one allowed attempt per key and any permitted renewal. Include scheduled invalidation, quoted-price invalidation, supersession and what survives a restart. Each card below specifies the distinguishing transitions. Inherit all earlier cutoffs in its linked rules and execution policy.
3. **Write the expected path first.** For each source case record the named subcases, initial state, ordered synthetic observations, expected events with earliest availability, prices, deadlines, charges, reasons and final state. Have a reviewer derive the answers separately from the implementation. A case describing four variants requires all four. Mirror buy and sell chart logic, then recompute quote sides, rounding, sizing and costs.
4. **Implement one observable decision at a time.** Share facts and calculations. Keep the raw chart path independent of simulated account state. Emit an order proposal with the exact decision evidence or an explicit reason for abstention. Track admission, activation, fill, protection, exit and unfilled expiry separately. Preserve blocked opportunities and unknown evidence. Never infer an earlier fill from the next bar.
5. **Prove the difference.** Pass the linked source cases, the specific checks on the card and the related comparisons below. Replay both sides of each critical threshold, publication just before/on/after a cutoff, a changed future suffix, a duplicate message and a restart at each transition. Require identical prior decisions under changes to later data and identical subsequent ledgers after valid recovery. Retain the first divergent event on failure. Run each strategy alone and in the complete batch in different orders.
6. **Submit the acceptance record.** Link the specification revision, code revision, fixture IDs, expected and actual traces, paired comparison, test report and independent review. An unresolved case blocks the affected sign-off. A passing synthetic suite permits progression to the program's next gate. Historical qualification and statistical conclusions have separate gates.

## Coverage and source ownership

[Sprint 04](s04/README.md) maps the [166 entry cases](s04/entries.csv) and [190 shared cases](s04/shared.csv) to future tests and audits. Use the [case lookup](s04/README.md#reproduce-the-checks) to retrieve a source line, named checks and any related examples. Each sprint records its own evidence. [S11](s11/coverage.csv) covers 13 JEA cases, [S12](s12/coverage.csv) covers 12 ICT cases and [S13](s13/coverage.csv) covers 13 more JEA cases. [S14](s14/coverage.csv) covers 13 CL cases. [S15](s15/coverage.csv) covers 17 TM and 13 ICT cases. [S16](s16/coverage.csv) covers 44 IE cases. [S17](s17/coverage.csv) covers eight ICT cases. [S18](s18/coverage.csv) covers 16 TM entry cases and TM/X12. [S19](s19/coverage.csv) covers ICT/D01–D08. [S20](s20/coverage.csv) covers 16 ICT entry cases and ICT/X08, X09, X11, V02 and V03. [S21](s21/coverage.csv) covers CL/C01–C04 and ICT/F01–F08. [S22](s22/coverage.csv) covers TM/B01–B08, X04, X11, X13 and V05. [S23](s23/coverage.csv) covers JEA/C01–C06 and ICT/E01–E08. [S24](s24/coverage.csv) covers TM/C01–C08 and TM/X10. Full program acceptance remains pending.

Use the prefix and the exact row ID in each linked verification file, for example `CL/E01`, `TM/E01` and `ICT/E01`. These refer to three different obligations. Ranges are inclusive. The cards account for the 166 entry rows. Run the other 190 rows across each applicable shared implementation, account policy and study configuration. Require a trace from every relevant strategy to those results.

| Source catalogue | Chart and clock | Entry rows | Execution | Study integrity | Total |
| --- | --- | ---: | --- | --- | ---: |
| [CL · ComLucro](../comlucro/VERIFICATION.md) | S01–S12 | 12 | E01–E13 | V01–V07 | 44 |
| [JEA · JeaFx](../jeafx/VERIFICATION.md) | G01–G12 | 24 | X01–X16 | V01–V08 | 60 |
| [IE · Inter Equity](../inter-equity/VERIFICATION.md) | G01–G12 | 26 | X01–X18 | V01–V08 | 64 |
| [TM · Trader Mayne](../trader-mayne/VERIFICATION.md) | G01–G12 | 40 | X01–X18 | V01–V10 | 80 |
| [ICT · Inner Circle Trader](../ict/VERIFICATION.md) | Q01–Q12 | 64 | X01–X20 | V01–V12 | 108 |
| **Numbered source cases** | **60** | **166** | **85** | **45** | **356** |

At specification freeze, parse the numbered rows of each source table. Compare their exact set and contents with the reviewed snapshot. Fail on missing, extra, duplicate or changed rows, missing subcases, skipped checks or unlinked results. Preserve checks in surrounding prose, cash examples and walkthroughs as additional obligations. The 356 rows will require more than 356 assertions.

Keep the older study designs as parameterized acceptance fixtures. For example, CL/V03 expects 60 cells, JEA/V06–V07 expect 64 cells and nine test slots, IE/V08 expects nine slots, TM/V09 expects twelve and ICT/V10 expects 21. Exercise those counts on synthetic inputs under the corresponding design. Independently verify the combined program's 42 policies and 168 cells, 52 and 208 with the conditional extension, and 57 reserved statistical comparisons. Do not reopen a prior study or pool its results into this one.

| Family | Cards | Limit / market | Entry cases | Key difference to test |
| --- | ---: | ---: | ---: | --- |
| [F1](#f1) | 2 | 2 / 0 | 14 | Which newly formed boundary can fill on a first return? |
| [F2](#f2) | 6 | 5 / 1 | 36 | What confirms a turn and fixes the subsequent price? |
| [F3](#f3) | 4 | 0 / 4 | 34 | Does a quote remain eligible during the breach? |
| [F4](#f4) | 2 | 0 / 2 | 16 | Is the opposite boundary still available? |
| [F5](#f5) | 1 | 0 / 1 | 8 | Were both boundaries taken in the required order? |
| [F6](#f6) | 5 | 5 / 0 | 36 | Which event after the raid first permits a resting order? |
| [F7](#f7) | 2 | 0 / 2 | 14 | Does the separate expansion still leave room at market? |
| [F8](#f8) | 1 | 1 / 0 | 8 | Did the entire larger area fail before a new retest? |
| **Total** | **23** | **13 / 10** | **166** | **21 potentially different orders plus two filters** |

## Dependencies shared across families

The family describes the final entry sequence. Each proposal retains its own chart clock, pivot, price, stop and opportunity. Compute each of the following 13 starting points once per compatible input revision. Preserve the original key through every branch and use independent simulated accounts. A bar's start, end, publication and first possible action are separate times. Capital letters for levels are local to the linked chapter. M5, M10 and M15 denote five, ten and fifteen minutes. H1 and H4 mean one and four hours. D1 and W1 use the specified daily and weekly sessions.

| Source and starting points | Evidence to freeze before branching | Execution and comparisons |
| --- | --- | --- |
| [CL rules](../comlucro/RULES.md) · H4 impulse for A/B, H1 impulse for C | Latest 120 full parent bars, strict two neighbors each side, alternating directional pivots, continuation close, protected level and terminal swing T. Apply the eight-parent-bar life and earlier invalidations. On the child grid freeze pullback level K before contact or sweep. Allow the first later confirming close through K in bars 1–8. | [CL execution](../comlucro/EXECUTION.md) · [comparisons](../comlucro/BENCHMARKS.md) |
| [JEA rules](../jeafx/RULES.md) · H4 base for A/B, H1 base for C, weekly review for D | Two overlapping base candles, departure from the base and a fully separated fourth candle. Keep the formation ID even after selection. A/B and C need a pre-departure trend, a first structural break and a fresh opposing objective. Retire unfilled work at the eighth following parent bucket or earlier cutoff. D uses weekly renewal. | [JEA execution](../jeafx/EXECUTION.md) · [comparisons](../jeafx/BENCHMARKS.md) |
| [IE rules](../inter-equity/RULES.md) · one recovered H4 excursion | Before the outer bar freeze nearest untouched H4 extremes from 40 eligible centers. Require open inside, strict one-sided breach to Y, close inside and no target touch. Require 16 final M15 children. Use at most 24 further M15 buckets from the scheduled H4 end. Freeze the first eligible M15 pivot K then pullback L. H4 pivots require two neighbors each side, M15 one. | [IE execution](../inter-equity/EXECUTION.md) · [comparisons](../inter-equity/BENCHMARKS.md) · [worked path](../inter-equity/WALKTHROUGH.md) |
| [TM rules](../trader-mayne/RULES.md) · weekly swings for A, H4 origin for B/C/D, London day for E | Use one neighbor per side and a 40-center search where specified. For the H4 origin preserve the first structural break, last opposite candle, range origin R and first terminal swing T centered on the break or next five bars. The entire block must lie in the required half. First return must occur strictly before 48 elapsed hours from T publication. Freeze M15 and M5 references separately before the contact bucket starts. | [TM execution](../trader-mayne/EXECUTION.md) · [comparisons](../trader-mayne/BENCHMARKS.md) · [worked path](../trader-mayne/WALKTHROUGH.md) |
| [ICT rules](../ict/RULES.md) · morning map for A/B/F/G/H, windows for C, Asian box for D, opening range for E | [New York calendar](../ict/CLOCKS.md), Tuesday–Friday. Prior 00:00–16:00 close strictly in an outer third fixes direction and the corresponding extreme T. Require plan known before 19:00. Track T from 16:00. For the morning map select latest J then subsequent K on M5 from 06:00–08:30 strictly before 08:30. Check intact references and last bid between them. Morning raids from 08:30 until strictly before 10:30. | [ICT execution](../ict/EXECUTION.md) · [comparisons](../ict/BENCHMARKS.md) · [worked path](../ict/WALKTHROUGH.md) |

### Price and timing checks inherited by every card

- Use ordered bid observations for chart rules and the executable side for cash. A new decision requires the first qualifying fresh quote with source and receipt both strictly after the last required evidence plus the proposed two seconds. Check intervening observations. Deadline equality expires new work. An activation quote cannot fill its own limit. An already active order can fill and stop on one update.
- CL translates the buy chart level by the frozen spread. The other limit buys require ask to reach their stated level. Test a bid-only visit separately for each policy. For sales recompute ask-side protection and target as specified. Preserve the stop buffer, gross room at the actual modeled price and separate net charges. A stop can lose more than planned across a gap.
- Use 2R minimum gross room except CL, which requires **more than** 2R, and JEA-D and all IE entries, which require **at least** 3R. Here R is the initial gross stop distance. CL alone needs two legal equal halves, half out at 2R and the balance at T with original protection intact. Its pending orders expire at the fourth child bucket after confirmation. The other 20 use full exits. Earlier invalidations and study settlement always apply.
- TM-E uses London time. ICT uses New York time, including the first Silver Bullet hour. Apply local liquidation from 16:00 to strictly before 16:15 to those nine policies, protect first and retain an unresolved close when evidence is insufficient. ICT-A/B/F/H pending orders expire at the earlier of the fourth following M5 bucket end and 11:00. ICT-C and ICT-G have separate cutoffs.
- Test the native UTC daily reference on either side of financing and the program's disclosed common treatment separately. Preserve the original rule trace when a comparison convention changes an admission. Reconcile position limits, pause, financing, costs, duplicate prevention and recovery through the [engineering plan](ENGINEERING.md).

## F1

**Rest at a newly formed area before its first return.** Share detection of first contact and executable touches. Keep formation geometry and cancellation rules separate.

### [JEA-A · Direct H4 entry](../jeafx/strategies/A.md) · JEA/A01–A06

The [S11 acceptance record](s11/CONTRACT.md) traces the original key through both costs, a missed visit, a gap and recovery. The [S13 comparison](s13/CONTRACT.md#same-h4-opportunity) preserves each original key through both accounts.

- Publish the H4 base after separation and lock the nearest fresh D1 opposing zone. Before any return, activate at the near boundary. Protect beyond the whole base. The order gets one continuous bid visit. A return before activation or exit from the interval without a fill consumes it.
- Prove that bids/asks 1080/1090, 1072/1082, 1070/1080 fill a buy at 1080 only on the third quote. A bounce to 1081/1091 immediately after the first quote cancels it. Reconcile stop 979 and objective 1600. Preserve that same parent for JEA-B even if A has already exited.

### [ICT-C · Silver Bullet](../ict/strategies/C.md) · ICT/C01–C08

The [S12 acceptance record](s12/CONTRACT.md) covers all six New York hours, pre-activation misses, both reward screens, account capacity and recovery for ICT-C and its delayed comparator.

- Evaluate the first aligned three-bar M5 gap wholly inside each New York hour starting at 03:00, 10:00 and 14:00. Rest at the near edge, protect beyond the triple and require both 150 chart points to T and 2R executable room. Expire unfilled orders at the hour. Carry a filled position under the normal time exit.
- Reject a triple straddling 10:00, the first aligned gap with 149 points even if a better one follows, or a first executable touch at 11:00. A prior stop can leave the next window available. Spending T cannot. Pair each window with the shifted-hour control.

## F2

**Confirm a directional break and trade a pullback.** A sweep may occur. None of these six requires one. Test an otherwise valid path without a sweep through each. Five seek limits, while JEA-D needs a closing retest and a later market quote.

### [CL-A · M15 order block](../comlucro/strategies/A.md) · CL/A01–A04

The [S14 gap and block record](s14/CONTRACT.md#one-branch-or-neither) covers spent gaps, failed blocks and both equal exits. A failed A block leaves B ineligible.

- On the first M15 visit to the selected fresh H4 gap, require the opposing pullback and a later close through K. From the final turn extreme U through that close select the newest directional gap. Search back from before its middle candle through U for the latest opposite candle. Check whole-block position, departure and freshness from the third candle. Rest at its edge, protect beyond U and aim for the H4 T.
- Expect long entry, stop and exits of 1095, 999, 1287 and 1450. Reject a missing, overlapping or touched block. Keep the gap classification even if A fails. No second visit or fallback into B.

### [CL-B · M15 retracement](../comlucro/strategies/B.md) · CL/B01–B04

The [S14 retracement record](s14/CONTRACT.md#execution-and-equal-exits) verifies exact prices and split settlement. The [three-key test](s14/CONTRACT.md#three-keys-on-one-tape) checks both books against the same chart evidence.

- Use A's exact parent and turn. Require **zero** directional gaps on that turn, including spent gaps in the count. From frozen endpoint V measure 70.2% toward U, round the bid level down for buys and up for sales and retain the 61.8–78.6% band. Validate first V strictly after the selected U and no subsequent pre-activation touch. Use A's protection and exits.
- Change the third low from 1085 to 1086 on the worked path. Only the first admits B. Reconcile raw 1059.6 with executable 1069. A later extension of V or new gap cannot alter it. Flag short legs and reject unknown ordering or zero distance. Partition every common key into A, B or neither.

### [JEA-B · M15 confirmation and second base](../jeafx/strategies/B.md) · JEA/B01–B06

The [S13 paired account record](s13/CONTRACT.md#independent-funding-and-missed-trades) includes A stopping out before B can act, one-sided fills and independent missed trades.

- Observe JEA-A's first H4 bid contact in M15 bar t. Freeze the opposing pivot before t starts. The first later break must be t+2 through t+8 with a two-bar base beginning no earlier than t, overlapping H4 by at least one tick of width. Require next-bar separation. Rest at the new base for at most four subsequent M15 buckets, first continuous visit only. Protect beyond that base, retain the D1 target.
- A first break at t+1 consumes the opportunity. A break at t+8 can separate at t+9 within the earlier parent deadline. Expect 1100, 1029 and 1600 on the linked buy. Count every common first visit even when another parent supersedes one branch.

### [JEA-D · Weekly plan and hourly hold](../jeafx/strategies/D.md) · JEA/D01–D06

The [S13 weekly record](s13/CONTRACT.md#weekly-change-and-market-retest) verifies changing reviews, first retest timing, market room, overnight fees and weekend gap settlement.

- Require complete W1 and final D1 publication before reopening. Freeze the weekly direction, one fresh D1 zone and opposing D1 target. On first contact use the pre-contact H4 pivot and first break in the next six H4 bars. Require the first H1 retest in four eligible hours after publication to close on the intended side. Attempt market in the next contiguous hour, before week end, with 3R room and a stop beyond the daily zone.
- Publication at 12:00:01 excludes the 12:00 H1 bar. An early retest during the delay or first failed hold ends the attempt. Verify two reviews can share an unused origin, a spent one cannot return, and an open trade survives a new review with financing and weekend gap handling.

### [TM-D · M5 displacement and midpoint](../trader-mayne/strategies/D.md) · TM/D01–D08

The [S15 Mayne path](s15/CONTRACT.md#mayne-origin-and-gap-clock) separates the first contact, the break and the third candle. The [timing comparison](s15/CONTRACT.md#timing-comparisons-and-settlement) isolates the earlier gap and the later near edge.

- Use the common H4 block and the first in-zone M5 contact V. Reject a break on V. Require the first crossing close in the next six bars to pass Mayne strength. Freeze the adverse extreme through the bar before the break. Both the break and its immediate successor must hold it. On the successor's publication rest at the three-bar gap midpoint for six M5 buckets. Protect beyond the frozen extreme and retain H4 T.
- Reject a weak first crossing despite later strength, a zero median or a wick tie at the gap. The 1360–1481 gap gives 1420 for a buy. The reflected 1519–1640 gap gives 1580 for a sale. Compare earliest activation with CL-C and ICT-A on an aligned synthetic break.

### [ICT-B · Optimal Trade Entry](../ict/strategies/B.md) · ICT/B01–B08

The [S15 endpoint path](s15/CONTRACT.md#ict-endpoint-path) preserves the first V. The [matched accounts](s15/CONTRACT.md#four-independent-fill-outcomes) use independent limits and costs.

- From 08:30 use the first M5 close through K ending by 10:30. Require a valid opening side and ICT strength. Freeze U from J's center through the preceding bar and V on the break. Require the break to hold U. Measure 62% back from V, round directionally, retain the 62–79% band and check all bids after the first V. Protect beyond U. Gap and raid are optional.
- U/V of 1180/1410 produce 1267. The mirror produces 1733. Reject a premature return inside the break candle or a rounded level outside the band. Compare to the independently priced midpoint control, including a path that reaches only the midpoint.

## F3

**Attempt market while the adverse level is still breached.** The first three cards share the earlier H4 recovery. Their delayed decisions must precede both the branch deadline and 900 elapsed seconds after the trigger. ICT-G acts inside its own unfinished M5 bar.

### [IE-A · Da Vinci](../inter-equity/strategies/A.md) · IE/A01–A08

The [S16 walkthrough](s16/CONTRACT.md#first-breach-and-defense) shows the shared recovery and the break requirement that distinguishes A from IE-S.

- After the first valid K/L pair require a later M15 close through K, published strictly before the first bid breach U of L. Apply the common early-break disqualification through L confirmation. From U through the delayed quote stay beyond L but safe of the outer Y. Protect beyond Y and aim for the opposing H4 swing with 3R room. Share these exits with B and C.
- Trace K 1180, L 1100, break close 1186 and U at 1099. If U publishes the break, A misses while the simpler S control can act. A quick recovery across L cancels A and a second breach cannot restart it.

### [IE-B · Additional defense](../inter-equity/strategies/B.md) · IE/B01–B08

The [S16 capacity example](s16/CONTRACT.md#capacity-after-a-skip) verifies a later B fill while A holds the earlier position.

- Filter A's raw opportunities. Require a separate whole M15 defense starting with the break known and published strictly before U. Its adverse extreme must approach L from the safe side within floor(one quarter of the K–L distance), endpoints included, with width at least one point. Require a close strictly beyond K. Retain A's original decision at U and every order term.
- With L 1100 and K 1180, lows 1100 and 1120 pass the location check and 1121 fails. A defense published on U fails. Multiple defenses give one opportunity. Assert identical orders and fills on shared signals under identical account state.

### [IE-C · Deeper liquidity block](../inter-equity/strategies/C.md) · IE/C01–C10

The [S16 deeper block checks](s16/CONTRACT.md#deeper-contact-and-no-retries) cover the first contact and the original one-hour clock through execution.

- Require exactly one of the 16 H4 children to set Y, at index 2–15. Use its preceding child's adverse edge Z and following child's separation. Check freshness from that following child. Retain A through U, without B's defense. Wait for first contact W inside the block. Returning across L is permitted, reaching K ends the wait. Require uninterrupted safe contact through decision and both W and entry strictly within 60 minutes of U.
- A jump to 1038 can set U and W together on the worked 1000–1040 block. A jump to 1000 invalidates it. A bounce to 1041 during processing misses. Prove a C entry remains possible after A's failed decision. Keep the same outer Y stop.

### [ICT-G · Turtle Soup](../ict/strategies/G.md) · ICT/G01–G08

The [S17 worked sequence](s17/CONTRACT.md#worked-sequence) shows how the old gap and the timestamp of first contact determine the two entry opportunities.

- At 08:30 select the nearest untouched aligned H1 gap beyond J, in the proper half of the prior range, completed between 00:00 and 06:00 inclusive. After the first breach demand contact in that M5 bar before recovery. Stay inside the gap, strictly clear of its far edge, through the delayed market decision before the bar ends and before 10:30. Protect beyond the old gap.
- A jump through the far edge, escape during processing or later-bar contact fails. Mutate the unfinished bar's eventual low and verify unchanged original protection. On the worked path reconcile 1202 versus 1242 for the recovery control, both with stop 1149.

## F4

**Recover inside and target the untouched far side.** Track a touch of the destination even while awaiting publication. Record the first crossing and the scheduled calendar independently of the eventual close.

### [TM-A · Weekly Swing Failure Pattern](../trader-mayne/strategies/A.md) · TM/A01–A08

The [S18 reopening examples](s18/CONTRACT.md#worked-reopening) cover both US offset changes, Friday publication and delayed evidence.

- Before a regular week opens, freeze the nearest untouched weekly swing on each side. Require an inside open, strict one-sided breach, untouched opposite side and weekly close strictly back inside. Protect beyond the failed weekly extreme. Attempt market in the first 60 elapsed minutes of the next regular scheduled week. Every reopening bid through decision must remain inside.
- On a 1100–1900 map, a low of 1050 and close of 1150 can qualify. A reopening bid of 1090 invalidates the buy. Reopening at 1800 can leave insufficient room. Check New York offset changes, holiday exclusions, late publication, carry and a gap through protection.

### [TM-E · London Power of Three](../trader-mayne/strategies/E.md) · TM/E01–E08

The [S18 London comparison](s18/CONTRACT.md#one-reclaim-and-two-decisions) follows both decisions from a common reclaim through [local settlement](s18/CONTRACT.md#london-settlement-across-dst).

- Tuesday–Friday, use the preceding regular London day's outer-third close. Freeze 28 full M15 candles from midnight to 07:00. Require positive width at most half the median of 20 prior regular weekday ranges. From 07:00 to before 10:00 require the first adverse breach, an inside close and a separate close through the reclaim candle's favorable extreme within two more bars. Remain strictly inside after recovery. Attempt market in the next M15 bucket before 10:00. Protect beyond the excursion and target the opposite edge.
- At a prior median of 900, 450 passes and 451 fails. A third-bar confirmation or publication at 10:00 is too late. Compare with E0 at the first reclaim. Resolve protection before a 16:00 London liquidation and flag a missing close by 16:15.

## F5

**Require the opposite boundary to have gone first.** The opening reference, the range and the outside destination are three different facts.

### [ICT-D · Judas Swing](../ict/strategies/D.md) · ICT/D01–D08

The [S19 candle test](s19/CONTRACT.md#breach-order-and-midnight-recovery) reverses two bids with identical OHLC. The [TM-E comparison](s19/CONTRACT.md#disagreement-with-tm-e) holds the funded quotes common across the two accounts.

- Use 20 complete M15 bars from 19:00 on the prior New York date to midnight. Require positive width at most one quarter of the prior reference range and first midnight bid O strictly inside. For a buy require a strict high breach first, then a strict low breach. The second breach bar must close above O and below the high. Mirror for a sale. Stay within that open interval to the delayed decision in the next M15 bucket before 05:00. Protect beyond the second excursion and target the separate prior-session T.
- Permit two excursions in one candle only with proven order after the box and O were available. Reverse their tick order without changing OHLC. The buy must disappear. An exact close on O or a later exit and re-entry into the eligible interval fails.

## F6

**Require a raid, a later break through a smaller swing and an executable return.** The selected gap, breaker edge, strength and signal candle vary by card. A reversal on the sweep bar cannot substitute for the later break.

### [CL-C · M5 sweep with a completed gap](../comlucro/strategies/C.md) · CL/C01–C04

The [S21 gap comparison](s21/CONTRACT.md#the-same-0900-break) varies one quote after the break. [Split sales](s21/CONTRACT.md#split-sale-protection) cover ask widening, overshoot and gaps through the stop.

- Arm the independent H1 trend without demanding an H1 gap. On M5 require a strict sweep of intact J and strict same-bar reclaim with the opposing pullback in place. Freeze J and K. Reject a double sweep or K break on that bar. A subsequent close at J or on the adverse side before confirmation invalidates the turn. A wick may extend U. The newest directional gap must already be complete and fresh at the first closing break. Rest at its rounded midpoint with CL spread conversion, protection beyond U and final H1 objective.
- Distinguish an equal touch, an excursion closing exactly on J that spends only that level, and a valid reclaim. A gap one bar late fails. No B fallback. Reconcile the buy limit 1100, stop 999 and exits 1302 and 1450.

### [TM-B · M15 breaker with a depth filter](../trader-mayne/strategies/B.md) · TM/B01–B08

The [S22 price checks](s22/CONTRACT.md#independent-variations) vary Y and K independently. The [shared TM-D origin](s22/CONTRACT.md#one-h4-origin-and-two-clocks) compares both limits and their execution clocks.

- Freeze M15 L then K before first H4 return. Require K's candle to be the specified last directional candle. The first strict penetration of L must occur in the contact bar, which opens on the original side and closes beyond L with adverse extreme Y inside the block. Check Y's H4 depth exactly in 61.8–78.6%. Require a later close through K within four M15 bars, then rest at K for up to four more. Protect beyond Y and retain T.
- On R 1000 and T 2000, 1214 passes the depth bound while 1213 fails. A valid numerical depth can still miss the block. A wick alone through L fails. A fourth-bar break can qualify, a fifth cannot. Compare to B50 with identical order prices on shared signals.

### [ICT-A · 2022 mentorship model](../ict/strategies/A.md) · ICT/A01–A08

The [S20 purchase](s20/CONTRACT.md#worked-purchase) follows the first raid through A's delayed order and the A0 comparison.

- Require a strict raid of J with no earlier break through K and no K touch in the raid candle S. A close reclaiming J is optional. Hold S's adverse extreme Y. In the next four M5 bars require the first close through K to pass opening and ICT strength checks. The immediate successor N must complete the aligned gap around that break and also close through K. After N rest at its near edge, protect beyond Y and target T.
- A weak first shift ends A even if a stronger one follows. Compare to A0 on that first shift. Reject a missing gap on N despite a later gap. For edges 1300 and 1340 expect a buy at 1340 only after activation. A bid of 1338 with ten-point spread misses.

### [ICT-F · Intervening breaker](../ict/strategies/F.md) · ICT/F01–F08

The [S21 candle tests](s21/CONTRACT.md#the-intervening-candle) use A's morning map and compare both directions under both cost profiles.

- Reuse A's J, K, S and hold of Y. Require the actual intervening K candle to have the right body color, positive range and its entire interval strictly clear of J. Take the first directional crossing close in the next four bars with a valid open. Rest immediately after that signal's processing at the K edge, protecting beyond Y. Neither relative strength nor a gap is required.
- A wrong-color K cannot be replaced. A modest crossing without a gap can admit F alone. Confirm that a visit inside the crossing candle cannot fill. On one path a subsequent return to 1320 can fill F before A has enough evidence. On another, a first return to ask 1330 can fill A at 1340 while missing F.

### [ICT-H · SMT divergence](../ict/strategies/H.md) · ICT/H01–H08

The [S20 paired histories](s20/CONTRACT.md#four-peer-histories-on-the-same-raid) distinguish late proof from missing evidence. The [capacity injection](s20/CONTRACT.md#occupied-account-and-restart) stays outside the two-day comparison.

- Apply a synchronized GBPUSD filter to A's raw EURUSD instruction. Use the same scheduled S on each market, then all complete M5 bars strictly after S through N inclusive. The pound must extend its own adverse S extreme while EURUSD holds. Require independently supported finality by A's publication. Preserve A's timing, prices, order, protection and expiry. Only EURUSD can be traded.
- Prove a peer tie gives a timely negative, genuine finality 100 ms late misses, and missing or ambiguously ordered observations are unknown and block the affected paired study. No raw H without A. [ICT/H08](s02/H08.md) injects the occupied slot only for admission testing. A genuine abstention can change capital and later size even though both accounts must start the next eligible day flat.

## F7

**Require a separate expansion through the opposite side after recovery.** Keep the first failed or weak crossing in the ledger. An earlier chart price cannot supply the later market fill.

The [S23 checks](s23/CONTRACT.md) isolate the seven M10 closes and the four M15 quarters. The [far-edge comparison](s23/CONTRACT.md#three-uses-of-the-far-edge) shows why an exact early touch can leave all three accounts flat.

### [JEA-C · Slowdown, sweep and M10 expansion](../jeafx/strategies/C.md) · JEA/C01–C06

- Require the unique fresh M10 base inside the H1 base with departure and separation in the H1 departure hour. Freeze the opposing H4 objective. From seven preceding closes compute signed early and recent progress E and F. Require E positive, 0 ≤ 2F ≤ E and 2W ≤ E for the three-bar shelf width W. Require two extremes within two ticks of its adverse edge. On first H1 contact the same M10 bar must reach the nested area, sweep and close back inside. In the next three bars require the first close through the opposite shelf edge with directional body at least W.
- Attempt market in the following M10 bucket still beyond the shelf. Protect beyond the farther of nested boundary and sweep. Reproduce E 140, F 20, W 42 and the sale 1228, stop 1371, target 810. Reject a parent-only first visit, weak first expansion, fresh adverse extreme or fourth-bar break. Test both equality bounds.

### [ICT-E · New York Power of Three](../ict/strategies/E.md) · ICT/E01–E08

- Use four M15 candles from 07:30 to 08:30, positive width up to one quarter of the prior range, T beyond the far edge and the first 08:30 bid strictly inside. Require an adverse breach first without touching the opposite edge through that bar. Close back inside past the opening bid by 10:00. In the next four bars require the first closing break of the far edge with valid open and ICT strength. Reject a renewed adverse touch. Hold the expansion through the next-bucket market decision before 11:00. Protect beyond the excursion.
- A wick alone may precede the expansion. A weak first crossing close consumes it. A 10:00 reclaim can qualify, an 11:00 expansion cannot. Reject the modeled buy at 1440 with stop 1149 and objective 2000 because 560 points of room fall short of 582.

## F8

**Reverse only after the original H4 area fails in full.** The other accounts' gains and losses are irrelevant to this signal.

### [TM-C · Breaker-block reversal](../trader-mayne/strategies/C.md) · TM/C01–C08

The [S24 retests](s24/CONTRACT.md#both-retests) preserve the original width and the frozen opposite target. The [three-account comparison](s24/CONTRACT.md#direction-and-opportunity-keys) changes the later retest while holding earlier continuation losses fixed.

- Use the same H4 origin as TM-B/D. Before the first return bar freeze the nearest untouched opposite H4 swing T2 beyond the block. Require a full bar starting after map availability, opening on the original side and closing strongly through the entire area in the new direction. Original T and T2 must survive through that bar. Rest on a subsequent retest of the former far edge for six H4 buckets. Protect beyond the opposite endpoint of the original block.
- A close exactly at the boundary, late second failure or retest inside the failure candle cannot supply the trade. For a sale at 1150 with stop 1391 reject T2 of 1010. A separately frozen wider map with T2 of 510 can qualify. Never substitute the farther target on the first path. Preserve any earlier committed B or D loss.

## Integration checks across cards

Run these comparisons on deliberately small synthetic paths before using historical prices. Where two rules require different clocks or contexts, supply each with its own valid setup and vary only the event being tested. Save the first divergence, the decisive evidence and both resulting ledgers. Identical outcomes in one scenario can conceal different rules.

| Change one feature | Expected observation |
| --- | --- |
| Set a base top at 1080 and the near edge of a gap at 1130. Let ask return only to 1130. | JEA-A's 1080 buy does not fill. An eligible ICT-C limit at 1130 can fill. Check geometry separately from the required H4 and M5 clocks. |
| Supply an M5 break ending 09:00 and a return at 09:02. | CL-C can already have a valid order from an earlier completed gap. TM-D and ICT-A still need the bar ending 09:05. For the same later gap, compare midpoint with near edge. |
| With ten preceding bodies of 10 use a bullish body of 16 in a 20-point range closing in the top quarter. Then use a body of 20 in a 40-point range with the same closing location. | First passes Mayne strength and misses ICT's twice-median threshold. Second can pass ICT while missing Mayne's 60% share. Mayne requires at least 1.5 times the median as well as the share. Both require a positive median and the appropriate closing quarter. |
| Use an illustrative rising leg from 100 to 200 and observe a low of 130. | CL-B's raw retracement is 129.8 before rounding and spread conversion. ICT-B's is 138. TM-B tests a 70% location and still needs a separate K price. |
| For a bullish 100–110 box vary the fate of 110. In the first path keep it untouched through confirmation. In the second take it before the low breach. In the third close strongly above it after recovery. | TM-E needs 110 available as the destination at entry. ICT-D needs it taken first. ICT-E needs the later crossing as confirmation. Independently check each clock, reference bid, room and outside target where applicable. |
| Preserve a common TM H4 origin, fill a continuation, then reverse fully through the area on its first H4 return. | B or D can lose before C is eligible. C may later qualify or miss the retest irrespective of the loss. Changing C's future resolution must leave earlier B/D exposure intact. |
| Admit an earlier IE-A trade skipped by IE-B and present a later shared signal while IE-A is busy. Test ICT-H separately on two days. | Both filters retain raw subset and equal-state parity. IE-A can still be occupied. ICT-A cannot carry a filled position into a second valid daily attempt. Use the [two-day sizing example](s02/H08.md) for reachable A/H divergence. |

### Seven additional controls to deliver with their parents

Use the [control register](COMPARATORS.md#seven-matched-variants) for the complete account inventory. These seven receive separate policy IDs, ledgers, eligibility reasons and cost runs. Preserve each source's local name with its educator. They add no candidate or family. Test the following before accepting the corresponding comparison.

| Control | Required contrast |
| --- | --- |
| [IE · S](../inter-equity/BENCHMARKS.md) | Without the later participation break I, S can act on U. A's raw signals are contained in S. Both must still reject an early break on L's confirmation bar. |
| [TM · B50](../trader-mayne/BENCHMARKS.md) | Remove only the narrow depth check. Keep the required half of the larger range. Every raw B has a B50 counterpart at K. |
| [TM · E0](../trader-mayne/BENCHMARKS.md) | Act after the reclaim, still strictly inside through decision, before the next M15 interval ends or 10:00. A rejection here cannot veto E's later turn. |
| [ICT · A0](../ict/BENCHMARKS.md) | Remove only relative body size and closing quartile. Preserve data completeness, directional crossing and gap. Every raw A is contained in A0. |
| [ICT · B50-ICT](../ict/BENCHMARKS.md) | Use the rounded midpoint strictly inside U and V. Remove the entire 62–79% rule and recompute first return, room and size at that price. |
| [ICT · C+1h](../ict/BENCHMARKS.md) | Rebuild triples inside hours starting at 04:00, 11:00 and 15:00. At 16:00 cancel the final pending order and apply protection before liquidation of any held risk. |
| [ICT · G-return](../ict/BENCHMARKS.md) | After G's valid contact, permit exit via the near edge and require strict recovery of J, held through a fresh delay. Preserve the far edge, K, T, original bar end and 10:30 cutoffs. A missed immediate decision can coexist with valid recovery. |

For every shared origin, reconcile both branches, either branch alone and neither, first on observed opportunities and again on fills. Identify unobservable paths separately. Record elapsed time, prices, quantity, costs, unused opportunities and subsequent capacity effects. Feed the results to the [program comparison](EVALUATION.md). Keep the full [quality gates](GATES.md) and [delivery records](RECORDS.md) attached to the strategy revision.
