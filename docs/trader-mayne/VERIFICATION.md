# Proposed acceptance catalogue

[Guide](README.md) · [Shared rules](RULES.md) · [Invented tapes](WALKTHROUGH.md) · [Order handling](EXECUTION.md)

**80 future checks.** These are expected behaviors to verify before any performance work. No strategy code exists in this package and no acceptance test is represented as executed. The [76 study cells](STUDY.md) count different accounts, periods and cost scenarios.

Use synthetic prices without source accounts. Begin from a known valid history and change the described condition only, maintaining coherent neighboring candles and timings. Mirror each directional check, preserving bid and ask conventions. At every failure retain the first unexpected decision and all information then available. An equal final balance can conceal an incorrectly timed order.

## G · Shared selection and chronology

| ID | Challenge | Required behavior |
| --- | --- | --- |
| G01 | Pivot with one smaller neighbor, tie on the other side | No strict high. Mirror for a low |
| G02 | Outside candle is both the highest and lowest of three | Exclude both labels |
| G03 | Center exactly 40 completed bars back, then 41 | First eligible if neighbors and publication permit. Second outside window |
| G04 | Right neighbor ends at J's opening and publishes afterward | Reference unavailable before J. No later correction to the decision |
| G05 | Earlier wick above H but no earlier close above it | May still supply a structural reference. Already spent as an untouched target |
| G06 | J opens beyond H, closes at H, or never clears the block | Reject each case. No directional origin from equality |
| G07 | Two earlier down candles before a bullish J | Use the last qualifying one from R onward. A rejected location cannot revive the first |
| G08 | First potential T centered on J+5 versus J+6 | First inside formation allowance, second too late |
| G09 | Return reaches b while T's right neighbor is forming | Original buying area spent before it could be selected |
| G10 | Block touches exact midpoint or price tags T before first return | Both reject the pending larger idea |
| G11 | First contact exactly 48 hours after T publication or across a scheduled break | Expire. Preserve separate reasons and never extend for an attractive return |
| G12 | Most recent strength reference publishes one second into candidate, before its close | Include it in the fixed preceding ten only when checking the completed candidate. No decision on incomplete evidence |

## A · Weekly swing failures

| ID | Challenge | Required behavior |
| --- | --- | --- |
| A01 | Old low 1100. Week reaches 1050, closes 1150 and stays below 1900 | Eligible purchase thesis only after the close |
| A02 | Low equals 1100 or close equals 1100 | Neither constitutes the required strict breach and recovery |
| A03 | Close outside, return next week | Different two-candle reading. No signal on the first close |
| A04 | Both prior extremes trade in the week, or the opening already lies outside | No directional choice from the eventual close |
| A05 | First reopening bid 1090 after the worked long failure | Reject before attempting a delayed entry, even on immediate recovery |
| A06 | Bid opens safely at 1800 with ten-point spread and original 1900 target | Reject inadequate reward. No assumed entry at the previous close |
| A07 | Normal weekly boundary over a US offset change, then a shortened holiday week | Map the boundary in New York. Exceptional week excluded, no fabricated daily candle |
| A08 | Weekly publication arrives after the following week's first hour | No late action or extension. Preserve the missed reference |

## B · Structure and retracement

| ID | Challenge | Required behavior |
| --- | --- | --- |
| B01 | R 1000, T 2000, Y 1290 and the worked M15 pair | Depth 71%. Both B and B50 can seek K at 1460 |
| B02 | Low 1214, then 1213 in another history | Exact 78.6% passes. Deeper low fails B, while B50 can proceed if otherwise valid |
| B03 | Low 1382 in the sample map | Exact 61.8% qualifies numerically but misses the 1380 boundary. No eligible visit on that bar |
| B04 | K bullish, then another bullish candle precedes S | K no longer qualifies as the specified final bullish candle. No moving K |
| B05 | First penetration of L occurred one M15 bucket earlier | K/L pair is unavailable for that first-return trigger |
| B06 | S wicks through L but closes above it on a proposed purchase | No specified push through L. Preserve as an alternative shape |
| B07 | Later candle wicks above K but closes at it. Next close exceeds it on bar four versus five | Equality insufficient. Fourth close in time, fifth too late |
| B08 | Y revisited after S, including before confirmation, or target exhausted before activation | Reject the uncommitted order and never move protection |

