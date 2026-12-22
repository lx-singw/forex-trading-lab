# One EURUSD raid and three decisions

[Sprint 20](README.md) · [ICT-A](../../ict/strategies/A.md) · [A0](../../ict/BENCHMARKS.md) · [ICT-H](../../ict/strategies/H.md) · [S02 capacity ruling](../s02/H08.md) · [S04 coverage](coverage.csv)

These examples test the lab's fixed interpretation on invented quotes. Times are local to New York unless stated otherwise. EURUSD prices omit 110000 integer points. GBPUSD prices omit 130000. All account changes are exact USD amounts before display rounding.

## First raid and first shift

The [shared detector](../../../src/forex_demo_lab/program23/raid_shift.py) runs before account selection and never reads the balance. Each opportunity date has one terminal chart path. The calendar, prior reference and target history come from [S12](../s12/CONTRACT.md). The [S15 morning map](../../../src/forex_demo_lab/program23/ict_morning.py) supplies the pivots and ten-bar strength calculation.

1. On an eligible Tuesday through Friday, use the preceding regular weekday's complete 00:00–16:00 bid reference. A final bid strictly in the upper third targets its high T. A close in the lower third targets its low T. Require the plan before 19:00. Track T from 16:00, including the wait for finality. The first visit spends it.
2. Freeze the latest eligible 06:00–08:30 M5 pivot J and the following opposite pivot K using only confirmations available strictly before 08:30. Preserve every pre-open quote, even in the unfinished bar, for the integrity checks. A buy requires J < K < T and the last bid between J and K. Mirror for sales. A new unmatched J cannot fall back to an older pair.
3. From 08:30 inclusive until 10:30 exclusive, require a first bid strictly below J for a purchase, above J for a sale. A prior strict break through K consumes this route. Any contact with K inside the raid bar S disqualifies it. S may finish outside J. Its low for a buy or high for a sale fixes Y.
4. Keep every later bid strictly safer than Y. Select the **first** close through K in the next four M5 bars. A wick is insufficient. This bar M must open at or behind K. A requires a directional body at least twice the positive median absolute body of its ten scheduled predecessors and a close in the outer quarter, including equality. H inherits A. A0 removes only the relative size and close location screens. A later stronger close cannot replace a weak first one.
5. Let P immediately precede M and N immediately follow it. For a buy, the low of N must exceed P's high. For a sale, the high of N must be below P's low. Require N's close still through K. S may be P. The first missing gap ends the attempt. The near edge of this exact gap is the limit.

[Chart checks](../../../tests/program23/test_s20_chart.py) cover both directions, an existing hourly gap without a raid, equality at K, the fourth versus fifth crossing, a one-point gap, a zero body median, and S, M and N arriving under one proof. A 79-point first move against an 80-point threshold leaves A0 alone even if N itself would pass the strength screen.

## Worked purchase

The [EURUSD fixture](../../../tests/program23/raid_tapes.py) uses Tuesday 6 June 2000 and the preceding regular Monday. Delivery numbers include watermarks. The prior range is [800, 2000] with a closing bid of 1700. T = 2000.

| Delivery | New York | What the primary cursor knows |
| ---: | --- | --- |
| 278 | Monday 16:00:01 | Prior reference confirmed |
| 533 | 08:30:01 | Complete pre-open quotes available for integrity. J = 1220, K = 1320 |
| 539, 542 | 08:35:05, 08:35:30 | 1219 raids J. Bid reaches 1180 |
| 548 | 08:40:01 | S confirmed at 1260 / 1300 / 1180 / 1240 in OHLC order |
| 553 | 08:45:01 | M confirmed at 1240 / 1410 / 1210 / 1390. Body 150, median 40, minimum close 1360 |
| 560 | 08:50:01 | N confirmed at 1390 / 1420 / 1340 / 1400. First available offer at 1340 |
| 561, 562 | 08:50:03, 08:50:04 | Delay equality waits. Next quote at 1400/1410 reserves the order |
| 563 | 08:51 | Bid 1338, ask 1348. Purchase still pending |
| 564 | 08:52 | Bid 1330, ask 1340. Fill and attach protection at 1179 |
| 571 | 09:10 | Existing position reaches T. An unfilled order would already have expired |

[Execution](../../../src/forex_demo_lab/program23/raid.py) uses the unchanged S08 simulator. N defines the edge and cannot fill its own order. Begin the missed-entry watch at N's scheduled end, including any publication delay. Both clocks on the activating quote must be strictly later than N's proof plus two seconds. A spread rejection ends the attempt. A limit becomes effective after activation. The order expires at the end of the fourth M5 bucket following N, or earlier at 11:00 or the partition cutoff. A delayed proof never buys extra time.

