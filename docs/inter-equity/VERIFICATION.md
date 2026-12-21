# Acceptance cases for a future implementation

[Research guide](README.md) · [Rules](RULES.md) · [Worked prices](WALKTHROUGH.md) · [Price and cash handling](EXECUTION.md) · [Study](STUDY.md)

**These 64 cases are specifications. None has been executed against a strategy.** The [study's 64 cells](STUDY.md) count accounts across costs and periods and are unrelated to this checklist. Use fabricated observations before considering any eligible historical input. No account, network request or terminal is needed to design these cases.

Start from the worked long unless a row states otherwise. Use a fresh independent account for each case. When changing a value, preserve OHLC consistency, timing, grid and all unaffected prerequisites. Repeat directional tests on the reflected sale, retaining the correct spread conversion. Compare complete transition histories and the first event where alternatives differ. A correct final balance can conceal a duplicate entry or an incorrect exit.

## G · Common information and parent selection

| ID | Change or observation | Required outcome |
| --- | --- | --- |
| G01 | The second H4 right neighbor has ended but is not published before O starts | The proposed reference is unavailable. Later publication cannot authorize that origin |
| G02 | Equal neighboring lows, or one outside candle qualifies for both H4 pivots | No ambiguous new reference. A valid earlier pivot remains subject to its own visits |
| G03 | A pivot center lies exactly 40 eligible H4 bars back, then 41 | Inside the search at 40 with required neighbors, outside at 41 |
| G04 | A quote only equals a confirmed extreme during a partial session before O | That particular price is already spent even though the partial bucket cannot form a pivot |
| G05 | Two surviving highs exist. The nearer leaves less than 3R at entry | Freeze the nearer one. Reject for insufficient room. Do not switch targets |
| G06 | Open of O is at E, or low equals E without trading through, or close equals E | Each separately fails a long setup |
| G07 | O trades below E but reaches T before closing back inside | Reject both directions. Do not infer the profitable path from its close |
| G08 | Y is revisited between the scheduled end of O and its publication | Retire all unfilled branches before activation |
| G09 | O is published one second into 08:00. A possible child high printed in that bucket | Exclude that partial child. Earliest usable start 08:15, deadline still 14:00 |
| G10 | A scheduled closure interrupts the six-hour window | Exclude the parent by the calendar in advance. Record as scheduled, distinct from corrupt data |
| G11 | A quote at exactly 14:00 would trigger U for the 08:00 origin end | Expiry wins. A later position already open from this parent remains protected |
| G12 | A purported pivot in the new quarter-hour depends on a quote exactly at the prior candle's end | Boundary quote belongs to the new candle. No duplicate use in the old one |

## A · Da Vinci and the simpler control

| ID | Change or observation | Required outcome |
| --- | --- | --- |
| A01 | Use the complete worked tape | K 1180, L 1100, I close 1186, U at bid 1099. S and A identify one key |
| A02 | First confirmed L is 1060 and a later pivot is 1100 | E equals the first L. Reject the pair. No replacement with the later pivot |
| A03 | A wick trades above K but all eligible closes are at or below it through U | S remains possible. A, B and C have no I |
| A04 | A close through K occurs on L's confirming bar | Too early for this design. Reject the common pair, including S |
| A05 | A bid pierces L before I but the same bar later closes high enough for I | U can trigger S. Never repair A with the later close |
| A06 | A valid I would be published by the same update that first breaches L | No prior break known to A. S may have the opportunity |
| A07 | Bid equals L and then trades one point through. Repeat with only ask above the short reference | First strict bid crossing only. No sale on ask alone |
| A08 | After U the bid reclaims L within one second and breaks again after three | First A attempt cancelled. No new attempt. C may remain eligible below K |

## B · Additional reaction

| ID | Change or observation | Required outcome |
| --- | --- | --- |
| B01 | A full eligible F has low 1112 and close 1184 | B qualifies with width 20, using A's U and order terms |
| B02 | Low equals 1100 or 1120 with a qualifying close | Both endpoints are inside the band. An exact touch of L is permitted |
| B03 | Low equals 1121 and no other defense occurs | A may proceed. B records no defense |
| B04 | D is 79 points, then only three | Width is 19 for the first. Second has width zero and cannot qualify |
| B05 | The same candle that established I also dipped into the band | No F on I. A separate candle is required |
| B06 | The following bar was already under way when I was published, or its qualifying close equals K | Neither case establishes F |
| B07 | A prospective F visits 1099 and subsequently closes at 1190 | The breach comes first. B cannot use this bar's subsequent recovery |
| B08 | Two defenses qualify before U. Compare a second run where F becomes known on U itself | First run retains one original F and one attempt. Same-event-only defense is ineligible |

## C · Liquidity block

| ID | Change or observation | Required outcome |
| --- | --- | --- |
| C01 | P low 1040, Q low 1000 unique, N low 1055 | Publish [1000,1040] only after O and every child are final |
| C02 | Q is child 1, 15 or 16 in separate otherwise valid examples | Only 15 has both required neighbors. Wait for child 16 to be final |
| C03 | Two different children print Y versus two quotes in Q at Y | The first lacks uniqueness. The second still has one eligible child |
| C04 | P low exceeds E or N low equals Z | No valid purchase block. A remains separately eligible |
| C05 | Early exact touch of Z after N and before I, followed by apparent recovery | C's block is spent even if the later smaller sequence would look ideal |
| C06 | U at 1099, minimum 1041, then bid returns to 1180 | C missed. No new life if the block trades later |
| C07 | One new quote moves from above L directly to 1038, or directly to 1000 | First path observes U and W together and waits for execution. Second invalidates all unfilled plans |
| C08 | After U, bid reclaims L but stays below K and then reaches Z | C can still act on W. A may already be cancelled or filled |
| C09 | W falls exactly 60 minutes after U, or W just precedes the deadline but the decision would follow it | Both miss. No later U restarts the clock |
| C10 | W at 1040, then 1041 during the wait. In another run bid remains 1036 while ask is 1046 | First attempt cancels. Second may pay above the bid block after spread and slip |

## X · Executable prices, account risk and recovery

| ID | Change or observation | Required outcome |
| --- | --- | --- |
| X01 | Incoming quote exactly two seconds after U, then one strictly later on both clocks | No fill on equality. Evaluate only the first eligible later quote |
| X02 | Source precedes readiness but receipt follows. Repeat with clock bounds straddling readiness | First is too old. Unresolved material ordering cannot certify a fill or a clean miss |
| X03 | Decision spread 15 points, then 16 in an alternate run | First can qualify. Second consumes the attempt. Later compression gives no retry |
| X04 | Positive d, available g exactly 3d, then a point below | Equality passes. Shortfall fails before any exposure |
| X05 | Base long at 1096/1106 after U, then its reflected sale at 1504/1514 | Buy 1108 with H 999 and G 1600. Sell 1502 with H 1611 and G 1010 |
| X06 | Compare base and adverse accounts for A and C at the worked quotes | A lots 0.21 and 0.19. C lots 0.43 and 0.37. Recompute slipped price before quantity |
| X07 | Base long A with an ordinary stop print at 999. Repeat with the next bid 900 | Base stop at 997 loses USD 24.78. Gap fill at 898 loses USD 45.57 before carry |
| X08 | C long already open at 1048 gaps to bid 900. Separately move through the target to 1650 | Gap loses USD 67.51. Target pays only 1600 with net USD 234.35, no overshoot in peak |
| X09 | Existing sale with effective stop 1611 receives 1599/1611 | Widening spread triggers cover at 1613 base despite bid below Y. Ignore entry spread filter |
| X10 | Long A crosses Wednesday's UTC financing boundary, then takes an ordinary stop | Charge USD 1.89 once. Net loss USD 26.67 including commission |
| X11 | A held position spans a normal Friday through Monday opening, including a restart | One Friday unit at Saturday midnight, no weekend units. All due charges once before processing the opening |
| X12 | Equity starts the day at USD 10,000. Current equity becomes 9906, 9901 or 9900 with USD 118 per lot estimated stop cost | Maximum 0.05, below minimum, then latched pause respectively |
| X13 | An open loss triggers the daily pause, then the position recovers before midnight | Keep protection and maintain the pause through recovery and restart. Refresh at the next boundary before any new debit |
| X14 | Free margin permits fewer steps than planned risk does. Repeat below allowed minimum | Reduce to the largest affordable legal step or pass. Never round up for minimum size |
| X15 | Two parents trigger together while free. Another arrives on the first opportunity's rejection or exit | One deterministic reservation. No promotion of runner-up, duplicate, hedge or same-event reuse |
| X16 | Exact event redelivery after a crash around fill, charge, pause and stop | Replay is idempotent. Same cash, prices, cursor, checks, active quantity and parent status as uninterrupted replay |
| X17 | Same identity with a different price, crossed sides, corrupted latch or unreconciled fill | Fail integrity and prevent new exposure. Do not assume flat or silently resequence events |
| X18 | Final liquidation collides with a stop. Repeat without any valid closing quote through cutoff | Stop executes first. Missing evidence leaves liability unresolved and invalidates the result |

## V · Research integrity and comparison

| ID | Deliberate challenge | Required outcome |
| --- | --- | --- |
| V01 | Replace all observations after a chosen timestamp and repeat at successive prefixes | Every published state and decision through the timestamp is unchanged |
| V02 | Same completed bid OHLC but different within-bar ordering of T and U | Different quote-level outcomes, no claim of exact execution from candle alone |
| V03 | A raw B trigger exists without A or a raw A trigger without S. Separately B fills while A is busy | First case fails logic. Second is permitted with independent account evidence |
| V04 | Reconcile the five invented rows in [the comparison](BENCHMARKS.md) | A +10, B +5, C +4. Joint fills alone favor C by two over A |
| V05 | Repeat the same block or price idea on several accounts and in an interview replay | Preserve the common observation. Do not multiply the number of independent opportunities |
| V06 | Attempt to warm up using excluded history or carry positions into validation | Reject before evaluation. Reset funding and require eligible prior history |
| V07 | Trade-free eligible days, missing required evidence and a policy with no losses | Distinguish zero, invalid and undefined. No favorable substitution in inference |
| V08 | Nine adverse comparisons with a missing row and a stronger result in development | Preserve nine slots with missing comparison marked untestable. Never select development as validation or shrink the correction family |

Before any future order component, additional demo-specific tests must verify default-off behavior, actual account-type checks at connection and immediately before submission, account switches, real and contest rejection, lost acknowledgements and uncertain partial fills. No execution code or permission is included here.