## C · Failure and reversal

| ID | Challenge | Required behavior |
| --- | --- | --- |
| C01 | First-return F closes exactly at the old far edge | No decisive failure |
| C02 | First visit closes within the area. A later H4 candle breaks impulsively | No delayed second choice on this key |
| C03 | F opens beyond the area versus a jump through it from the proper opening side within F | Reject the first. The second can qualify after all evidence is final |
| C04 | Displacement body smaller than 1.5 prior median or 60% of range | Each shortfall rejects. A large wick cannot substitute |
| C05 | Candidate target touched in F, with a farther surviving low | Retire instead of substituting the farther low |
| C06 | Original R 1000, sell 1150, stop 1391 and target 1010 | Only 140 for 241 points of risk. Reject |
| C07 | Separate wider map, original R 500, stop 1391, target 510 | 640 for 241 points. May commit a later retest after all other checks |
| C08 | First retest occurs while F is still forming or after six subsequent H4 buckets | Neither historical touch earns a fill. Only a fresh in-time visit to an effective order can fill |

## D · Five-minute confirmation

| ID | Challenge | Required behavior |
| --- | --- | --- |
| D01 | Aggregate each consecutive group of three M5 candles in the walkthrough | Four M15 records agree on open, high, low, close and boundaries |
| D02 | Contact V itself closes above K | No later break can rescue that setup |
| D03 | First qualifying close has weak body, followed by exceptional displacement | Reject on the first weak close. Do not reselect |
| D04 | Median ten, body 170, range 210, close 1500 with high 1530 | Pass relative size, body share and closing location |
| D05 | Ten prior bodies have median zero, or candidate lacks positive range | Strength undefined or invalid. Pass on the trade |
| D06 | N low equals P high of 1360, then a separate path has N low 1480 | First has no gap. Second has midpoint 1420 only after N is final |
| D07 | Odd gap 1360–1481 and reflected 1519–1640 | Buy rounds to 1420 and sale to 1580. Never round toward a more favorable apparent fill probability |
| D08 | M equals Y on a purchase or N trades below Y | No intact protective reference. Later favorable gap cannot qualify |

## E · Power of Three

| ID | Challenge | Required behavior |
| --- | --- | --- |
| E01 | Monday, a shortened London date or an interrupted 28-candle morning | No eligible day. An unexplained gap is a data failure |
| E02 | Prior range 900–2100. Close 1300, 1700 or 1800 | First two neutral. Last permits buys only |
| E03 | Median prior width 900. Overnight width 450 or 451 | First qualifies, second too wide |
| E04 | At 07:00 the range has not published and the first strict breach occurs | Lost event. No retrospective trigger |
| E05 | Long plan, equal touch of A0, then strict breach with recovery. Alternate bid first reaches A1 | Equality on near side neutral. Far objective already used in alternative |
| E06 | First breach closes outside, or both edges trade on S | Reject. No replacement later in the morning |
| E07 | First later close equals S high. Second exceeds it. Compare a third-bar break | Only the strict second-bar event qualifies if still timely |
| E08 | Confirmation arrives at 10:00, or open exposure reaches 16:00 London | First too late. Second requires protection then scheduled exit before 16:15 |

## X · Execution and account invariants