## Four peer histories on the same raid

[Peer evidence](../../../src/forex_demo_lab/program23/raid_peer.py) has a separate GBPUSD chart and sequence. The [scenarios](../../../tests/program23/peer_tapes.py) change only that input. The [paired checks](../../../tests/program23/test_s20_pair.py) compare every A and A0 receipt across the four histories. All four reuse the primary tape above, including every ask and publication.

| GBPUSD history | Evidence at 08:50:01.000 | H decision | H minus A on the final UTC day, base |
| --- | --- | --- | ---: |
| Timely | S low 5300, later low 5290, final at 08:50:00.900 | Same instruction as A | 0.00 |
| Absent | No eligible observations | Unknown, comparison withheld | Unavailable |
| Late | Same low of 5290, final at 08:50:01.100 | Proven miss even though processing continues | −91.42 |
| Contradictory | The high extends to 5410 while the later low holds at 5310 | Timely negative | −91.42 |

The last column just measures the missed target on this invented path. The same filter can also miss a loss. A peer tie at 5300 declines. A one-point extension to 5299 admits. On the mirrored sale, the EURUSD high of 1820 holds while the GBPUSD high of 5700 extends to 5710. H inherits the original EURUSD sale at 1660. No GBPUSD order exists.

### Evidence available at the cutoff

- Require the identical scheduled UTC intervals from S through N, including every intervening M5. Within each symbol compare S to the bars strictly after S through N. The first extension can occur before M, in M or in N. Extending only within S or at N's exclusive end fails. EURUSD revisiting Y already removes A and therefore H.
- Both S06 charts use the same study settings with independent symbol lists. Check both native chart definitions before pairing their views on a common calendar. Keep original quote and proof keys, times, extrema and publication identities. Local stream ordinals alone cannot resolve equal timestamps.
- Use [S06 peer alignment](../../../src/forex_demo_lab/program23/peer.py) with disjoint supported receipt intervals. At an exact tie only an explicit ordered pair of proof identities establishes precedence. The comparison offsets local ordinals by the proved earlier prefix in the pairing view only. A pound proof first permits the test. A euro proof first misses it. An unproved tie or overlapping uncertainty is unknown.
- Only timely windows expose prices to H. The frozen receipt stays unresolved if proof is absent at decision. After EURUSD settlement an audit may establish a late miss. It cannot release prices or create a trade. An outage on Wednesday cannot erase Tuesday's independently established miss.
- Check remaining GBPUSD coverage separately after settlement. An incomplete suffix preserves earlier decisions but blocks the paired result. In [review](../../../src/forex_demo_lab/program23/raid_review.py), `h_minus_a=None` withholds the whole paired series for unsupported evidence. The diagnostic H account may still show flat cash. That cash has no interpretation as a scored zero. The independent EURUSD comparison remains available.

## Orders and funding

The [reconciler](../../../src/forex_demo_lab/program23/raid_review.py) checks the same primary and peer input identities, study, cost profile and chart on every date. For raw signals H must be a subset of A and A a subset of A0. Common publication times, limits, anchors, targets and deadlines must agree. Identical starting account states must also yield identical eligibility times, terms, quantities, fees, fills and exits. On a discrepancy, comparison stops at the first differing date and field. Each account's fees, gross flows, final cash and UTC changes are reconciled separately.

| Profile | Side | Entry / stop / target | Lots | Planned loss USD | Net at target USD |
| --- | --- | --- | ---: | ---: | ---: |
| Base | Buy | 1340 / 1179 / 2000 | 0.14 | 23.80 | +91.42 |
| Adverse | Buy | 1340 / 1179 / 2000 | 0.14 | 24.64 | +91.00 |
| Base | Sell | 1660 / 1831 / 1010 | 0.13 | 23.40 | +83.59 |
| Adverse | Sell | 1660 / 1831 / 1010 | 0.13 | 24.18 | +83.20 |

[Account tests](../../../tests/program23/test_s20_accounts.py) distinguish a translated objective at exactly 2R from one point less, a deadline tie from a fill one millisecond earlier and protection from the 16:00 New York exit. A position unresolved at 16:15 retains its liability without a fabricated valuation.

- **X08.** With the sale bid stationary at 1815, ask widens from 1825 to 1835. The base cover at 1837 loses USD 23.92 after fees.
- **X09.** Another shared EURUSD path permits [S17 ICT-G](../s17/README.md) at 1202 and A later at 1340. A gap to bid 1100 exits both at 1098 for losses of USD 44.40 and USD 34.86 respectively. Both exceed their original USD 25 budgets.
- **X11.** At equity 9901 versus a UTC reference of 10000, the remaining USD 1 cannot fund 0.01 lot. At 9901.70 the same base limit can fund one step.

