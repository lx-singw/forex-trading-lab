# How to compare ComLucro with the lab's existing strategies

[Research index](README.md) · Repository review at `a490dc8`, 21 December 2026

**Proposed first comparison** — Run A, B and C alongside the nine existing
hourly strategies, the two hourly voting rules and cash on one qualified
EURUSD quote history. Use C00 to answer whether the extra rules improve on
the lab's original trading signal. Cash answers a different question. Did
trading add value after costs? Outperforming a losing control can still
leave the account worse off than staying flat.

This is a study design. No strategy was executed for this review. The
inventory below uses tracked rules and earlier reports. The repository has
no admitted market comparison ready to accept these new candidates.

## Comparison matrix

| Group | Distinct rows | Role in the proposed study |
| --- | ---: | --- |
| ComLucro A, B, C | 3 | Separate candidate accounts. Preserve each rule's distinct signal, order and exit logic. |
| C00 and CASH | 2 | Main references. Use the tick version of the baseline signal and a zero-interest, no-trade account. |
| C01, C02, C03, C04 | 4 | Slower trend, breakout, mean reversion and fixed switching rule. |
| C05, C06, C07, C08 | 4 | Filtered breakouts and their one-time stop adjustments. |
| UNANIMOUS and AGREE2 | 2 | Existing votes on the common cost profile. Mark both as adaptations of study 115. |
| **Total** | **15** | **15 × 2 cost profiles × 2 chronological partitions = 60 planned EURUSD cells.** |

Each cell gets its own fresh simulated USD 10,000. Include CASH once per
cost and partition for reconciliation. The four cash cells are mechanically
identical given valid input. The 60 cells share data and decisions. They do
not provide 60 independent replications. Retain every cell in the report,
including failures, unavailable inputs and valid zero-trade accounts.

Compare each candidate to each reference over the same funded calendar.
Publish the full set of differences together. A later choice of the best
historical opponent, cost profile or subperiod would change the question.
No common entry date or trade count is required. Aligning on trades taken
by both sides would exclude waiting, abstentions and missed limit orders.

## What each hourly rule does

All nine C-series rules use **completed EURUSD H1 bid bars**. The original
[baseline](../BASELINE.md) and [signal code](../../src/forex_demo_lab/model.py)
identify C00. The [first five declarations](../../config/research-candidates-008.json)
preserve the design at the time of writing. The later
[implemented decisions](../../src/forex_demo_lab/strategies.py) and
[common warmup](../../src/forex_demo_lab/research_simulation.py) establish
what actually ran, despite the early file's specification-only label.

| ID | Decision on the latest fully observed hour | What it helps test |
| --- | --- | --- |
| C00 | Buy when SMA20 minus SMA50 crosses from zero or below to positive. Sell on the opposite cross. Requires 51 closes for the signal. | Simple direction changes without pullback zones. |
| C01 | Same crossing test with SMA50 and SMA200. Requires 201 closes. | Whether slower turnover changes the comparison. |
| C02 | Buy when the close first exceeds the highest high of the preceding 20 bars. The preceding close must have been at or below its own preceding 20-bar high. Mirror below prior lows for a sale. | Entry at the first breakout without a retest. |
| C03 | Calculate each close's z-score from its own trailing 20 closes including itself, using population standard deviation. Buy on return from below −2 to at least −2. Sell on return from above +2 to at most +2. Abstain on zero deviation. | Reversal without a larger-timeframe filter. |
| C04 | Divide the absolute change from 20 observed bars ago by the sum of the 20 absolute close-to-close changes. Use C02 at or above 0.35, C03 at or below 0.20. Otherwise abstain, including zero path length. | Whether a simple trend/range filter suffices. |
| C05 | Keep only C04's breakout branch at efficiency at least 0.35. | Breakout with a directional-movement filter. |
| C06 | Take C02 only when the sign of SMA50 minus SMA200 agrees with the breakout direction. Equality abstains. Both averages include the signal bar. | A simpler direction filter with a faster trigger. |
| C07 | C05 with the single cost-aware stop adjustment below. | Exit sensitivity conditional on C05's signal rule. |
| C08 | C06 with the same adjustment. | Exit sensitivity conditional on C06's signal rule. |

[Study 028](../../src/forex_demo_lab/strategy_experiment_028.py) defines
C05 and C06. [Study 030](../../src/forex_demo_lab/exit_experiment_030.py)
maps C07 to C05 and C08 to C06. For these two variations, initial dollar R
is the original fill-to-stop distance times filled base units. After each
quote's fills, check a surviving position's executable liquidation value
including exit slippage, both commission halves and accrued financing.
At the first value at least +0.5R, tighten the stop once to estimate zero
net using those costs. Only a subsequent sequence can fill the new stop.
Future financing and gaps can still produce losses. The original target
stays fixed. Earlier exits can change capital and free a slot for a new
trade. See the [exact event order](../EXIT-EXPERIMENT-030-PROTOCOL.md).

