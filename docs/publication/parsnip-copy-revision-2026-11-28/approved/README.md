# Parsnip introduction — 28 November 2026

Revision 2 incorporates John’s punctuation correction: a semicolon replaces the comma and em dash. The original proof, recipe and receipt remain in `revision-1/`. John requested the exact replacement below. [Revised opening page, folio 70](../../../output/pdf/parsnip-copy-revision-2026-11-28/Vegetable-Guru-Parsnip-Review.pdf).

> Deep, humus-rich, stone-free ground gives the best roots; ideally improved with compost or well-rotted manure the previous year rather than right before sowing.

The rest of the printed introduction is unchanged. It still occupies five lines at the existing 9 pt type size, with 6.465 pt clearance above Quick facts. Every rendered pixel outside the introduction is identical to the current official source. The revised page was visually checked alone and in its facing spread with folio 71. [CHECKS.json](CHECKS.json) records exact text, pixel and both-unit introduction-mapping checks. This introduction contains no measurements and is identical in both units.

[COPY.json](COPY.json) binds the requested sentence and complete print/canonical/working-copy replacements. [build.py](build.py) reproduces the bounded native-PDF derivative; [LIBRARY.json](LIBRARY.json) identifies saved review version 1.

## Source changes

The first consumed [save.mts](save.mts) transaction, bound to the recipe retained in `revision-1/`, updates `parsnip.introduction` and the corresponding `.intro` expected/proposed pair in `src/print/book/workingCopy.ts`. Full canonical text retains the harvesting, winter-storage and spring-growth guidance and all other material. No introduction extract exists for Parsnip; other extract/layout metadata, signatures, locks and historical approvals remain intact and correctly stale where affected.

The same transaction records John's explicit approval of the preceding Mushroom revision in its introduction-extract status/timestamp/attribution only. No Mushroom prose changes. [SAVE-RECEIPT.json](SAVE-RECEIPT.json) binds the two-record guarded save, exact prior-byte backups, schema and preservation checks. Do not repeat the consumed save.

The follow-up consumed [save-2.mts](save-2.mts) changes only the punctuation in the canonical introduction and expected/proposed working copy. [SAVE-RECEIPT-2.json](SAVE-RECEIPT-2.json) records its separate guarded single-record save and exact preceding-byte backup. No approval metadata changes in this follow-up.

John approved the corrected Parsnip page (revision 2) on 28 November 2026 (“Good - approved.”). [APPROVAL.json](APPROVAL.json) and the frozen `approved/` package bind its accepted proof and sources. No introduction extract exists; no further data-approval save is needed. Use this folio-70 derivative at the next approved-page assembly; the official full interior and supplier files remain unchanged.
