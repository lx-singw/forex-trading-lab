# S27 · How the 42 accounts share an invented path

[Decision](G3.md) · [Account records](accounts.csv) · [Dispatch and settlement](../../../src/forex_demo_lab/program23/panel.py) · [Generator](../../../tests/program23/g3_common.py) · [Integration checks](../../../tests/program23/test_s27_panel.py)

## What is being compared

The unit is one private account per P23-G0.1 policy and cost profile. The [registry](accounts.csv) includes 23 candidates across F1–F8, seven matched accounts and twelve incumbent accounts. CASH starts at USD 10,000 and stays flat. Every trading account starts fresh with the same capital. Native references serve as independent checks and never fund a common account. There is no portfolio or transfer of profits, margin, setup claims, orders or daily loss limits.

The shared path answers whether the accounts can consume one funded interval under the same rules. [Separate active paths](PREFIX.md) drive all the educator detectors to a trade, and reversion activates C03. [Concurrent execution checks](../../../tests/program23/test_s27_isolation.py) challenge every order-capable account at the same instant. These different questions require different inputs. Keep the three sets of results separate.

## One master, four history windows

This is a declared smaller software witness, following the [S11 precedent](../s11/CONTRACT.md#registration-and-limits). Calendar labels are invented. There are 23 New York venue sessions ending Friday 4 February 2000. The generator emits 3,965 EURUSD deliveries. It switches from M15 to M5 spacing for the last nine sessions. The last 21 pre-funding hourly closes follow the S25 upward pattern. Intrahour extrema and tick order are explicit. A watermark one hour before funding publishes earlier history. There is no retroactive fill from that history.

| Sessions | Master offset | Local deliveries | Accounts | Required context in the witness |
| ---: | ---: | ---: | ---: | --- |
| 23 | 0 | 3,965 | 6 | CL-A/B and JEA-A/B have long H4 histories. TM-E and TM-E0 retain the London lookback |
| 20 | 288 | 3,677 | 2 | JEA-D and TM-A start on a whole venue week |
| 9 | 1,344 | 2,621 | 22 | CL-C, JEA-C, four IE, TM-B/B50/C/D, twelve incumbents. All have the same hourly observations |
| 2 | 3,360 | 605 | 12 | Eight ICT and four matched ICT accounts. Prior reference session and current session |

Each history is a contiguous suffix of the committed source. The source and receipt timestamps, sides, prices, flags, finality and sequence order of all retained events are unchanged. Only local sequence and delivery ordinals restart at one. Add the offset to recover master order. Every primary view sees **the same 31 funded deliveries**, orders 3935–3965. The [typed path](../../../src/forex_demo_lab/program23/panel.py) checks the master cursor before selecting a window. It rejects missing proof, reordering, unknown IDs or costs and ambiguous peer ties. Never infer cross-symbol tie precedence from local numbers. ICT-H alone receives the separate invented GBPUSD stream. S20 still tests positively proved ties in its own local key space.

The full path including calendar and peer has S09 digest `c2ce995ef181e6f9c80c7dd922c73dd3e050b629ed386d756fb3abc4672de494`. Each result retains this binding, the local S05 input digest, offset, length, master entry ordinals, UTC marks, final state and the S09 digest of the exact local receipts and plan. The trace includes native reconciliation on controls and the final H verdict on peer opportunities. The input is constructed in memory. There is no file, mode, command, order hook or external account parameter.

The 4,096-delivery cap would be exceeded by densely populating all 23 sessions at M5. No limits were increased and no detector resumes from a discarded state. The [history screen](../../../src/forex_demo_lab/program23/history.py) independently exercises the longer [minimum requirements](../DATA.md) on **invented summaries**. It checks the exact population and common start, 120 eligible prior weeks, grid counts, continuity, flat funding and evidence cutoff. The tests reduce each required count by one, remove one of 120 full weeks, change a funding time and remove the 201st H1 for each hourly trader. A late start cannot fix a shortage. The calendar can have 120 venue weeks and only 119 regular weeks. Setup-specific clocks, interval membership and the peer decision remain obligations of the corresponding chart. Passing the summary check alone never proves them. No scoring, data admission or continuous 120-week trading replay occurs here.

## Hand reconciliation

Funding starts at 20:00 UTC. Last entry and liquidation begin at 21:59:59. The final quote sits at that cutoff. Final proof is at 22:00. Both profiles run all 42 accounts, base in register order and adverse in reverse, returning the same canonical order. Each run covers 96,066 primary account deliveries, including warmup. Every unfunded receipt must be free of orders and money changes. The account closes flat, without incidents, with every UTC day present and final cash equal to initial capital plus gross, less fees and carry. One failure prevents the batch from returning a result.

| Event | Observation | Expected |
| --- | --- | --- |
| 3935 | 111068 / 111078 at funding | Native hourly decision. Adverse votes apply an ask of 111080 |
| 3936 | H1 proof at +100 ms | Common decision. No opening-quote fill |
| 3937 | Same price at +2,100 ms | Readiness equality fails the strict delay |
| 3938 | Same price at +2,101 ms | Ten separate common buys. CASH and C03 stay flat. No educator setup qualifies |
| 3939 | Bid 111468 | Cap the exits at the 200-point objectives |
| 3965 | Exclusive end proof | One UTC close per account. No carry, residual exposure or borrowing from a later event |

The buying controls are C00, C01, C02, C04, C05, C06, C07, C08, UNANIMOUS and AGREE2. At the 100-point stop distance, the base budget buys 0.22 lots at 111080. Net is `(200 − 7) × 0.22 = 42.46` USD. The adverse budget buys 0.21 at 111083, earning `(200 − 10) × 0.21 = 39.90` on this forced example. Each idle account closes at USD 10,000. These are hand-constructed software outcomes. They say nothing about expected returns.

[Native checks](../../../tests/program23/test_s27_parity.py) repeat the opening with sales, reversion, abstentions, rejected spreads and a second cross after a gap. The positive control paths match the frozen 019B, 008, 028, 030 and voting implementations under their own clocks. CASH has no active decision. The 12-point floor on adverse native votes changes the long entry by two points and the first liquidation mark to 9995.38. The common mark is 9993.70. For a sale the floor changes the observed exit ask and mark without changing the bid entry. The voting deposit also changes from 30 to 10 times leverage. The common delay, executable marks, costs, grid, daily reference, exits and known floating threshold exceptions remain explicit in [S10](../s10/RECONCILIATION.md), [S25](../s25/RECONCILIATION.md) and the [adaptations](../s02/adaptations.csv). There is no claim of universal floating-point equivalence.

In the second-cross witness, a USD 89.98 loss leaves USD 10.02 of common daily room. The next order takes six steps versus 15 native. A deeper gap latches the common pause. Stops cannot guarantee a loss ceiling. The [independent ledger](LEDGERS.md) checks the corresponding state at every delivery.

## Isolation and deliberate failures

- [Active routes](../../../tests/program23/test_s27_routes.py) check each dispatcher against the separately selected chart class and initial state. Base and adverse instances alternate first delivery on each successive observation. Both must reach the specified entries and reconcile independently. [Opportunity checks](FUNNELS.md) retain no-trade parents and separately funded positions.
- At the S08 boundary give every trader origin 1 on the same clock. Seventeen policies reserve limits and 24 take markets. After a duplicate, all 41 hold protected exposure. A downward gap crosses all stops and latches their individual pauses. Reoffering the origin cannot reopen a position. CASH remains unchanged. Compare every receipt byte for byte between serial runs and alternating account order under each cost.
- Withhold free margin only from CL-A. Its claim fails and the other 41 streams remain byte-identical. A conflicting redelivery halts its own engine and preserves its liability while a peer settles. In a separate run all 41 reject the first eligible 16-point spread and cannot retry on the narrow quote. The test supplies already selected signals to isolate execution. These are independent fault injections, outside the counts from raw charts.
- Unresolved peer timing, missing intervals and an empty peer tape withhold the comparison. A proven late observation and a timely negative both produce supported skips. Earlier common readers never learn a later GBPUSD fact. The [prefix report](PREFIX.md) also shows identical bars leading to different decisions when ordered observations change.

## Comparisons across cards

[Three paired examples](../../../tests/program23/test_s27_cards.py) isolate the decisive feature. Prices below omit the common fixture offset where applicable. Larger chart prerequisites are supplied for these boundary checks.

| Change | First difference and consequence |
| --- | --- |
| Same ask 1130 | ICT-C can buy the 1130 gap. JEA-A still waits at 1080 and later loses the opportunity. On a separate 1080 return both fill. ICT-C still pays 1130 |
| Body 16 in 20 then 20 in 40, prior median 10 | First passes Mayne alone and takes midpoint 1114. Second passes ICT alone and takes edge 1118. Zero median cannot qualify |
| Leg 100–200 and low 130 | CL-B rounds 129.8 down to 129 then adds eight spread points. At 130/138 it waits while ICT-B fills 138. Mayne measures 70% at 130, requires a separate K of 146 and later retest |
| M5 break at 09:00 | [S21](../s21/CONTRACT.md) permits CL-C from an already eligible gap. TM-D and ICT-A must await 09:05 proof. The common 1310–1340 gap offers midpoint 1325 versus edge 1340 |
| Opposite edge of the range | [S23](../s23/CONTRACT.md) keeps TM-E's destination untouched, requires ICT-D's earlier excursion and ICT-E's later crossing |
| Continuation then failure | [S24](../s24/CONTRACT.md) preserves the B/D exposure and reversal direction of C, with the same H4 key even if the later retest fails |
| Earlier participation then shared opportunity | [S16](../s16/CONTRACT.md) keeps IE-A busy when IE-B can act. [S20](../s20/CONTRACT.md) compares ICT-A/H on successive days with separate sizing |

See the [decision record](G3.md) for cumulative source links and limits. Current evidence permits further invented work only.