## Two independent mornings

Follow the [S02 ruling](../s02/H08.md) on the continuous Monday–Wednesday tape. At each 08:50:01 tie, the GBPUSD proof precedes the EURUSD proof. The source sequence pairs are 484 before 1003 and 777 before 1629.

On Tuesday the peer only equals 5300. A fills and stops. H declines. Tuesday's actual 00:00–16:00 low 1179, high 1900 and last bid 1800 now set Wednesday's plan. Both accounts start Wednesday flat. Both receive the same buy at 1305 with protection at 1189 and target 1900 after the peer extends to 5290. Wednesday's N low of 1305 is below K but its close of 1400 is above K.

| Profile and account | Tuesday net USD | Wednesday budget USD | Wednesday lots | Wednesday net USD | End cash USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base A | −23.80 | 24.9405 | 0.19 | +111.72 | 10087.92 |
| Base H | 0.00 | 25.0000 | 0.20 | +117.60 | 10117.60 |
| Adverse A | −24.64 | 24.9384 | 0.19 | +111.15 | 10086.51 |
| Adverse H | 0.00 | 25.0000 | 0.19 | +111.15 | 10111.15 |

A separate minimum-size calculation sets the stop distance to 2486 and reward to 4972. A base 0.01 lot requires USD 24.95. Only H has enough budget. This arithmetic check creates no extra chart opportunity.

### Occupied account and restart

A valid ICT-A replay permits at most one attempt on the date and requires intraday settlement. The [capacity test](../../../tests/program23/test_s20_injection.py) therefore injects an older protected A purchase **only into an isolated S09 admission test**. Both raw signals are present. A preserves the earlier protection and blocks the new origin. On resumption the old trade closes and a deliberate resubmission still fails. Free H reserves and fills. These temporary accounts never enter the comparison or the two-day ledger.

[Restart checks](../../../tests/program23/test_s20_replay.py) use the [S20 journal adapter](../../../src/forex_demo_lab/program23/raid_replay.py) to bind both inputs, tie evidence, policy, study, cost profile and S19 release. Interruptions cover S, a weak M, a timely H decision, a reserved limit, a protected purchase and a missing proof subsequently classified as late. Recovered receipts and final accounts match uninterrupted runs. Duplicate deliveries are inert. Conflicting identities, changed peer timing and stale journal tips fail closed.

## Reproduce the four histories

Run from the repository root. The comparison prints the last UTC difference only when supported.

```bash
python3 -I -B - <<'PY'
import sys
sys.path[:0] = ["src", "tests"]
from forex_demo_lab.program23.raid_review import compare
from program23.raid_tapes import fixture
from program23.peer_tapes import fixture as pound
study, tape = fixture()
for mode in ("timely", "absent", "late", "contradictory"):
    report = compare(study, tape, "base", peer=pound(study, mode))
    h = report.h.outcomes[-1]
    series = report.h_minus_a
    delta = "withheld" if series is None else f"{float(series[-1]):+.2f}"
    print(mode, h.peer.status, h.reason, delta)
PY
```

S05 `input_digest` covers the delivered quotes and watermarks. The additional peer digest in the comparison and journal binds the declared reliability and tie order as well.

| Input | Deliveries | Digest |
| --- | ---: | --- |
| EURUSD purchase | 688 | `f4d22c42a1b6282f19ce144f42e6e84bb48e2c5a58ff85ca053887b7aaf19552` |
| GBPUSD timely | 582 | `71b924e65efc4a6d970063032cde38b79f5ee0d0e695b2c76aa26ff2a68eb780` |
| GBPUSD absent | 0 | `fa73baa92f1798ab7c2b5793ddc90ef53e487b4d67c5f5672bb725de8e2b6a8a` |
| GBPUSD late | 582 | `609b4857c31768c4681f58c50c5625b2a932429fb3f71e9fa27a8b479ecc46c6` |
| GBPUSD contradictory | 583 | `9ccb2bf0fc88287600172908dcf97aa31c182144b8416b43bbf6c2822e3525df` |
| EURUSD sale | 688 | `d8d7fb62075174a64563012ead9a56a20888d6806f83d10bdc05281c0314b8df` |
| GBPUSD sale | 582 | `1c102e38cd9ffdbf987bf1aaf76f83c67868485d3291b941e4765fa92f422151` |
| EURUSD two mornings | 1828 | `72270e4359c2227fb41d0e575bfa3f27f86484af7ddc7d1382ca0fb8e1203d7c` |
| GBPUSD two mornings | 875 | `d51b16129eb56e5a0adb4051e5fe095f2566f015d25fa35a70e8c26762552900` |
