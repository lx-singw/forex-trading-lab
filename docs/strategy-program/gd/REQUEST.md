# Evidence request pack · Draft only

[Qualification plan](PLAN.md) · [Research decision](README.md) · [Account questions](BROKER.md)

**Nothing sent.** These drafts ask for technical and licensing information. They contain no account or terminal identifiers and request no quotes, sample files, protected observations or new service. Use only under an approved contact scope. Do not forward a raw provider reply or attach it to a public issue.

## First inquiry · easyMarkets market data support

**Subject — Historical EURUSD and GBPUSD quote archive specifications**

We are assessing whether two spot FX price streams can support a private, offline historical simulation. Could you confirm the following for your MT5 demo and real-account offerings separately?

1. Which entity, feed class and symbol aliases apply to each instrument? Is the history retained on a rolling basis? Do you supply historical bid and ask updates, as distinct from bars? Please provide the earliest supported calendar period and any feed or format change periods in your product documentation.
2. Can you supply a quote archive that includes **both the original event time and a separately recorded receive time** at a documented point, plus message order across the two pairs? Please describe timestamp units, UTC conversion, clock error bounds, sequence resets, flags, unchanged sides, corrections, gaps and throttling.
3. Can a date and symbol limited export be delivered without an automatic history sync, current quotes, additional periods, previews or files spanning other dates? Are independent completeness and loss records available? Which time determines the export bounds?
4. Can you provide a version history of session hours, holidays, contract and tick sizes, allowed quantities, stop rules, margin, commissions and overnight charges? When did each change take effect and become known?
5. Would a private project be permitted to retain, replay and independently verify these records and report derived statistics? What restrictions apply to retention, deletion, collaborators and derived output? Is there an existing no-cost option? Please state any charges before provisioning anything.

Please respond with documentation only. No prices, examples, data files, links that automatically download data, account statements, subscriptions or changes to a terminal are requested.

## Archive supplier follow-up

Use the questions above, replacing the MT5 account distinction with exact product, venue, subscriber tier and capture point. Ask the following decisive question before seeking commercial terms. A negative answer may end that route.

| Route | Evidence that could justify a second inquiry |
| --- | --- |
| FXCM Pro | Exact earliest joint coverage in the tick product, original subscriber receipt records, firm accessible sizes, engine changes and eligibility for a private research user |
| LSEG Raw | Whether the two LMAX identifiers resolve historically to the same venue and unfiltered book, with venue time and original receipt at a named recording point on every update. Distinguish export time. Require the raw field dictionary by era |
| ICE | One named executable spot contributor with exchange and actual capture timestamps, coverage of both pairs and a history of changes. Exclude indicative consolidation |
| LMAX Exchange | One engine with complete dated ITCH and a paired independent capture, documented losses and calendar matching the frozen day and week. Distinguish archive-only terms from live access |
| LSEG FX Matching PCAP | Identification of a non-conflated captured channel, initial state and event ordering before recovery. Confirm credit eligibility of displayed liquidity |
| Databento | If an eligible product is publicly identified, verify the exact cash instrument class, publisher and date-specific channels, usable receive flags and a hard inclusive maximum cost without submitting a data request |

## Internal acceptance record

Store originals under restricted custody only. A sanitized per-revision decision needs these fields. For validation at this stage use only declarations and opaque external references already cleared for disclosure. Never derive fields by reading a holdout.

| Record | Required contents |
| --- | --- |
| Identity | Route ID, provider, upstream contributor, venue, subscriber tier, symbol and aliases, spot or broker instrument, revision, effective period and approved evidence reference |
| Authority | P23 purpose, cohort, allowable operations, personnel roles, authority source, license conditions, expiry, revocation, retention and deletion deadline. Bind independent replay and derived reporting explicitly |
| Calendar | Purpose, half-open requested bounds, allowed physical objects and widened bounds including clock error, active margins, first permitted instant, expiry, finality and terminal end, source and UTC labels, schedule and timezone versions |
| Exposure | Both instruments, prior projects including Aplus, dates or unknowns, kind of knowledge, persons or roles exposed, conflicts, exceptions, prior consumption, independent disposition and successor record |
| Semantics | Ordered message key, quote condition and size, initial image, side updates, event and receiver clocks, uncertainty limits, monitor coverage, common ordering, finality, gap notice and correction behavior |
| Economics | Effective instrument terms, fees and carry, currency conversion, distinction between measured terms and modeled costs, mapping to G0 and unsupported cases |
| Safeguards | Custodian, independent reviewer, read allowlist, denied routes, one-use procedure, preflight and incident receipts, deadlines, resource ceilings, outcome disclosure limits and applicable digest references |
| Disposition | Date, decision version, D and Q, first unmet proof, affected instruments, intervals and accounts, retained objections, authorized next action or stop |

A completed questionnaire is evidence for review only. It is never an executable permission or a reason to ignore a standing restriction.
