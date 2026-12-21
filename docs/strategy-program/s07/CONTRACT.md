# S07 funding and accounting contract

[Sprint receipt](README.md) · [Frozen rules](../s02/DEFINITIONS.md) · [Priority](../s02/PRIORITY.md) · [S04 ledgers](../s04/WITNESSES.md) · [Input contract](../s05/CONTRACT.md) · [Coverage](coverage.csv)

## One synthetic account

[Book](../../../src/forex_demo_lab/program23/funding.py) holds one independent USD account for a single invented EURUSD event stream. It starts flat at USD 10,000. A caller chooses `base` or `adverse` and an integer UTC funding instant in milliseconds. Each strategy, variant, cost and partition needs a fresh account. There is no external input reader, broker connection, order API, shared balance or selectable live mode.

Each delivery enters a private S05 sequencer. The event's identity, contents, global order, per-stream sequence and timing bounds must agree. An exact replay with the same instructions returns `None`. Changed event contents or funding instructions on an existing identity halt the book. So do unsupported chronology, an ambiguous UTC day, unknown coverage or an inconsistent settlement. After a failed transition the previous account remains inspectable and the book cannot continue. An ordinary size or capacity rejection instead records a reason and consumes the origin.

### Example

The following reproduces the start of the ComLucro split-carry witness. The decision and subsequent fills are injected at the same prices as the hand example. Its 1095 is represented as 111095 absolute points here. The book applies the elapsed Wednesday charge before the next quote.

```python
from fractions import Fraction as F
from forex_demo_lab.program23 import Clock, Quote
from forex_demo_lab.program23.funding import Book, Exit, Plan

end = 7 * 86400000  # Thursday, 1970-01-08 00:00 UTC
book = Book("base", funded_ms=end - 10000)

def quote(n, t, bid):
    return Quote(seq=n, order=n, source_ms=t, receipt_ms=t, bid=bid, ask=bid + 10)

plan = Plan(1, "buy", 111095, 110999, split=True)
pending = book.post(quote(1, end - 10000, 111140), plan=plan)
assert pending.state.reserved == 22 and pending.state.cash == 10000
opened = book.post(quote(2, end - 9000, 111085), enter=True)
assert opened.protected == 110999 and opened.fees == F("0.77")
half = book.post(quote(3, end - 8000, 111287), exits=(Exit("first", 111287),))
assert half.state.held == 11 and half.state.unpaid_exit_fee == F("0.385")
tick = Clock(seq=1, order=4, receipt_ms=end)
roll = book.post(tick)
assert (roll.state.reference, roll.carry) == (F("10040.48"), F("0.99"))
assert roll.state.equity == F("10039.49")
assert book.post(tick) is None
```

## Units and quantity

[Size calculations](../../../src/forex_demo_lab/program23/sizing.py) use exact USD fractions, integer points of 0.00001 and integer steps of 0.01 lot. One point on one lot is USD 1. Reject floats, boolean numeric inputs, invalid prices and unsupported profiles. Keep fractional cents until display. The [profile tests](../../../tests/program23/test_s07_sizing.py) check the two reviewed 003 configuration hashes and economic fields. The runtime uses fixed assumptions with no configuration file access.

| Per lot unless stated | Base | Adverse |
| --- | ---: | ---: |
| Market or protective exit slippage in points | 2 | 5 |
| Round-trip USD commission | 7 | 10 |
| Ordinary overnight USD debit, long | 3 | 6 |
| Ordinary overnight USD debit, short | 1.50 | 3 |
| New decision spread ceiling in points | 15 | 15 |
| Minimum, step, maximum lots | 0.01, 0.01, 1.00 | 0.01, 0.01, 1.00 |

For flat executable equity `W` and pre-charge day reference `D`, the maximum planned loss is `max(0, min(W / 400, W − 99D / 100))`. A pause permits zero. A prescribed smaller weight multiplies this allowance. At absolute entry `P` and stop `S`, ordinary loss per lot is `abs(P − S) + slip + commission`. A market entry already reflects entry slippage. Neither this estimate nor the pause guarantees a maximum realized loss.

At 100,000 units per lot and 10:1 leverage, deposit per lot is `P / 10` USD plus half the round-trip commission. Apply any tighter available-funds ceiling before sizing. Take the smallest of the risk ceiling, deposit ceiling, optional step cap and 100 steps. Floor to whole steps. Round a split down again to an even step count. Decline a full order below one step or a split below two. An admitted allocation reports the budget, planned loss, margin and opening fee separately.

## Capacity and postings

