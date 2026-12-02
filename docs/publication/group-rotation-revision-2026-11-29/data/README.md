# Seven-group data migration

29 November 2026. John authorised the grouping scheme and a complete review rebuild.
The migration is complete. New explanatory prose, colours and layouts are not
marked approved by these data checks.

## Current shared files

- `hackriculture-data/vegetable_groups.json`: seven display groups, all 44 exact
  existing crop display names, no omissions or duplicates.
- `hackriculture-data/growing_rotation.json`: stable group IDs, four stages,
  39 annual guides, five outside the annual cycle, nine default annual-family
  memberships and two mixed-guide qualifications.
- 35 canonical vegetable records: only `category` and the writer-owned
  `/category` attribution change. Existing names, keys, manifest order, complete
  advice, approvals, locks, signatures and unrelated audit fields are retained.
- `book-layout/contents.json`: seven family metadata blocks using the same IDs;
  all 44 crop entry objects/manual labels and all non-family copy are unchanged.

Palette tokens, rendered category labels, physical guide ordering, page copy and
folios belong to the print project. The website's separate presentation categories
are not rewritten or republished by this change. The video source checker can
read the new groups through the same existing navigation shape.

## Receipts and recovery

`SAVE-RECEIPT.json` records the canonical and unsupported-resource transactions,
before/after revisions, 35 category differences, preservation checks and exact
backup directories. `BOOK-SAVE-RECEIPT.json` records the separate guarded book
transaction. Each changed file has its exact immediately preceding bytes in
`hackriculture-data/backups/admin/`; the new rotation document records prior absence.
Do not rerun `apply-data.mjs`: its consumed receipt and original-input hashes
intentionally reject replay. `PROPOSAL.json` and `BOOK-PROPOSAL.json` are historical
migration inputs, not editable live masters.

To restore, stop writers and restore each transaction coherently from its journal,
including prior absence of `growing_rotation.json`. Match the book/schema and print
theme versions to the restored grouping and refresh canonical projections before
checking consumers. Do not install an old map over the new categories alone.

## Verification

- Full record schemas passed before the guarded canonical save.
- All non-category advice and metadata values, all unrelated audit leaves, all
  14 Troubles records and `records.json` were checked unchanged.
- Exact prior-byte backups for all 35 records and contents were verified.
- `node scripts/verify-data.mjs`: 44 vegetables, 14 Troubles, seven groups.
- `node scripts/check-growing-rotation.mjs`: category/navigation/book agreement,
  four stages, nine annual-family checks and both mixed-guide qualifications.
- `node --test lib/growing-rotation.test.mjs`: seven tests pass, including invalid
  duplicate/omitted crops, conflicting category labels, related-crop splits,
  duplicate family partitions, an incorrect shungiku stage and a broken rotation cycle.
- Print `node scripts/check-book-content.mjs`: both units pass with the 85
  existing content references. Print `node --test scripts/book-content.test.mjs`:
  all nine guarded save, rollback, preservation and renderer checks pass.

Checks use Node 24. Book-page composition and the new assembly are reviewed
separately; these checks do not assert that a PDF has been approved or printed.

## Saved body-layout linkage follow-up

The renderer includes `category` in its saved-layout dependency map. The initial
category migration therefore invalidated previously usable body-layout choices.
`LAYOUT-CATEGORY-AUDIT.json` compares each affected record with its exact
pre-migration backup. For 26 records every old source fingerprint, output checksum
and resolved layout was current, and every input except category was identical.

The normal AI-scoped guarded writer rebased only
`ai_print_layout.dependencies.category` for those 26, preserving layout values,
output checksums, renderer revisions, approval states/dates, locks and all other
dependencies. `LAYOUT-REBASE-RECEIPT.json` verifies the immediately preceding bytes
and identical body-layout results. No resolver rule was weakened, and the new
typography/colour design is not thereby approved. The rebase script is consumed.

Nine already-stale layouts remain untouched: Asparagus, Celeriac, Celery,
Florence Fennel, Garlic, Mushroom, Parsnip, Sweet Corn and Greenhouse Tomato.
Their pre-existing source differences are listed in the audit; they are not new
regrouping failures. In particular, Mushroom's introduction mismatch predates
this revision, so the old test assertion expecting no warning remains an existing
expectation issue. The affected Carrot draft-layout test now passes; all 26
saved body choices were checked against their pre-migration results.

## Troubles scope audit

`TROUBLES-GROUP-SCOPE-AUDIT.json` checks all 14 canonical and printed subjects,
all condition-level crop scopes and all 218 retained entries across 41 pages.
Only Celery Troubles spans two new groups: Celery is in Salads & Leafy Crops,
while Celeriac is in Roots & Onions. Its printed introduction and labels cover
both crops. Beetroot Troubles applies only to Beetroot; Leaf Beet is included
in Spinach Troubles, within the same salad group. Category changes do not extend
condition scope to unrelated crops. No advice was changed by this audit.
