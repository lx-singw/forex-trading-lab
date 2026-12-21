# What would waiting for confirmation buy us?

[JeaFx research guide](README.md) · [Chart rules](RULES.md) · [Execution](EXECUTION.md) · [Study design](STUDY.md)

**Proposed comparison, repository revision `0adca6e`.** A trader can wait
for an H4 zone to return, or wait longer for the smaller chart to turn
and then give a second entry. The second trader may avoid a loss. They
may also miss the best move, enter at a worse price or remain free for
the next setup. A table of winning percentages among filled trades would
miss most of that difference.

This review separates three questions.

1. Does each of the four JeaFx proposals beat cash and the lab's original
   trading signal on the same dates after costs?
2. On **the same H4 opportunities**, how often does B's confirmation
   process avoid A's losses, miss its winners or change the trade?
3. Do the systems make different decisions, or do they mostly hold the
   same side at the same time?

The first question uses paired daily account equity under the
[study protocol](STUDY.md). The second and third are descriptive. Every
number below is a design count, a published lab observation or an
explicitly invented illustration. No JeaFx returns have been calculated.

## One primary panel for EURUSD

| Participants | Rows | What the comparison can show |
| --- | ---: | --- |
| JEA-A and JEA-B | 2 | Direct H4 retest versus waiting for M15 confirmation and a retest of the resulting area |
| JEA-C | 1 | Whether the H1 trend with M10 refinement, sweep, exhaustion and rejection survives intraday costs |
| JEA-D | 1 | Whether weekly and daily context, an H4 turn and an H1 retest justify the waiting time |
| CASH and C00 | 2 | Return over staying flat and return over a simple tradable rule |
| C01 through C08 | 8 | Slower signals, breakout and reversion, filters and stop management |
| UNANIMOUS and AGREE2 | 2 | Whether simpler combinations of existing signals offer similar selectivity |
| **Total** | **16** | **16 × two cost profiles × two chronological partitions = 64 cells** |

Fund each row separately with USD 10,000 at the start of each partition.
Cash earns zero interest and has no trades, fees or financing. Include
cash in the common data checks. A missing interval cannot turn into a
usable comparison just because one row always stays flat.

