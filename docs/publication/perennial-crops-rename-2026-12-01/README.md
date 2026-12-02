# Perennial Crops — 1 December 2026

John selected **PERENNIAL CROPS** for the existing category. This replaces the
working label Perennials & Mushrooms; the intermediate Perennials etc. proposal
was never installed. No PDF was rebuilt, overwritten or published.

## Saved scope

[SAVE-RECEIPT.json](SAVE-RECEIPT.json) records all 14 changed source files, their
preceding/current fingerprints and three complete backup transactions:

- Shared navigation group key and rotation display label.
- Category fields for Globe Artichoke, Jerusalem Artichoke, Asparagus, Mushroom
  and Rhubarb; their names, stable keys and group membership are unchanged.
- Book contents family heading; the existing `perennials-mushrooms` ID remains.
- Live family themes and vegetable palettes, plus the staged accepted palette.
  All colour values are unchanged.
- Current Rotation & planning and one-page Appendix copy. Only the category
  name changed; the Appendix still explains that mushrooms use a prepared medium.
- The working 30 November index builder's displayed term and generated-report
  wording. Its stable `perennials-and-mushrooms` entry ID is retained.

Data uses title case **Perennial Crops**; category headers render in capitals.
The index uses **Perennial crops**. Historical proofs, generated manifests,
approvals, source notes and frozen comparison material retain their original names.

The source/category dependencies of three previously current saved body layouts
(both artichokes and Rhubarb) were updated after verifying that their full resolved
layout choices remain identical. Asparagus and Mushroom already had stale source
dependencies and were not rebased. No approval, lock, body value, output checksum
or unrelated dependency was changed.

## Next requested PDF refresh

The accepted 170-page set still shows the old label. Use it as the baseline for
separate revised outputs, retaining all approved rendering corrections. Update
the ten guide-page category headings (8–13, 64–65 and 78–79), Rotation 142–143,
Appendix 165 and the index term within 166–169. Check actual index wrapping and
links at that time. Contents metadata is synchronised, but the book's A–Z contents
has no separate perennial subsection to restore.

Do not rerun the obsolete flattened palette pass or a historical complete-book
assembler: those frozen page maps describe the old PDFs. The current corrected
assembler reuses hash-bound accepted pages; it will require revised component
inputs when John requests a new full set.

## Validation

[CHECKS.json](CHECKS.json) records:

- Shared integrity, seven-group/four-stage mapping and all seven rotation tests pass.
- Book-copy check passes for both editions.
- Print application TypeScript/production build passes, with the existing chunk-size warning.
- Print routine tests: 41 pass; two existing failures concern stale pagination and
  Mushroom's saved layout. Both were confirmed against the exact preceding data;
  no historical signatures were renewed to suppress them.
- Website production build passes (52 routes), TypeScript passes, and all 16
  projection/calendar tests pass. No website deployment occurred.
- Working index Python syntax and group/theme/copy links pass.
- Both approved PDFs, their working copies and 12 frozen build/check snapshots
  retain their approval checksums. All 14 exact preceding source files are verified
  in the backup transactions. All other crop/Troubles records and the manifest
  remain byte-identical.

No PDF fit/visual review is claimed for this source-only change. Such checks belong
to the next requested proof. There is no new app/schema feature or new advice.

## Recovery

The receipt lists the three exact backup directories under the shared
`hackriculture-data/backups/admin/` folder. Each `transaction.json` maps its backup
to the original path (print-owned paths are relative to the shared data root).
The [prepared plan](PLAN.json) records the expected pre-edit fingerprints.

If rollback is requested, first preserve any subsequent edits and compare current
files with the receipt's after hashes. Restore the coordinated set from the
immediately preceding bytes; do not restore the whole checkout. Refresh only the
affected generated data through the supported helper and repeat the group,
book-copy and preservation checks. Approved PDFs need no restoration because
they were never changed. The guarded [apply script](apply.mjs) is consumed and
refuses to run again; do not delete its receipt to replay it.
