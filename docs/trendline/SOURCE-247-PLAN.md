# Sprint 247 · Broker MT5 history for the Phase 10 development count

8 December 2026. Baseline e85ae48. Planned, not executed.

Phase 10 has been `UNAVAILABLE` since Sprint 194. Every free
candidate failed the same requirement: matched bid and ask at
each H1 opening plus proof of when that quote was received. No
free historical archive publishes receipt times. Sprints 244–246
went after the forward route instead, with validation ending in
2030 at the earliest. The sibling labs (aplus-trading-lab and
the-real-gold-digger) take 12 years of easyMarkets history
straight from the MT5 terminal. They list its flaws as
limitations and get cost-inclusive answers in days.
[Sprint 246](RESULTS-246.md) · [Sprint 242 dates](RESULTS-242.md)

## Decisions made by the user on 8 December 2026

| ID | Decision |
| --- | --- |
| U-247-1 | Use the easyMarkets MT5 terminal already logged in on this PC as the Phase 10 development source, even though it is a live account. |
| U-247-2 | Relax the AGENTS.md real-account rule: reading market data may use any account type. Placing orders stays rejected for real and contest accounts. No real-money trading until a strategy shows an edge after costs on untouched validation data and the user then approves it separately. |
| U-247-3 | For **development counts only**, use bar-level evidence with a declared availability assumption instead of proof of receipt time. Validation, Level Q and demo gates keep their existing requirements. |
| U-247-4 | Pause the forward-pilot clock work from Sprints 244–246. It is not a prerequisite for this sprint. |

AGENTS.md has been amended to match U-247-2 alongside this
plan. The protocol change for U-247-3 is part of the sprint
itself (step 1), so it is dated before any price is read.

## Scope declared before acquisition

- **Source.** EURUSD H1 bid OHLC, tick volume and bar spread
  from the running easyMarkets terminal through the existing
  read-only collector, `scripts/collect-mt5.py`, with
  Windows Python. Symbol `EURUSD` without a suffix, USD account.
- **Dates.** One request for server labels
  `[2019-12-31, 2023-01-01)`. The extra day at the start is
  there because the winter correction moves early-2020 labels
  forward an hour. Bars outside `[2020-01-01, 2023-01-01)` UTC
  are dropped after correction. No correction applies after
  November 2022, so the end needs no margin. 2020 is warmup,
  2021–2022 is development. Nothing on or after 2023-01-01 is
  requested. 2024, 2025, October 2026 and
  November–December 2026 stay untouched.
- **What is recorded.** Account type (`DEMO`/`REAL`), account
  currency, contract digits, point and contract size. Login,
  name, server and balance are never read into output or logs.
- **What is not done.** No order, check or position function
  is called. No terminal settings, symbols, charts, EAs or
  "Max bars" settings change. No other account is logged in.
  The sibling labs' files are read, never written.
- **One attempt.** If history is missing, the collector stops
  and the sprint reports that. It does not retry with other
  windows or chase history by changing terminal settings.

## Steps

1. **Rules first.** Add a dated protocol clarification:
   development counts may use `bar_open_assumption` openings
   from broker bars. Bars become available at bar end plus the
   declared 2-second delay. The entry rule is the frozen
   `TRL_H1_AFTER_DECISION_230_V1` from Sprint 230. The original
   at-close rule is reported too. With bar data it gives a
   structural zero, because no decision is available at the
   H4 close itself. Record both in trial history, as D14
   requires. The same clarification reopens the Python SDK read
   route that Sprint 105 closed. That closure was about
   `initialize()` possibly launching the terminal or using a
   stored account. U-247-1 accepts that risk for reads, and the
   existing check that the terminal is already running stays.
   [Sprint 230 rule](RESULTS-230.md) · [Sprint 105 decision](../SOURCE-DECISION-105-RESULTS.md)