For each partition and cost, show all **48** JeaFx-to-control differences
and **six** JeaFx-to-JeaFx differences, with the minuend named. Report
the four new rows in A, B, C, D order. Calculate differences from the
same account histories, without re-running the accounts per opponent.
The [study's primary claims](STUDY.md) have their own prespecified scope.
Secondary comparisons do not give another chance to pass a failed screen.

## A and B need one opportunity ledger

Start a record when the shared H4 rules first identify the eligible
direction and base. Use the [chart rules](RULES.md) to bind its identity,
including feed, pair, partition, direction, source bars and publication
event. Keep the source identity separate from profile and account state.
Two nearby levels do not automatically identify the same base. A restart,
repeated observation or later retest must never create another copy.

Take the common record **before** consulting either account's position,
loss pause, spread at activation, or subsequent M15 outcome. If the chart
rules retire the base first, keep the reason. A zone that never gets
revisited belongs in the original population. Track first visits as a
second, narrower denominator under the common chart definition. Never
condition that subset on whether either order filled.

| Stage | Fields to preserve separately for A and B |
| --- | --- |
| Formation | Base ID, direction, original range, eligibility time, deadline, supersession or invalidation |
| Visit | First valid contact and its quote identity, skipped-through zone, no return, or end-of-partition cutoff |
| Decision | First instant the branch could know its signal, missing confirmation, failed retest, rejection rule and any unavailable input |
| Admission | Slot already occupied, daily pause, spread, risk or margin rejection, executable activation time, price, size and reservation |
| Execution | Touch side, first fill, missed price, cancellation, expiry, release time and each exit with quantity |
| Settlement | Initial risk, gross price result, fees, financing, net USD, final close reason and time |

Keep common chart observations even while an account is occupied. Separate
what the chart showed from what the account could accept. A consumed
opportunity cannot come back when the slot frees up. Record a blocked
attempt once, with its actual reason. Do not invent a hypothetical fill
for the blocked branch. If a later chart observation was never required
or evaluated, label it accordingly.

For each valid base assign each branch its realized net result including
all exits. Assign zero for a known no-trade outcome. Keep missing evidence
and unresolved positions visible as unavailable. If the study's common
coverage fails, withhold the comparison. Do not make a complete-looking
sample by deleting unmatched records. For a complete partition the sum
of branch contributions must reconcile to that account's change in equity
after settlement. Report any discrepancy before interpreting the result.

### Why both denominators matter

Consider four **invented** common H4 bases, with no overlapping holds.
Numbers are illustrative net USD, independent of any strategy forecast.

| Base | A | B | B minus A | What changed |
| --- | ---: | ---: | ---: | --- |
| 1 | −20 | 0 | +20 | B never confirmed |
| 2 | +50 | 0 | −50 | B confirmed but never got the later retest |
| 3 | +10 | +20 | +10 | Both filled with different trade geometry |
| 4 | 0 | 0 | 0 | No visit before expiry |
| **Total** | **+40** | **+20** | **−20** | Four original opportunities |

B averaged USD 20 per fill versus A's USD 13.33. Per original base B made
USD 5 and A made USD 10. The one cleaner-looking filled trade earned less
for the account. Restricting the comparison to base 3 would reverse the
conclusion again. In a real replay, earlier outcomes also change future
size and availability.

Publish counts and net differences for **both filled, A only, B only,
neither**. For one-sided fills split winners, losses and flat outcomes
by why the other branch missed. Include B-only fills even if A appears
to have the easier entry. A may already be occupied or paused. For both
filled, compare time to entry, signed price improvement, stop distance,
spread as a fraction of that distance and net USD. For a long, improvement
is A's fill minus B's fill. Reverse the sign for a short. Averages on
shared fills describe selected trades. They cannot establish how B would
have performed on every base with A's exit or size.

## What the existing hourly controls actually trade

The [baseline](../BASELINE.md) uses EURUSD H1 bid candles. The
[first five signal implementations](../../src/forex_demo_lab/strategies.py),
[028 filters](../../src/forex_demo_lab/strategy_experiment_028.py),
[030 exit logic](../../src/forex_demo_lab/exit_experiment_030.py) and
[115 voting rules](../../src/forex_demo_lab/strategy_combination_115.py)
define the control identities. Preserve these distinctions.

| Control | Frozen decision | Most useful JeaFx comparison |
| --- | --- | --- |
| C00 | SMA20 crosses SMA50. The prior spread between averages may be zero, the new one must have a strict sign. | Can the full plan beat the original directional change rule? |
| C01 | Same event on SMA50 and SMA200. | How does D fare against a slower directional signal? |
| C02 | First close strictly above the prior 20 highs or below the prior 20 lows. Test the previous close against its own prior window. | What happens when price breaks away and never retests A's zone? |
| C03 | A 20-close population z-score returns from below −2 to at least −2, or above +2 to at most +2. A zero deviation gives no signal. | Does C improve on a mechanical return from an extreme? |
| C04 | Absolute 20-bar net movement divided by summed absolute close changes. Use C02 at ≥0.35, C03 at ≤0.20, abstain in between or with zero path length. | How does a fixed trend/range switch behave in the same periods? |
| C05 | C04's high-efficiency breakout branch alone. | Compare abstention and exposure during weak directional movement. |
| C06 | C02 with matching sign of SMA50 minus SMA200. A tie abstains. | Does using several timeframes improve on a simple direction filter? |
| C07 and C08 | C05 and C06 respectively with one prospective stop change after executable net profit reaches 0.5 initial gross R. | Are differing returns concentrated in how winners give back gains? |
| UNANIMOUS and AGREE2 | C00, C05 and C06 must all agree, or at least two must agree with no opposition, respectively. Use one position with the largest supporting stop distance. | Does confirmation help more than requiring existing signals to agree? |

Use at least 201 completed observed H1 bars for every hourly rule. Each
signal uses prior completed bars, with a single opportunity in the next
contiguous hour. The initial stop is twice the simple mean of 14 true
ranges and the full target is twice that stop distance. A held position
blocks another entry. C07/C08 estimate a zero-net stop from costs at
arming, after processing the current quote's fills. Only a later sequence
can use the adjustment. Later financing and gaps can still create losses.

Several controls share a signal. C05 and C06 may both vote for the same
C02 breakout. C07 and C08 change trade duration even though the underlying
signals come from their parents. A three-vote agreement therefore does
not constitute three independent observations.

## How the comparison changes native execution

Apply the shared [execution contract](EXECUTION.md) to every active row.
Write the original signal ID and the version of the adapted comparison
beside each result. Preserve prior code, configurations and reports.

| Issue | Treatment in the new comparison |
| --- | --- |
| Information time | The [native tick path](../../src/forex_demo_lab/tick_simulation.py) can enter on the opening quote. Require completed publication, the shared processing lag and a new eligible quote. A late H1 decision cannot migrate into a later hour. Spread or risk rejection consumes the attempt. |
| Account marks | [019B](../../src/forex_demo_lab/execution_metrics.py) corrects exit overshoot on triggered quantities. Apply the proposed liquidation mark to remaining exposure too, including hypothetical exit slippage and unpaid exit fees. Keep these estimates out of booked cash until execution. |
| Risk and capacity | Cap planned loss at the smaller of 0.25% of executable equity and remaining room to the 1% daily pause. Native sizing can differ. Preserve one slot for either pending risk or an open trade and no re-entry on release. Report size reductions and blocked opportunities. |
| Costs | Use the [003 base](../../config/tick-pilot-003.json) and [003 adverse](../../config/tick-pilot-003-adverse.json) assumptions, 10:1 leverage and observed bid/ask. Native [115](../STRATEGY-COMBINATION-115-PROTOCOL.md) inherits [113](../../src/forex_demo_lab/shadow_engine_113.py), with 30:1 leverage, an adverse 1.2-pip spread floor and different financing. Recompute eligibility and quantity on the declared profile. |
| Boundaries | Share the funding start after everyone's warmup, no-new-entry cutoff, in-partition liquidation window and end. Reset accounts between partitions. Calendar and quote failures apply even to a row with no signals. |

Before using prices, replay invented cases against each original control.
Require identical decisions on identical inputs. Where policies coincide,
reconcile order, size, fills, costs, net and drawdown. Where policies
differ, trace the first cause, such as a worse later ask, a smaller risk
budget or an earlier loss pause. A difference in the first fill can alter
the rest of the account path. A final balance match alone cannot verify
the adaptation.

## Agreement across different clocks

Reserve exact opportunity pairing for A and B. C, D and the hourly rules
can act on different events. Matching each fill to the nearest convenient
trade creates discretionary pairs and can count the same trade repeatedly.
Describe the same histories in three ways.

- **At signal time**, for each JeaFx decision record the other strategy's
  last known state immediately before it. Distinguish long, short, pending
  by side, flat and unavailable. Flag any loss pause separately because
  a paused account can still hold a position. Also flag a new
  signal from the same publication batch. Never read the eventual close
  of an H1 bar containing an M10 event. Repeat with the roles reversed.
- **While holding**, divide scheduled open time at every position change
  across the two accounts. Count elapsed seconds both long, both short,
  opposite, first only, second only and both flat. Pending limits are
  reservations without market exposure. For directional agreement divide
  same-side time by time both held. Also divide jointly held time by time
  either held. A missing denominator gives an undefined ratio. Disclose
  closure exposure and reopening losses separately.
- **By trading day**, compare paired net equity changes, retaining flat
  days. Cross-tabulate each account's sign (loss, zero or gain) against
  the other's to give nine mutually exclusive counts. Reconcile their
  sum to the common day count. Show contributions on shared loss days and describe
  concentration by period. High common losses can matter even when the
  accounts seldom enter together.

Keep these observations descriptive. Do not turn agreement into a new
filter, hedge or allocation after seeing the validation results.

## Conditional extensions

The following 13 rows would add **52 cells** if they all qualified under
the exact same history, cost and partition definitions. That would give
116 cells. No extension has been run. If the calendars differ, define a
separate panel and rerun the four JeaFx references, C00 and cash on the
matched interval. Recalculate that panel's budget before opening prices.

| Proposed comparator | Why include it and what must stay distinct |
| --- | --- |
| [CL-A](../comlucro/strategies/A.md) and [CL-B](../comlucro/strategies/B.md) | The lab's **unimplemented** ComLucro plans share an H4 gap revisit and later M15 turn. CL-A needs a directional gap and associated block. CL-B needs no such gap and measures a 70.2% retracement. These are mutually exclusive classifications. JeaFx A and B can both act on the same base. |
| [CL-C](../comlucro/strategies/C.md) | A proposed H1 direction, M5 sweep, later break and gap midpoint. Compare with JEA-C on calendar evidence. M5 gaps and M10 exhaustion require distinct observations. Preserve [ComLucro's two exits](../comlucro/EXECUTION.md) and legal half-size rule. |
| [T12_D, MR20_D, MIX50_D](../../config/research-candidates-117.json) | Daily 252-session trend, 20-session re-entry and equal-weight signal mixture. Require 253 eligible venue midpoint sessions. Preserve the mixture's reduced size on a single vote. |
| [EWPB_D124](../ELLIOTT-WAVES-124-PROTOCOL.md) | Daily confirmed swing, at least 1% impulse, 38.2–61.8% correction, then a breakout. Preserve [structural invalidation and sizing](../ELLIOTT-EXECUTION-125-PROTOCOL.md). |
| [EW_FULL_V1](../ELLIOTT-SESSION-COMPARISON-149-RESULTS.md) | D1/H4 context and H1 prospective wave 3 or 5. Require 253 bars per frame and sufficient pattern history. Preserve its 72-hour exit. Verify partial sessions can be represented. |
| [Five Tori profiles](../trendline/PROTOCOL.md) | TRL_BRK3_E1, TRL_BRK2_E1, TRL_BNC_E1, TRL_BRK3_E1_D1 and TRL_FXR_M compare H4 breaks, bounces, daily context and projected protection. Preserve the angle history and Level Q execution evidence. The [247 bar-opening allowance](../trendline/SOURCE-247-PLAN.md) concerns development counts only. |

The [Dhesi playbook](../DHESI-TRADES-PLAYBOOK.md) also combines sweeps,
larger zones and smaller-chart confirmation. Its Nasdaq futures inversion,
cross-index checks and discretionary exits have no frozen EURUSD account
in this repository. Carry, fundamental value and the [AI milestone](../PLAN.md#4-ai-comparison)
likewise supply no additional executable control.

## Protect the comparison from prior results

[008](../COMPARISON-008-RESULTS.md) found losses in at least one reused
window for every candidate. [028](../STRATEGY-EXPERIMENT-028-RESULTS.md)
reports eight positive challenger cells out of twelve, but the
[concentration review](../RESEARCH-091-RESULTS.md) found each depended on
its largest winner. [030](../EXIT-EXPERIMENT-030-RESULTS.md) improved five
matched cases and worsened seven. These observations motivate retaining
losses, misses and concentration diagnostics. They supply no ranking for
the new accounts.

The [020 runner](../WALK-FORWARD-020-RESULTS.md) and
[093 challenger study](../CHALLENGER-CHRONOLOGY-093-RESULTS.md) retain
their original five-candidate lists. The [ComLucro proposal](../comlucro/STUDY.md)
retains its own 60-cell primary plan. Register JeaFx separately. If two
studies will share a future validation period, freeze both and their
joint claim scope before either sees results. Otherwise record the
exposure and seek fresh evidence. Reusing the same tape or changing
strategy labels cannot create independent confirmation.
