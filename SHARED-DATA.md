# Shared data

The [shared contract](../hackriculture-data/SHARED-DATA.md) is authoritative.
Use the [hackriculture-data skill](../hackriculture-data/.agents/skills/hackriculture-data/SKILL.md)
before data reads, edits, structural changes or recovery in current and future
sessions. Read the linked source directly if automatic discovery is unavailable.

| Resource | Location |
| --- | --- |
| 44 crop records | `../hackriculture-data/vegetables/<key>/<key>.json` |
| 14 trouble groups | `../hackriculture-data/troubles/<key>/<key>.json` |
| Stable record ordering | `../hackriculture-data/records.json` |
| 8 navigation groups | `../hackriculture-data/vegetable_groups.json` |
| Reader / revision-guarded writer | `../hackriculture-data/lib/records.mjs` |
| Disposable browser projections | `../hackriculture-data/generated/master/` |
| Exact prior-byte transaction backups | `../hackriculture-data/backups/admin/` |
| Website's separate editorial layer | `../hackriculture-data/website/` |
| Editable book opening/cover copy | `../hackriculture-data/book-layout/` |
| Book copy reader / guarded writer | `../hackriculture-data/lib/book-layout.mjs` |

Read with `readRecord` or `readCollection`; use `saveRecords` with required
`expectedRevision` and `actor` to save only complete changed records. Omitted keys
stay untouched; each supplied record replaces its previous contents. The editor
uses `/api/admin/save-records`, validating just submitted records. The old
`saveCollections` and `/api/admin/save` interfaces remain compatibility adapters
for existing complete-collection tools; new editing code must use record saves.
Preserve keyed objects, unknown fields, source prose, ranks, unit pairs, month
fragments, locks and manual edits. Every changed record gets exact preceding-byte
backup and leaf-level attribution. A stale revision rejects the save. Never edit
projections or recreate root/local aggregate masters. Vite refreshes projections
at startup/build and when records change.

AI scope defaults to `ai_` fields; John's explicitly authorised source corrections
use the admin-correction workflow with honest AI attribution. New copy cannot be
self-approved. Print dependency signatures detect source/manual changes; refresh
affected companions only after reviewing their meaning, not just their checksums.

On 28 November John explicitly supplied Asparagus heading/care copy and requested its source update. The [one-record guarded save](docs/publication/asparagus-copy-revision-2026-11-28/SAVE-RECEIPT.json) changes annual-care full/short text in both units and the two corresponding display extracts, preserving full-source qualifications, exact prior bytes and unrelated metadata. Edited extracts are source-linked drafts; the separate current-book proof awaits review. This is a bounded author-requested exception, not broader source-rewrite authority.