2. **Collector guard.** Split `require_demo` in
   `src/forex_demo_lab/collection.py`. Reads accept actual
   `DEMO` or `REAL` and reject `CONTEST` and unknown types.
   Recheck before every window, as now. Tests:
   - demo and real accounts read
   - contest and unknown types abort
   - a switch to contest mid-capture aborts with nothing written
   - the module source contains no order function name
   - the output has no identity fields
3. **Capture.** Run once with a new output directory under
   `data/` (git-ignored). Record row counts, first and last bar,
   and file hashes.
4. **Clock mapping.** the-real-gold-digger found that
   easyMarkets bars before mid-2022 are stamped an hour early in
   US-winter months. Port its rule with attribution
   (`goldlab/clock.py`, no import across repositories). Before
   accepting it, verify it on EURUSD alone with three anchors
   per month:
   - the Sunday reopen
   - the daily rollover gap
   - first-Friday NFP volatility at 08:30 New York

   If an anchor disagrees with the mapping, stop and report.
   Don't tune the offset.
5. **Calendar.** Build the explicit UTC H1 calendar from
   observed bars and a declared Sunday-to-Friday session. Treat
   absent hours as closures or gaps and list every gap longer
   than an hour. Never fill or interpolate a gap.
6. **Bundle.** New tool `tools/mt5_level_b_bundle_247.py`
   writes the reviewed plan, calendar and price files expected
   by `trendline/historical_input.py`:
   - hours with `available_at` = bar end plus 2 s
   - one `bar_open_assumption` opening per hour, with bid =
     bar open and `spread_pips` = bar spread in pips

   The bar spread is the broker's **minimum** for the bar. The
   adverse cost profile's 1.2-pip floor already covers the gap,
   so the floor isn't changed.
7. **Independent check and admission.** A separate script
   recomputes:
   - every hash
   - date bounds and protected-date exclusion
   - calendar coverage and warmup bar counts (253 H1, 390 H4
     and 253 D1)
   - the opening counts

   Only after it agrees, pin the manifest SHA-256 in
   `REVIEWED_MANIFESTS`. That's the admission step the
   historical reader was built for.
8. **Count.** Run `tools/signal_count.py historical-input` and
   `historical-count`, with and without `--delayed-entry`.
   Report every filter denominator, the `NO_SAFETY_LINE` share
   and the counts for each strategy and cost profile against
   the 60-opportunity gate (D15). These are opportunities, not
   trades. No P&L is computed. [Counting rule](PROTOCOL.md#c6-signal-counting)
9. **Close.** Write RESULTS-247.md. Update the Phase 10 status
   report, SPRINTS.md and CONTEXT.md. Review the diff, commit,
   and push to main.

## Stop conditions

Stop and report, without workarounds, if any of these happens:
- The terminal isn't running.
- The account is contest or unknown.
- The account currency isn't USD.
- Any requested window returns no history.
- A bar falls outside the requested range.
- A clock anchor disagrees with the mapping.
- Warmup coverage falls below the admission minimum.

## Limitations carried into the results

- **No receipt times.** Openings are assumptions about bar
  opens, labelled `BAR_OPEN_ASSUMPTION` in every report.
- **Minimum spread.** The bar spread is a floor, so costs from
  it are optimistic.
- **One dealer feed.** easyMarkets' feed and fixed-spread
  pricing may differ from other venues. History is served as
  it is today and may have been revised.
- **Use terms.** This is private, offline research on data the
  broker serves to the account holder's terminal. No written
  permission was obtained. Raw data stays out of Git and is not
  redistributed.
- **Counts only.** Counts are feasibility evidence, not trades
  or an edge. Phase 11 still needs 24 unseen validation months
  after 2022. No such window is assigned yet. That stays the
  next open decision.

## Acceptance

- Steps 1–9 are done, or a stop condition is reported with
  evidence.
- Focused tests pass for the guard, clock mapping, calendar,
  bundle and admission.
- Phase 10 reports actual counts, or `UNAVAILABLE` with the
  specific failed check.
- No orders, no protected dates, no account identifiers in
  Git or logs.
