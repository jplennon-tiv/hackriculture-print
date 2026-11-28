# Turnip, Swede & Radish — two-page trial

28 November 2026, revision 2 — approved by John: “That's great - approved.” The exact corrected proof and its sources are frozen in approved/ and bound by APPROVAL.json. Full-interior integration remains pending.

[Download the two-page proof](../../../output/pdf/turnip-swede-radish-two-page-layout-2026-11-28/Vegetable-Guru-Turnip-Swede-Radish-Two-Page-Trial.pdf).

All 11 entries are retained, five on the opener and six on the continuation, reducing the group from three pages to two. Black Rot and Turnip Mosaic Virus occupy the second page’s right column. Bolting Winter Radish moves to the first page below Boron Deficiency / Brown Heart. On page two Soft Rot passes Caterpillars; they have equal priority ranks. Bolting passes Cabbage Root Fly by two rank points. All other relative ordering is unchanged and no entry moves more than one page.

Native copy, font sizes, line wrapping, full illustrations at their existing sizes, 6 pt entry gaps, category headings, featured panels and folios are preserved. Both navigation stickers now read “Page x of 2”. Header-decoration fragments inherited by moved entries are removed, with their native separator rules restored. The entries have no artwork/text collisions or footer overlaps. John spotted a clipped oval in revision 1; revision 2 restores the original continuous curve below the header crop. HEADER-FIX-CHECKS.json verifies unchanged page 1, changes confined to the small header area on page 2, and restored oval pixels matching the source. The corrected page was visually inspected. Revision 1 is retained in revision-01-clipped-header/. The minimum region-to-footer clearance is 6.973 pt; this includes the tall winter-radish drawing rather than just its text.

The builder verifies every source glyph, font, colour, size and relative position in each moved entry, plus page-wide body totals to catch hidden duplication or lost text. All 11 IDENTIFICATION blocks remain. CHECKS.json records exact source/output hashes and placement checks; PLAN.json records the new columns. SOURCE-PRIORITY.json is a read-only snapshot of canonical ranks. LIBRARY.json records the corrected proof, version 1.

Folios 142–143 are provisional. This approved layout saves one further page beyond the four already saved by Brassica, Celery, Onion & Leek and Spinach. Reconcile cumulative folios, page parity, mirrored margins, contents and references in the next complete assembly. Canonical data, the consolidated 47-page baseline, the official full interior and ordered printer files remain unchanged.

## Rebuild

Run `build.py` with the project Python runtime. It reads the current 47-page review baseline and its checks, historical TROUBLES-REFLOW geometry, the pure native-region/overlay helpers from the Brassica builder, matrix multiplication from the approved header builder, and the retained Lilita/Nunito font sources. It does not execute historical installers. The proof uses native PDF typography and needs no image regeneration.