[The 115 voting rule](../../src/forex_demo_lab/strategy_combination_115.py)
takes fresh votes from C00, C05 and C06 on the same completed history.
UNANIMOUS requires three matching nonzero votes. AGREE2 requires at least
two with no opposing vote. For example, buy, buy, abstain passes AGREE2.
Buy, buy, sell fails both. Use the largest supporting stop distance and
apply the account budget once. No votes change an existing position.
The [114 adapter](../STRATEGY-ADAPTER-114-PROTOCOL.md) runs existing
members individually. [Stress study 116](../COMBINATION-STRESS-116-RESULTS.md)
tests the combinations on invented inputs. Neither adds a new signal.

### Native hourly execution

- The comparison waits for 201 completed observed H1 bars for **all**
  hourly controls. Only the first quote of a new hour immediately following
  the last observed hour can initiate a trade. A gap suppresses that entry.
  A position held entering the hour blocks re-entry on the same opening
  even if it exits there. Opposite signals leave its levels unchanged.
- Initial stop distance is twice the simple mean of the last 14 true
  ranges including prior-close gaps. Initial target is twice that stop
  distance from the actual simulated entry. All C-series positions exit
  in full. Only C07 and C08 can move the stop.
- [Tick execution](../../src/forex_demo_lab/tick_simulation.py) uses ask for
  long entries and bid for shorts, with adverse market slippage. Long exits
  use bid, short exits ask. A crossed stop takes the observed side with
  adverse slippage. The target fills at its limit without gap improvement.
  [Sizing and cash](../../src/forex_demo_lab/simulation.py) use a single
  position and the previous observed equity as the next day's anchor.
  The 1% loss pause blocks new entries and leaves protection active.
- For a trigger quote, use the [019B equity correction](../../src/forex_demo_lab/execution_metrics.py)
  to reflect the modeled fill and exit fee. Quoting an open long well
  beyond its filled target would invent an equity peak and inflate the
  subsequent drawdown. Historical 008 drawdowns predate that correction.

## Where a matched replay would differ from historical runs

The original tick engine takes a sequence, one time label and bid/ask. It
does not model a separate receipt time, scheduled publication delay,
resting entry orders or partial exits. Simply running that engine against
a second engine with stricter information timing could reward whichever
received an earlier price. A defensible comparison needs these checks.

1. **Preserve signal inputs.** Derive the H1 bid candles from the common
   ordered quotes using the declared clock. Preserve native bid signals
   even where a different strategy uses per-quote midpoints. Change a
   future suffix and check the full earlier decision stream is identical.
2. **Apply one [information clock](EXECUTION.md).** A newly published bar cannot cause a
   fill on an earlier quote. Keep one H1 attempt in the next contiguous
   hour. For an adapted hourly account use the first causally available
   executable observation after publication and the common decision delay.
   Record the native opening, publication, attempted quote and any lost
   opportunities. A failed spread or risk test consumes that attempt.
   Never wait for a cheaper second quote. If timing differs from native
   execution, label the row as an adaptation, even for C00.
   In this proposal every active control is adapted. In addition to timing,
   the remaining daily risk room can reduce size. The common open-position
   liquidation mark also estimates exit slippage and unpaid closing fees
   before a trigger. The native 019B open mark omits those prospective
   charges. These choices can affect drawdown and the time of a pause.
   Keep those differences separate from signal parity.
