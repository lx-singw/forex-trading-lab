# Sprint 242 · EURUSD access, exposure and forward dates

30 November 2026. Check the public LSEG coverage paths and
evaluate forward date proposals with the frozen preflight.
[Sprint 241 receipt lead](RESULTS-241.md) · [Study admission rules](PROTOCOL.md#data-costs-and-study-admission)

## LSEG coverage access

| Route checked | Public finding |
| --- | --- |
| DataScope | Historical instrument lookup requires authentication. LSEG places the detailed Tick History Data Coverage Guide in MyAccount. The exact instrument and date inventory remain unverified. [Historical lookup](https://developers.lseg.com/en/article-catalog/article/isin-ric-conversion-tick-history-rest-api) · [Coverage guide location](https://community.developers.lseg.com/discussion/14729/) |
| Data Discovery | Downloadable coverage summaries are available after LSEG sign-in. Product licence details and dictionaries require a licence or trial. [Data Discovery guide](https://developers.lseg.com/content/dam/devportal/api-families/lseg-data-platform/data-as-a-service/userguides/discovery/LSEGDataDiscoveryWebAppUserGuide.pdf) |
| Tick History Query and PCAP | The documented BigQuery tables are normalized and require an entitlement. The AWS sample listing reviewed covers U.S. cash equities. [BigQuery setup](https://developers.lseg.com/en/api-catalog/refinitiv-tick-history/refinitiv-tick-history-rth-rest-api/tutorials/google-bigquery-tutorials/introduction-and-environment-set-up) · [PCAP sample listing](https://aws.amazon.com/marketplace/pp/prodview-yi3aovwrufwua?applicationId=AWSMPContessa) |

No anonymous EURUSD Raw or PCAP inventory surfaced. Keep LSEG
available for a permitted inventory or extract that identifies
the exact feed and date coverage.

## Confirmed dated exposure

A search result from the LSEG Developer Community incidentally
displayed EURUSD daily examples dated 1–5 and 8 October 2018.
The audit records only the date labels. No displayed prices were
copied to the repo, used to set rules, or passed to a study. This
lab exposure occurred after the user's report of no known exposure.
[Earlier exposure review](RESULTS-202.md)

With these dates, the frozen preflight rejects the 2018–2019 proposal
with `validation_previously_exposed`. This finding applies to
validation. The separate 2021–2022 Phase 10 development candidate
still needs source qualification. [Earlier archive proposal](RESULTS-200.md) · [Phase 10 candidate](RESULTS-199.md)

## Date proposals checked offline

| Proposal | Development | Validation warm-up | Validation | Preflight date and exposure result |
| --- | --- | --- | --- | --- |
| Earlier archive | 2016–2017 | 2017 | 2018–2019 | Blocked by the confirmed October 2018 exposure. |
| Immediate forward validation | 2021–2022 | 2026 | 2027–2028 | Blocked by the October 2026 quarantine and November–December reservation within the contiguous warm-up. |
| Historical development with forward validation | 2021–2022 | 2027 | 2028–2029 | Clears these checks. The validation window would finish on 1 January 2030. |
| Forward-only study | 2028–2029 | 2029 | 2030–2031 | Clears these checks. With development warm-up in 2027, the validation window would finish on 1 January 2032. |

The forward proposals use whole calendar years for planning.
Each still needs compatible sources and verified coverage. Warm-up
must be contiguous and supply 253 complete H1, 390 complete H4 and
253 complete D1 bars. A year in the table describes dates with
unknown eligible coverage. Phase 10 can run once the development
window is qualified, before validation data exist. [Phase 10 preflight](RESULTS-215.md)

A forward pilot needs a permitted feed and declared date scope
before any capture. Use one ordinary H1 opening and one weekend
reopen on the feed's own calendar to check paired bid and ask,
source and receipt clocks, and event order. The existing MT5 runs
each span less than a complete hour between receipt markers. They
supply evidence about polling behavior. Complete tick delivery and
independent UTC verification remain open. Their October 2026
scope remains quarantined. [Paired run results](../PAIRED-RECORDER-132-CAPTURE-002-RESULTS.md) · [Forward input eligibility](../FORWARD-ELIGIBILITY-134-RESULTS.md)

## Verification and status

```sh
PYTHONPATH=src python3 -m tools.trendline_chronology_242 reports/trendline-source-242/chronology.json
```

The diagnostic runs the existing preflight on copies of the plan.
It records no new bar counts, data admission or capture authority.
All 110 focused tests passed. Phase 10 remains `UNAVAILABLE` with
null actual counts. Its canonical status matches Sprint 241 byte
for byte. No archive price payload or terminal was accessed.
