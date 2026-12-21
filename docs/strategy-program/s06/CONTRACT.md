# S06 calendar and publication contract

[Sprint receipt](README.md) · [S05 inputs](../s05/CONTRACT.md) · [Priority](../s02/PRIORITY.md) · [Case mapping](coverage.csv) · [Engineering](../ENGINEERING.md)

## Four times that must stay separate

An update belongs to a bucket by **source time**. The sequencer observes it in **receipt order**. A scheduled **end** closes the interval to new source times. The **publication** occurs only on receipt of finality evidence for that instrument. A clock advance, a quote at the next open or the end of a supplied list cannot establish finality. The decision cutoff is explicit and can fall between any of these events.

A short example uses invented milliseconds and point prices. The new bucket opens before the older one becomes knowable.

```python
from datetime import date
from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.civil import Session

day = Session(date(2026, 3, 12), 0, 600000)
chart = Chart((day,), ("M5",), known_ms=-1)
for n, stamp, bid in ((1, 0, 100), (2, 300000, 800)):
    step = chart.push(Quote(seq=n, order=n, source_ms=stamp, receipt_ms=stamp,
                            bid=bid, ask=bid + 2))
    assert not step.bars
older, = chart.push(Watermark(seq=3, order=3, until_ms=300000, receipt_ms=300120)).bars
assert (older.close, older.published_ms) == (100, 300120)
assert not older.known_before(300120)
newer, = chart.push(Watermark(seq=4, order=4, until_ms=600000, receipt_ms=600000)).bars
assert newer.open == 800 and not older.known_before(newer.start_ms)
chart.require_complete()
```

This is a unit fixture interface in the [S05 package](../../../src/forex_demo_lab/program23/__init__.py). The caller supplies invented records. It has no reader, source authentication, participant selection, trading hook or run authority. The S05 run controller still admits only its original built-in demonstration.

## Calendar known in advance

The [civil clock](../../../src/forex_demo_lab/program23/civil.py) converts local dates and wall times to exact UTC milliseconds. UTC uses the standard library. New York, London and Johannesburg use the checked Ubuntu TZif files under `/usr/share/zoneinfo` from IANA 2026f. Their individual SHA-256 digests are in the module. First use validates the bytes before caching. Missing or different bytes stop the calculation. A new timezone release requires review and rerunning the clock fixtures. A nonexistent spring time, repeated autumn wall time, implicit offset or submillisecond input cannot select a cutoff. Conversion from a known UTC instant preserves the fold.

- `sessions(monday, weeks, holidays=..., early_closes=...)` emits scheduled New York closing weekdays. A normal Monday opens at 17:00 on Sunday. The last regular close is Friday at 17:00. A full holiday removes a session. A shortened day has an explicit local close on its label date. Declare the same holiday tuple on daily or weekly charts. No calendar is inferred from the first or last observed quote.
- `ict_windows(day)` uses New York dates, including the prior reference, evening, Asia, morning, three trading hours and the shifted controls. `london_windows(day)` independently derives the previous London civil day, 00:00–07:00 range, 07:00–10:00 attempt window and 16:00–16:15 exit window. All windows exclude the right edge. The venue, UTC funding day and these civil clocks are distinct.
- `eligible(day, schedule, zone)` checks the Tuesday through Friday calendar and the regular prior and current sessions. A missing Monday cannot be replaced by Friday. This checks scheduled time only. Data coverage and opening or exit observations require separate evidence.
- `Chart` requires the calendar to be known strictly before the first scheduled interval and before any delivery. It copies the sessions and fingerprints the calendar, declared holidays, timezone version, symbols, frames, gap policy and knowledge time. The v1 definition uses bid prices. Calendar amendments require a new fixture.

## Grid construction and coverage

The [grid builder](../../../src/forex_demo_lab/program23/grids.py) declares eligibility before any prices arrive. Each [chart](../../../src/forex_demo_lab/program23/chart.py) uses one private S05 sequencer. Feed `push` one original event at a time. Exact replay returns `None`. Each accepted event returns an immutable [publication](../../../src/forex_demo_lab/program23/bars.py) containing its step, due closures, new bars and exclusions. A rejected event halts the chart. Discard the run even if earlier outputs remain inspectable.

| Grid | Membership and finality |
| --- | --- |
| M5, M10, M15, H1, H4 | Whole UTC buckets aligned to the epoch. A continuous session can cross New York 17:00. A partial opening or closing bucket leaves an explicit exclusion. H4 also counts distinct covered M15 intervals. |
| D1 | One complete declared venue session, including a documented shortened day. The Sunday open belongs to Monday. |
| W1 | JeaFx venue week from the first scheduled open through the last scheduled close. Every scheduled session needs evidence. |
| TM_W1 | Mayne regular Sunday-to-Friday week. A holiday or early close excludes that week and retains the gap in weekly slot numbers. |

