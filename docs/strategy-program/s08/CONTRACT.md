# S08 simulated execution and settlement

[Sprint receipt](README.md) · [Event priority](../s02/PRIORITY.md) · [S05 inputs](../s05/CONTRACT.md) · [S06 chart](../s06/CONTRACT.md) · [S07 funding](../s07/CONTRACT.md) · [Variant map](coverage.csv)

## Scope and inputs

[Simulator](../../../src/forex_demo_lab/program23/simulation.py) couples one synthetic EURUSD chart with one independently funded USD book for a single policy and cost profile. Its only price input is an ordered S05 quote. A watermark can release completed bars. An exact clock can advance deadlines without supplying a price. Every admitted event reaches the chart and the book. Each has its own S05 cursor. Their accepted event identities and contents must match even though the chart also tracks closure deadlines.

The caller supplies admitted setup facts and the engine selects the execution postings. No entry price for a market attempt, lot size, fill instruction, protective fill, realized P&L or exit outcome can be passed to the simulator. The package accepts invented in-memory evidence. It has no terminal, live or contest account interface, external data loader or order submission path. The [S05 run modes](../s05/CONTRACT.md) are unchanged.

### Reproduce a gap through a buy limit and its stop

Run with `PYTHONPATH=src` from the repository root. The artificial session covers one full M5 interval. The proof and terminal check finish the example without generating any price.

```python
from datetime import date
from fractions import Fraction as F
from forex_demo_lab.program23 import Clock, Quote, Watermark
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.simulation import Partition, Signal, Simulator

sim = Simulator("JEA-A", "base",
                sessions=(Session(date(1970, 1, 1), 0, 300000),),
                frames=("M5",), known_ms=-1,
                partition=Partition(240000, 250000, 300000))
signal = Signal(1, "buy", anchor=110980, target=111600,
                limit=111080, expires_ms=200000)
sim.push(Clock(seq=1, order=1, receipt_ms=0), signals=(signal,))
sim.push(Quote(seq=1, order=2, source_ms=2001, receipt_ms=2001,
               bid=111280, ask=111290))
assert sim.state.reserved == 22 and sim.state.cash == 10000
gap = sim.push(Quote(seq=2, order=3, source_ms=3000, receipt_ms=3000,
                     bid=110900, ask=110915))
assert gap.actions == ("entry", "protect", "stop")
assert [(f.price, f.steps) for f in gap.fills] == [(111080, 22), (110898, 22)]
assert gap.update.protected == 110979 and sim.state.cash == F("9958.42")
sim.push(Watermark(seq=3, order=4, until_ms=300000, receipt_ms=300000))
sim.require_complete()
```

At 0.22 lot the ordinary stop estimate was USD 24.20. The committed buy at 111080 and the first available bid of 110900 led to 182 points of loss per lot after exit slippage. Gross loss was USD 40.04. The USD 1.54 round-trip fee brought the loss to USD 41.58. The stop did not guarantee the planned loss.

## Inputs at publication

A [Signal](../../../src/forex_demo_lab/program23/intents.py) is an upstream decision candidate. Supply it in the tuple `signals` on the event that establishes the last prerequisite.

| Field | Meaning |
| --- | --- |
| `origin` | Stable positive local integer. Each origin is consumed once. Its decimal string supplies the final lexical tie break. |
| `side`, `anchor`, `target`, `limit` | Buy or sell, raw adverse anchor Y or U, raw target T and optional raw passive edge X. All levels are absolute integer EURUSD bid points. A fixed-2R hourly control supplies a rounded distance as anchor and zero as a target placeholder. |
| `expires_ms` | Original exclusive deadline. [Deadline helpers](../../../src/forex_demo_lab/program23/cutoffs.py) derive policy-specific bounds from confirmed bars or IE and ICT trigger times. Apply the earliest relevant bound. The simulator separately enforces closure, local liquidation and partition cutoffs. |
| `parent_ms`, `center_ms` | Earlier supported parent publication and center or origin time. Omitted values default to the current publication and its parent time, respectively. Future references fail. |
| `line` | Optional IE bid condition. Long A, B and S must stay below L. Long C may equal Z. Reverse the inequalities for a sale. |
| `frame`, `watch_ms` | A supplied frame requires an actual bar of that frame in this publication. The latest such end begins the retrospective price check. Provide an earlier watch instant for an earlier dependency. With neither field, the signal is an injected state with prior evidence already established. |

The caller declares sessions, grid selection, calendar knowledge, coverage and any tighter deposit ceiling. A missing required interval must be reported with `covered=False`. An unsupported gap inside the chart also stops replay. A valid sequence alone cannot establish market coverage.

## Processing order