| ID | Challenge | Required behavior |
| --- | --- | --- |
| X01 | Quote exactly two seconds after evidence, another strictly later | Equality cannot activate or execute. Take the first later eligible quote |
| X02 | Source timestamp precedes readiness despite a later receipt | Quote is too old. Uncertainty straddling the decision blocks certification |
| X03 | Bid reaches a prospective buy limit during processing | Missed before activation. No retroactive fill |
| X04 | Already active B buy at 1460 sees 1460/1470 then 1450/1460 | First chart touch alone does not fill. Second ask does |
| X05 | Price reaches target before a working order trades | Cancel and preserve foregone move without hypothetical profit |
| X06 | Activation spread 15 versus 16 points | First eligible. Second consumes the attempt. No retry after narrowing |
| X07 | Spread widens after activation as a committed limit crosses | Model the fill and apply protection. No retrospective veto |
| X08 | Positive d, g exactly twice d, then one point less | Pass equality. Reject shortfall with no farther target |
| X09 | Compare all listed entries on both sides under both cost profiles | Reconcile all 20 [cash rows](EXECUTION.md), including adverse market slip before sizing |
| X10 | C sale effective stop 1391. Bid remains 1378 while ask moves to 1391 | Cover at 1393 base. Trading spread limits never suppress protection |
| X11 | Already active B and D buys both jump to 1200/1210 | Apply immediate stop at 1198 after each separate fill. Losses 34.97 and 38.93 USD |
| X12 | Held A long gaps beyond target at 1900 | Fill at 1900. No artificial equity peak from a later higher bid |
| X13 | B base purchase crosses Wednesday charge and then stops normally | Debit 1.17 once. Total loss USD 24.57 |
| X14 | Daily reference 10000. Current equity 9906, 9901 or 9900 at USD 180 per lot | Cap 0.03, reject below minimum, then latch pause respectively |
| X15 | Floating loss latches pause before recovery. Restart crosses midnight | Keep active protection. Recovery cannot unlock. Process each financing date and day reset once |
| X16 | Free margin permits fewer steps than price-risk sizing | Reduce to largest affordable legal size or reject, never round up |
| X17 | Simultaneous origins and release of an earlier order on the same quote | Apply deterministic priority if free. Block slot reuse on release and never promote a rejected runner-up |
| X18 | Crash at reservation, activation, fill, charge, cutoff and exit. Repeat with conflicting event identity | Exact replay matches uninterrupted ledger. Conflict prevents new exposure and requires reconciliation |

## V · Evidence and analysis

| ID | Challenge | Required behavior |
| --- | --- | --- |
| V01 | Replace all future observations at successive cutoffs | Every earlier published reference, decision, charge and fill is unchanged |
| V02 | Same candle extremes, target reached before stop versus after | Distinct ordered results. Mark OHLC-only history unresolved |
| V03 | London and New York on mismatched daylight-saving weekends | Preserve both local schedules and correct UTC conversions independently |
| V04 | Attempt to preload a protected interval or carry a funded position into validation | Reject access or partition plan. Require eligible earlier history and an independent start |
| V05 | Raw B signal lacks B50, or B fills while B50 already has a position | First is a logical error. Second is possible with separate account histories |
| V06 | Reconcile the [E and E0 example](BENCHMARKS.md) | Five keys. E earns three, E0 earns five. Difference is minus two despite E's higher win fraction |
| V07 | Same move labelled A, B, D and E | Keep event and position links. Never add confirmations as independent cash or observations |
| V08 | No trades, unobserved prices, open liabilities or no loss denominator | Distinguish each case. Do not replace missing history with zero or a missing ratio with a favorable number |
| V09 | Twelve slots with one unavailable paired comparison | Retain the missing slot as untestable. Never reduce the correction family or import development results |
| V10 | Final settlement coincides with protection or has no valid quote | Settle protection first. Missing closing evidence invalidates the result without borrowing the next period |

Separately, any eventual demo order path needs actual-type checks on connection and immediately before each submission, including switches to real, contest and unknown accounts, default-off behavior and reconciliation after rejection, partial or unknown fills. The catalogue does not authorize execution.