Each bucket is `[start_ms, end_ms)`. The chart takes first, highest, lowest and last tradeable bid directly from the ordered source slice. Ties retain the first extreme identity. No candle is expanded into smaller ones. Bid and ask remain paired on the underlying step. Every emitted bar records its slot, observation count, first and last keys, extreme keys, proof key, publication bounds and order, delivered prefix digest and chart definition digest. An H4 bar crossing the New York close can include prices that the older D1 must exclude.

A quote whose supported source bounds cross a session or relevant grid edge fails admission. Untradeable messages create no price evidence. A missing full open bucket or wholly empty scheduled day halts the fixture. Optional `max_gap_ms` bounds silence at entry, between observations and through each proven frontier, including across uninterrupted day changes. Only a real closure resets it. Leaving the bound unset makes no claim about within-bucket density. S03 established no historical tolerance.

Closures become due before the boundary delivery. Their flags identify cancellation of unfilled work and continued protection of open risk for downstream handling. No cash, position or order is changed here. A partial interval retains its actual raw observations for later visit and risk checks. The final scheduled close has no assumed reopen beyond this fixture.

A watermark proves only source times strictly below its frontier on its own stream. A batch releases larger frames first, oldest first within each frame. A bar's supported publication time is the upper receipt bound of its proof. `known_before(t)` requires a strict lead. An interval straddling the cutoff fails. Use the child's start for a prerequisite that must already be known. Never count a just-published child retrospectively. Ordered events at the same millisecond remain distinct.

## Confirmed levels and earlier visits

[Pivot checks](../../../src/forex_demo_lab/program23/pivots.py) consume one chronological history from a single symbol, frame and definition. Use a complete admitted prefix or an ordered history and a strict `before_ms`. Directly constructed bars are for isolated witnesses. A caller cannot prove completeness by providing a list with missing events. The helper stops at the first unobservable publication and rejects a straddling interval before inspecting prices.

| Collection | Confirming evidence |
| --- | --- |
| CL, JEA | Two complete neighbors on each side, all five within the last 120 full bars. Intraday sequences stop at breaks. Adjacent D1 sessions and W1 weeks may have a documented closure between them. |
| IE | Two neighbors on each side for H4, 16 represented quarters per H4, last 40 eligible centers. Only explicitly supplied scheduled breaks between eligible H4 intervals can be skipped. M15 uses one neighbor either side. |
| TM | One neighbor either side and centers in the last 40 eligible bars. The left neighbor may be older. |
| ICT | One neighbor either side on M5. Supply the map start and exclusive cutoff. A right neighbor published at 08:30 New York is too late for that morning's frozen map. |

The center must beat every neighbor on its side. A tie fails that side. A dual extreme gets neither label. Each check retains the ordered window, reason, center and final neighbor's publication and order. `trend` selects the latest two highs and latest two lows by center order, without rearrangement. CL requires the correct terminal pivot and a strict closing break of an already available level. JEA uses its own alternating rule.

`first_visit` needs the entire admitted instrument quote prefix, including omitted partial buckets and time between the center and confirmation. A touch can consume a level before it becomes usable. Receipt uncertainty at the decision cutoff blocks a conclusion even for a non-touching bid. Absence of a returned visit alone cannot establish full coverage.

## Paired timing

[Peer alignment](../../../src/forex_demo_lab/program23/peer.py) fixes the decision at publication of the final primary M5 bar N. Pass precisely EURUSD S through N and the ordered GBPUSD evidence. The intervals must line up in UTC. Set `ordered=True` only for a proven shared sequencer. At equal receipt time the peer must have an earlier order. Without a common order the supported receipt intervals must be strictly separated. Use `reliable=False` for unsupported synchronization.

Only a timely, complete peer window exposes aligned bars. An unknown window supplies none. `diagnose_peer` can later distinguish a proven late arrival from missing or contradictory evidence. It cannot promote the original decision. The common two-second processing delay does not extend the peer cutoff.

## Integration boundary

`require_complete()` checks all symbol frontiers through the declared final close. A missing terminal proof halts the chart. This is an in-memory synthetic component with the S05 limit of 4,096 unique deliveries. Historical source qualification, common warm-up, policy-specific transitions, price vetoes, order priority, funding, recovery and performance remain separate work. Keep the [Phase 0 evidence restrictions](../s03/README.md) and [parked work](../PARKED.md) in force.
