# S31 · Exposure and calendar eligibility

[Sprint 31](README.md) · [Window register](../s03/windows.csv) · [Prior knowledge](../s03/publications.csv) · [Partition requirements](../DATA.md#partition-contract)

**22 December 2026 · GD blocked on exposure and chronology.** No calendar has a qualified start, including a start for warmup alone. The two [S03 registers](../s03/S03.sha256) give 17 contiguous civil-label bands for each instrument. All 136 decisions across warmup, development, validation and settlement are closed. The first failure precedes retrieval. The first missing market instant is unknown. Validation review used only the existing documentation and registers.

## What the labels establish

The [earlier review](../s03/ELIGIBILITY.md#prior-access-and-publication-overlap) records these standing restrictions. They apply across aliases, vendors and resolutions. The GBPUSD rows preserve the common calendar exclusion even where the earlier disclosure concerned EURUSD alone.

| Civil labels, both instruments | Decision and reason |
| --- | --- |
| Before 2018 | Unassigned, including the split at 2015. Prior research includes a EURUSD example on 14 July 2010. Archive references do not establish an untouched period. |
| 2018–19 | The earlier proposal failed. Incidental EURUSD displays cover 1–5 and 8 October 2018. Retain the three intervening or surrounding excluded bands without claiming every date was inspected. |
| 2020–23 | Legacy block on both sides of the 2023 split. Earlier processing and review supply no P23 rights. |
| 2024 | October stays excluded after the clock failure. The other two bands have a development-only ceiling and no P23 authorization. |
| 2025 | Holdout consumed. Exclude even partial overlaps. |
| 2026 | January–September unassigned, October quarantined, November–December reserved. |
| From 2027 | Unassigned. The absence of dated intersections supplies no evidence of independence or future availability. |

All bands include their start and exclude their end. The outer bounds extend indefinitely. These labels lack a verified source-to-UTC mapping. A later review must screen the **whole retrievable span** including stored chunks, offsets, previews, preloads, earlier sessions, rollover, late corrections, finality and exit tails. Widen the span for every plausible conversion and block unknown bounds or unknown clocks. Local filtering cannot undo an earlier read.

## Publication audit

The [checker](exposure.py) independently joins all 58 groups by illustrated market range and instrument. Release dates are excluded from the join. Each hit below counts one group intersecting one window. A group may recur and an aggregate naming the pair may reveal no individual session.

| Instrument | Named hits | Possible hits | Examples requiring separate review |
| --- | ---: | ---: | --- |
| EURUSD | 41 | 59 | JEA02–03 describe 2023 exercises. JEA05 records a February 2024 example that informed JEA-C. IE01 has uncertain instrument identity in the consumed year. |
| GBPUSD | 13 | 59 | JEA01 covers a 2022 aggregate. TM03 concerns parts of 2024–26. X06 flags a possible 2016 example. |
| Combined | **54** | **118** | ICT10–11 name both pairs across a range reaching November 2026. ICT12–13 are pooled scopes reaching December. Neither proves daily participation. |

Of the **35 bounded groups**, six record development knowledge, 21 require scope review and eight describe other-market context. The first 27 contribute to the join. The **23 unbounded groups** remain visible in the [prior knowledge register](../s03/PUBLICATIONS.md). Sixteen require locating the episode, four require aggregate review and three concern other markets. A release date alone cannot consume or clear any specific day. The register also cannot certify personal knowledge or resolve undated incidental displays.

## Chronology and settlement

All four [earlier proposals](../s03/ELIGIBILITY.md#chronology-and-minimum-history) budgeted only two development years. Retain each rejection, including the failed 2018–19 proposal, legacy and reserved spans and inadequate one-year prefixes. No dates roll forward.

1. Before each funded partition, establish at least 120 eligible earlier weeks and every longer local requirement. Check grid counts, prior sessions, publication order, earlier visits and complete paired coverage. A shortened week cannot count as complete. An unsupported interval requires fresh history beyond it. Authorized trailing development may supply validation context only forwards under seal. Reset capital, positions, orders and setups.
2. Establish at least three contiguous complete development years and two later complete untouched validation years independently. Fix the horizon before observation. TM-A has at most 104 adjacent weekly pairs over two years before filters. Losing five openings leaves at most 99 against the [100-trade floor](../EVALUATION.md). This bound predicts neither activity nor sufficiency.
3. Freeze last entry, expiry, mark freshness, forced liquidation, correction deadline and last permitted read separately for each partition. Cover scheduled closures, adverse gaps and exits outside signal hours. An unresolved mark, settlement or ordering blocks the dependent comparison. No extension to seek a close.

## Recheck

Run from the repository root with the pinned Linux interpreter.

```sh
python3 -I -B docs/strategy-program/s31/exposure.py
```

The checker validates the two fixed register digests, all dispositions and both publication columns. Twelve invented chunk checks exercise the same six boundaries on each instrument, including a one-second warmup overlap with 2025 and a one-second settlement overlap with October 2026. Nine invented schedules use abstract year numbers and relative event times. The [ten tests](../../../tests/program23/test_s31_exposure.py) also probe every internal boundary at microsecond precision, changed permissions, incomplete clocks and missing terminal evidence. These examples test rejection logic only. They supply no real schedule, timing evidence, custody enforcement or permission.

**To reconsider**, D and the research lead need scoped authority, candidate revisions and exact bounds, a record of who saw which episodes or outcomes and when, and a disposition for each relevant conflict and unknown. Q must independently reconcile the history, clocks, exclusions and hard limits. Preserve earlier failures and any new exposure. Keep validation under separate custody and defer all price-dependent checks to the authorized sealed run.