1. **Validate identity.** The event and complete instruction set must match on redelivery. Exact replay returns `None`. Changed inputs, contradictory order or material timing uncertainty halt the cell. Preserve the last supported evidence.
2. **Expire and advance.** Use the receipt bounds for hard deadlines. An equal-time quote arrives too late for that unfilled order. Use the earlier of branch deadline, no-new-entry cutoff and liquidation start. An interruption expires unfilled work. A normal TM-A weekly publication can establish a fresh waiting decision for the next verified Sunday open. Open positions retain protection and the [UTC risk-day rules](../s07/CONTRACT.md) through scheduled breaks.
3. **Settle prior commitments.** Check held protection and objectives on executable sides. A working limit that trades keeps its size and price, even through a spread shock. Attach protection immediately and test the same quote. Resolve exits before marking surviving quantity. A later invalidation cannot remove the fill.
4. **Check known prices.** Intervening bids can spend the target, miss an unarmed limit or invalidate a known boundary during the wait. An active buy generally waits through a bid-only touch. JeaFx A retains the first continuous visit and retires on an unfilled departure. An additional `price_veto` represents an already known strategy-specific condition.
5. **Dispatch a waiting decision.** The [dispatcher](../../../src/forex_demo_lab/program23/dispatch.py) applies publication invalidations before an old attempt for CL and JEA. IE, TM, ICT and active hourly controls use the earlier information for an already eligible decision. `invalidated=True` represents a publication veto on that delivery. The S04 tie tests inject this condition directly. Real S06 bars require their own watermark. A later watermark cannot be moved ahead of a prior quote.
6. **Admit new origins.** A new signal cannot use its own event to trade. Earlier parent publication wins, followed by earlier IE origin or TM center where applicable and finally lexical identity. Record competing signals and block the losers. Occupancy on arrival blocks every new origin even if that event releases the slot. A preferred origin's failure never promotes a runner-up.

Use the latest supported availability plus 2,000 ms. Both source and receipt must be strictly later. A source exactly at readiness arriving later still cannot act. Only the first eligible quote may attempt activation. Spread, invalid distance, inadequate room, sizing or deposit rejection consumes it. After activation, a later ordered event at the same millisecond can trade. Evidence with a source bound before effective activation cannot establish a subsequent execution. Ambiguity stops the path.

## Price translation and fills

The [price rules](../../../src/forex_demo_lab/program23/prices.py) bind order type, room threshold, exit and priority to the [G0 adaptation ledger](../s02/adaptations.csv). They cover the 23 candidate IDs, seven matched definitions and 11 active hourly controls. CASH never orders. Conditional rows remain unavailable. The strategy chapters still own signal construction, opening qualifications and specialized vetoes.

| Executable level | Buy | Sell |
| --- | --- | --- |
| Market entry | Ask plus slip | Bid less slip |
| Educator limit | X plus activation spread for CL, otherwise X | X |
| Protective trigger | Y or U less one point | Y or U plus one point and frozen spread |
| Final objective | T | T plus frozen spread |
| Passive fill | Ask at or below limit | Bid at or above limit |
| Stop or forced exit | Observed bid less slip | Observed ask plus slip |

The activation spread cap is 15 points. A new limit must be passive. Freeze the converted levels once and check positive distances using the actual entry. Require more than 2R for CL, at least 3R for IE and JEA-D, and at least 2R for the other educator rules. ICT-C also checks the 150-point chart distance. Use the prescribed 2R distance for hourly controls.

CL pays half at precisely 2R and half at the farther objective. A single favorable jump can fill both at their individual caps. The residual retains the original stop. Other policies close the full remaining quantity at their objective. The book independently checks sides, steps, exposure and realized fees. A completed exit cannot produce a mark on the closed quantity.

## Closing and acceptance

Declare `Partition(last_entry_ms, liquidate_ms, end_ms)` before the first event. At the first instant retire unfilled commitments and stop new risk. At the second start forced liquidation. The final instant is exclusive. For ICT use 16:00–16:15 New York. For TM-E and E0 use 16:00–16:15 London. Apply the earlier study restriction. A full stop or target settles first even when the clock eligibility of a survivor would be ambiguous. If the first half exits in the closing window, close the remaining half on that quote with adverse slip.

A forced close requires an executable quote with both supported times inside the window. If the next delivery reaches the exclusive end with exposure outstanding, advance only a scheduled clock to that deadline. Keep the quantity and stop, mark equity unknown and halt. A later quote contributes no price. Passing the end without finality, silently ending the tape, or supplying OHLC instead of ticks cannot certify settlement.

`push` returns the prior account and ticket, original signals, selected and blocked identities, veto inputs and reasons, ordered actions, fills, chart publication, exact posting and resulting ticket. Retain these receipts in order. `require_complete()` seals only a flat, incident-free book with a final chart proof through the declared end. S08 requires this proof inside the partition, allowing an exact endpoint watermark. The small S04 slices test postings and can intentionally end before a whole grid has been proven. No slice establishes admission to a historical partition.

Durable state, crash interruption inside a delivery, verified recovery and replay equivalence are S09 work. In-memory copies exercise continuity only. No historical backtest, source qualification or strategy acceptance follows from the execution tests.