The current book-preparation task does not rewrite canonical gardening advice.
The completed 31 October exception saves exactly John’s 24 selected Troubles star
flags (two earlier Brassica flags plus 22 additions); potato slugs remain unstarred.
[Receipt and exact backup](docs/publication/troubles-rollout/STAR-SAVE-RECEIPT.json).
Ranks, advice and unknown fields are preserved. This is not wider editing authority.
The completed 3 November case-only correction changes 350 vegetable `troubles`
display-label keys across 44 records to sentence case, with proper names preserved.
[Receipt and exact backup](docs/publication/pest-title-case/SAVE-RECEIPT.json).
Advice, identities, selection, rank, nulls and order remain exact. Only the affected
layout dependency hash and its attribution/time are refreshed after semantic checks;
no layout approval, lock or selection is changed. Shared Troubles names remain intact.
The completed 5 November Runner Bean exception saves a researched, derived
climbing-bean yield per 10 ft single row and its provenance, as John explicitly
requested. [Receipt and exact backup](docs/publication/sowing-rollout/revisions/bean_runner/SAVE-RECEIPT.json).
Only `yield.by_variety.climbing.per_10_ft_row`, `metadata.yield_research` and
automatic leaf attribution change. The old approved layout and its source
signature remain preserved and correctly stale; the separate compact proof
is now [approved](docs/publication/sowing-rollout/revisions/bean_runner/APPROVAL.json). Do not refresh that historical approval or repeat this consumed save.
The completed 5 November Celery exception rounds trench-row spacing to **3 ft**
in three imperial source strings (`soil_facts[3]` full/short text and
`sowing_and_planting.row_spacing`). John explicitly retains **1 m** in metric,
preferring practical values independently in each unit. [Exact backup and receipt](docs/publication/sowing-rollout/revisions/celery/SAVE-RECEIPT.json).
All metric advice, block spacing, unknown fields, historical metadata and print
approval states remain unchanged. Affected companion source signatures remain
truthfully stale; the separate compact proof is now
[approved](docs/publication/sowing-rollout/revisions/celery/APPROVAL.json). Do not
repeat the consumed save or treat it as approval of old companion output.
On 6 November John approved single-row bulb counts for Garlic and Florence Fennel. A guarded two-record save added the qualified yield and its spacing evidence to each master. The prior layouts retain their historical signatures. [Garlic receipt](docs/publication/sowing-rollout/revisions/garlic_yield/SAVE-RECEIPT.json) · [Florence Fennel receipt](docs/publication/sowing-rollout/revisions/florence_fennel_yield/SAVE-RECEIPT.json).
On 10 November John explicitly requested two replacement Greenhouse Tomato Final
tips and matching icons in the core data. One guarded save revises care entry 1
(retaining gradual removal and healthy-foliage cautions), adds mulching entry 10
and updates the Final tips extract with his exact wording and pruning/mulching
icons. [Exact backup and receipt](docs/publication/sowing-rollout/revisions/tomato_greenhouse/SAVE-RECEIPT.json).
The changed extract is a source-linked draft. Other historical extract/layout
approvals and signatures are preserved, correctly stale where affected. The
variety catalogue/ranks remain unchanged; Red Alert is selected only in the
separate working proof. Do not repeat this consumed save.
Book-specific guide rewrites live in separate exact-source-checked working drafts
under `src/print/book/`. Opening and cover copy lives in the shared
[book-layout JSON folder](../hackriculture-data/book-layout/README.md), read by
`scripts/lib/book-content.mjs`. Use its dedicated revision-guarded writer for
AI/app changes; John may edit this folder directly and validate with
`npm run book:check`. Direct editor saves bypass automatic transaction backups.
The handover and preparation checkpoint identify approval status.
Standing authority for researched source corrections applies when that editorial
work is in scope, not automatically during layout or publication preparation.

Current shared print companions: source-linked `ai_print_extracts`, `ai_print_layout`,
`print_planting`, and Troubles `ai_print`/`ai_layout` or legacy `print_summary`.
These supplement full master advice. Approved/current outputs are reused without
AI; stale/draft outputs fall back or require explicit review mode. Measurements
bound to master paths resolve in the chosen unit system.

Website paragraphs and video productions are independent reviewed resources;
master corrections do not rewrite or republish them automatically. Keep sibling
folders together and check affected consumers only when their contract changes.

Cleanup policy (John, 24 September): Git holds historical source, scripts and
artwork. Old local backups may be pruned after successful transactions; retain the
latest rollback and any unresolved/prepared transaction. Do not accumulate whole
project, media or PDF backups. Future writes must still make exact-byte backups.
The latest [variety save receipt](docs/variety-review/SAVE-RECEIPT.json) identifies
the 43-list refresh and its exact-byte transactions. The
[onion receipt](docs/onion-planting/SAVE-RECEIPT.json) records the earlier
single-record correction. The earlier
[content-refinement receipt](docs/content-refinement/SAVE-RECEIPT.json) records
the 30 September 44-record transaction. Historical record metadata is provenance, not an instruction to
recreate removed review files.

John's 1 October variety policy retains the complete master catalogue, including
lower-priority entries for possible extended sheets. Rank and concise print
`short_text` do not replace full source advice. Print reads nested variety groups
recursively and uses the existing per-guide `variety_count`; duplicate names may
remain under different source groups but print once. See the
[source-linked decision ledger](../hackriculture-data/planning/variety-refresh/DECISIONS.json)
for revised ranks, evidence, provisional legacy entries and unresolved identities.