| Caller supplies to `post` | Effect and invariant |
| --- | --- |
| `claim=origin` | Hold the sole slot during decision latency. This reserves no dollars. Origin keys are positive integers local to the synthetic book. |
| `plan=Plan(...)` | Activate directly from flat or convert that same waiting origin. Reserve a fixed passive size and deposit. A marketable limit, excessive decision spread or unaffordable minimum consumes the attempt. |
| `plan=...` with `enter=True` | Book an immediate market purchase at ask plus slip or sale at bid less slip. Validate the supplied entry. |
| `enter=True` on a later quote | Book the existing reservation at its original price. Require an executable crossing. Do not reapply the spread veto. A tighter deposit ceiling at fill can flag a breach but cannot shrink or erase the exposure. |
| `exits=(Exit(...), ...)` | Supply the ordered simulated exits for the current quote. Validate sides, quantities, protective priority, slippage and split obligations. Entry and stop may share a delivery. |
| `cancel=True` | Report a previously established expiry or withdrawal of unfilled work. This precedes the delivery's price. Never cancel held exposure or substitute a later price veto for a due fill. |
| `unresolved=True` on a clock | Report a missing required settlement. Keep the held steps, cash and stop. Equity, free equity and drawdown become unknown. No later quote can repair the terminal liability. |

A rival that meets a pending, reserved or held slot is consumed, including at partial or final release. No averaging, retry or automatic reversal is available. Every accepted update retains the sequencer step, exact delta in gross proceeds, fees and carry, each elapsed boundary, opening and exit quantities, attached stop, rejection reason and resulting snapshot. The consumer retains those updates for the journal.

[Postings](../../../src/forex_demo_lab/program23/postings.py) charge half commission at entry and the remainder by closed quantity. Gross proceeds use signed point distance times closed steps divided by 100. Cash equals funding plus cumulative gross less cumulative commission and carry. A pending reservation reduces free funds by margin and opening fee without changing cash or equity. Held margin falls with quantity. Releasing margin never books income.

Settle all actual fills on an observation before marking the residual. A first split exit pays half at exactly 2R. Its second objective must lie farther away. A jump through both pays each separate cap. The residual keeps its original stop. An omitted crossed reservation, protective stop or required 2R posting fails the delivery. A long marks to bid minus slip and a short to ask plus slip. Mark only surviving quantity and subtract its unpaid closing commission. Actual cash at an exit replaces that hypothetical mark. No separate spread charge applies.

## UTC risk day and drawdown

[Account transitions](../../../src/forex_demo_lab/program23/balances.py) use the receipt interval of each delivery. The whole interval must be on the same UTC day. `covered=True` asserts that the caller has supported evidence through this instant, including any scheduled closure. The synthetic book has no way to qualify a source. Pass `covered=False` for an unexplained hole. Order expirations at their actual due instants.

1. Advance each elapsed midnight in order. Save the last supported liquidation equity as D before the new financing debit or any reopening price. Reset the old daily latch once. Record day index, origin, quantity, reference, debit, resulting equity and pause.
2. Charge only the steps still held immediately before the boundary. The elapsed Monday through Sunday multipliers are 1, 1, 3, 1, 1, 0, 0. Wednesday is therefore charged on Thursday. An equal-time exit owes carry. A new fill at that instant owes none. Repeated boundaries never repeat a debit.
3. At each boundary and executable account mark, latch when `100 × equity ≤ 99 × D`. Cancel waiting and unfilled risk, preserve held protection and refuse fresh exposure through intraday recovery. A supported new day can clear a pause. Funding incidents stay visible and block new risk independently of the day reset. No broker margin-call rule is assumed.
4. Start the running peak at funding. Record the exact event drawdown `1 − equity / peak`, its largest value and first occurrence, longest elapsed drawdown from the last peak and the latest recovery to or above peak. A favorable overshoot on closed quantity never becomes a peak. An unsupported terminal value cannot certify a recovery.

## Scope for integration

The [fixture adapter](../../../tests/program23/test_s07_ledgers.py) uses pretranslated orders, a cost profile and one invented observation at a time. Only the test translates the S04 event slices into proposed postings and converts the exact amounts to Decimal for strict comparison. Strategy selection, target selection, room checks, clocks, actual attempts, quote qualification and partition settlement belong to later integration. The common pre-charge reference applies to the funding component. There is no overnight permission for an unresolved ICT close.

This is a bounded, in-memory book with S05's 4,096 unique delivery limit and at most 4,096 elapsed midnights per advance. The restart checks copy in-memory state. Durable checkpoints, crash interruption and recovery across components are still required for G1. Risk-day boundaries are separate from scored return dates. No performance series, historical admission, demo deployment or order placement is enabled.