3. **Fix shared account rules.** Use identical partitions, time of final
   liquidation, costs, day boundaries, risk ceiling and margin assumptions.
   Enforce the [common warmup](RULES.md#information-available-at-a-decision)
   and any additional history needed to reproduce a control's state.
   Start funding together, with flat accounts and no pending orders. Save
   all reservation, admission, financing, fill, cancellation and exit events.
   Keep ComLucro limit entries and partial exits distinct from hourly market
   entries and full exits. A difference measures the whole strategy.
4. **Prove the mapping before prices.** With invented quotes, match original
   decisions, distances, fill sides, lot floors, commissions, rollover,
   protection events, drawdown, pauses and restart results on cases where
   the policies coincide. Separately exercise expected differences with
   a late first quote, same-time sequences, a skipped hour, a spread jump,
   a gapped stop, target overshoot and an interrupted partial exit. An
   unexplained mismatch blocks that comparison. Preserve the old engines.
5. **Report availability consistently.** An unusable common interval
   invalidates the partition comparison. A candidate-specific adapter
   limitation makes that row and its pairwise comparisons unavailable.
   Keep valid rows visible. Zero trades on complete observations is distinct
   from missing evidence. Do not insert zero returns for unavailable cells.

### The cost labels hide material differences

| Reference | Leverage | Spread | Commission per round-turn lot | Adverse slippage per market or stop fill | Daily long / short per lot |
| --- | --- | --- | ---: | ---: | ---: |
| [001 OHLC experiment](../EXPERIMENT-001-RESULTS.md) | 30:1 | Fixed 1.2 pips | USD 7 | 0.2 pip | −3 / −1.50 USD |
| [003 base](../../config/tick-pilot-003.json) | 10:1 | Observed pair | USD 7 | 0.2 pip | −3 / −1.50 USD |
| [003 adverse](../../config/tick-pilot-003-adverse.json) | 10:1 | Observed pair | USD 10 | 0.5 pip | −6 / −3 USD |
| [113 base](../../src/forex_demo_lab/shadow_engine_113.py) | 30:1 | Observed pair | USD 7 | 0.2 pip | −3 / −1.50 USD |
| [113 adverse, also used by 117](../../config/research-candidates-117.json) | 30:1 | At least 1.2 pips | USD 10 | 0.5 pip | −4.50 / −2.25 USD |

Use the two **003** scenarios for the proposed common sensitivity study.
Both use USD accounting, 100,000 base units per lot, 0.01 minimum and
step, one lot maximum, 1.5-pip entry-spread ceiling, 0.25% planned risk
ceiling and a 1% daily entry pause. The modeled UTC rollover triples
Wednesday and skips weekend days. Preserve bid/ask costs in fills once.
The voting accounts inherit 113 in their native [115 protocol](../STRATEGY-COMBINATION-115-PROTOCOL.md).
Moving them to 003 can change entry eligibility and lot size. Record both
the source rule and applied account version. A historical fee schedule
requires its own evidence. An empty commission response in [129](../EVIDENCE-SUMMARY-129-RESULTS.md)
does not justify zero fees.

## Other lab families and what a fair extension requires

The first matrix covers all implemented C-series and hourly voting rules
found in the reviewed revision. A separate extension can compare the
following ten additional strategies when their inputs and execution
semantics are compatible. Register any extension before viewing the common
validation period. If that period has been inspected, use a fresh period
for any subsequent claim of independent validation.

| Existing strategy | Distinguishing rules | Comparison requirement |
| --- | --- | --- |
| T12_D, MR20_D, MIX50_D | Direction from a 252-session spot-price change, 20-session ±2 z-score re-entry, or their equal-weight signed vote. MIX50_D uses the absolute score as risk multiplier. | [117 rules](../../config/research-candidates-117.json) and [123 package](../ENGINE-READINESS-123-RESULTS.md) need 253 completed venue midpoint sessions. Retain a single session opportunity and 2 × daily simple ATR14 stop with 2R target. The package accepts invented paths. |
| EWPB_D124 | Daily swing impulse of at least 1%, 38.2–61.8% correction, subsequent close through the earlier extreme within ten trading bars, with trend confirmation. | Preserve [delayed pivot confirmation](../ELLIOTT-WAVES-124-PROTOCOL.md), [structural stop and sizing](../ELLIOTT-EXECUTION-125-PROTOCOL.md). [126](../ELLIOTT-COMPARISON-126-PROTOCOL.md) compares this rule with the three daily rules and cash on invented quotes. Its Fibonacci band serves a different purpose than ComLucro B's limit. |
| EW_FULL_V1 | D1 and H4 context with H1 prospective wave 3 or 5 triggers, pivot radii 2/4/8, structural stop, 2R target and 72-hour exit. | [Full policy](../ELLIOTT-EXPANSION-144-PLAN.md) needs 253 completed bars per frame and active-pattern history. [Session decisions](../ELLIOTT-SESSION-STRATEGY-147-RESULTS.md), [execution](../ELLIOTT-SESSION-PAPER-148-RESULTS.md) and [comparison](../ELLIOTT-SESSION-COMPARISON-149-RESULTS.md) exercise invented inputs. The legacy control bridge cannot preserve every shifted or partial session. Keep incompatible cells unavailable. |
| TRL_BRK3_E1, TRL_BRK2_E1, TRL_BNC_E1, TRL_BRK3_E1_D1, TRL_FXR_M | H4 breaks with at least three or exactly two touches, bounce with at least two prior contacts, BRK3 with D1 context, and a filtered break with projected stop and fixed support/resistance target. E1 tightens a protective line and schedules an exit after a close beyond it. | The [Tori protocol](../trendline/PROTOCOL.md) retains its separate seven-row study including T12_D and cash. It requires 390 H4 bars for the angle test and ordered Level Q quotes for execution research. Level B candle counts cannot substitute for measured returns. |

The [230 delayed H1 opening](../trendline/RESULTS-230.md) is a development
timing trial. The disabled `TRL_BRK3_DLY` waits for safety geometry.
Keep both outside the five initial Tori strategies. The paired Tori exit
analysis is a counterfactual comparison on common entries. It can contain
overlapping holds and cannot serve as a single-position portfolio control.

The [Dhesi playbook](../DHESI-TRADES-PLAYBOOK.md) studies discretionary
futures and options rules. Similar vocabulary about sweeps and gaps
supplies no EURUSD implementation. The [AI milestone](../PLAN.md#4-ai-comparison)
and [carry, currency ranking and fundamental value hypotheses](../STRATEGY-EVIDENCE-117-REVIEW.md)
also lack comparable implemented strategies in this revision. The MT5
baseline observer mirrors signal logic and supplies no separate account.

## What the previous evidence actually tells us

| Earlier evidence | Finding and consequence |
| --- | --- |
| [001](../EXPERIMENT-001-RESULTS.md) and [tick audit](../TICK-AUDIT-RESULTS.md) | The original mixed OHLC result failed subsequent data checks. Consumed 2025 cannot be recovered by changing the candidate, feed or scoring unit. |
| [008](../COMPARISON-008-RESULTS.md) | Of 30 partial January, April and July 2024 scenarios, 12 gained and 18 lost. C01 had only three trades per cost profile. Every rule lost in at least one window. These independently funded windows cannot be compounded as a year. |
| [028](../STRATEGY-EXPERIMENT-028-RESULTS.md) and [091 review](../RESEARCH-091-RESULTS.md) | Both filtered breakouts lost in April. Each of the eight positive challenger cells turned negative without its largest winner. Report how much the result depends on that trade. |
| [030](../EXIT-EXPERIMENT-030-RESULTS.md) | Protection improved five of twelve matched cells and worsened seven. Of 45 protected exits, 24 still lost money. An exit near entry can lose after costs and gaps. |
| [020](../WALK-FORWARD-020-RESULTS.md) and [093](../CHALLENGER-CHRONOLOGY-093-RESULTS.md) | Runner 020 covers C00–C04 with corrected marks. Runner 093 tests C00 and C05–C08 on invented inputs. Neither implements this 15-row comparison. Cash choices on synthetic paths say nothing about observed market returns. |

The [009 selector](../../src/forex_demo_lab/selection.py) requires its exact
ten training results per fold. It checks two profitable years, at least
60 trades with 20 per year, five positive quarters, profit factor at least
1.10 and drawdown at most 10% under both costs. It ranks by worst adverse
annual return or falls back to cash. Its folds train on 2020–2021 and
2021–2022 and test 2022 and 2023 respectively. Keep those rules and trial
budgets intact. This proposed study compares fixed strategies without
inserting extra candidates into that selector.

## Data feasibility before any comparison

- **Older history.** [Sprint 242](../trendline/RESULTS-242.md) documents
  October 2018 EURUSD exposure that spoiled the proposed 2018–2019 holdout.
  The [2020–2023 review](../RESEARCH-091-RESULTS.md) records unresolved
  timing and coverage. The [EV review](../trendline/RESULTS-231.md) found
  eight missing M5 slots within published H1 hours in 2022 despite complete
  ordinary hourly coverage that year. H1 agreement cannot validate C's M5
  signals or the sequence of limit, stop and partial fills.
- **Recent history.** Keep 2024 as seen development only, 2025 excluded,
  October 2026 quarantined and November–December 2026 reserved untouched.
  Include warmup in exclusion checks. An immediate January 2027 evaluation
  using late 2026 warmup would violate those boundaries. Sprint 242's
  later forward proposals only demonstrate date arithmetic for Tori.
  They assign no dates to ComLucro.
- **Source and clock.** Require dated use scope, synchronized ordered bid/ask,
  session calendar including closures and short bars, coverage by timeframe,
  reliable availability order and cost evidence appropriate to the claim.
  [Paired polling](../PAIRED-REPLAY-133-RESULTS.md) is sparse and the
  [collector clock review](../trendline/RESULTS-246.md) found discontinuities.
  Neither establishes a continuous executable quote history.
- **Other pairs.** The [current account model](../../src/forex_demo_lab/model.py)
  explicitly accepts EURUSD/USD only. GBPUSD, USDJPY and GBPJPY each need
  their own dated instrument contract, precision, pip, fees, margin,
  financing, calendar, conversion and coverage checks. JPY profits and
  losses require contemporaneous executable conversion to USD on the
  correct side. Freeze additional trials separately. Never translate a
  EURUSD figure into another pair by scaling pip values alone.

The practical next evidence is a verified common quote interval with
eligible prior history and a separate, genuinely unseen later interval.
Until those exist, the matched market performance of A, B and C versus
every row above remains unknown.
