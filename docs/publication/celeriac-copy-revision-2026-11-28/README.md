# Celeriac introduction — 28 November 2026

John requested an exact replacement for the sentence implying that celeriac requires some blanching/earthing-up. [Revised opening page, folio 38](../../../output/pdf/celeriac-copy-revision-2026-11-28/Vegetable-Guru-Celeriac-Review.pdf).

> Unlike celery, it doesn't require blanching and earthing-up, but Celeriac still needs a full season, a good start under cover and rich, moisture-retentive soil.

The full introduction remains five lines at the existing 9 pt type size. Its other wording is unchanged. Every rendered pixel outside the introduction is identical to the current official source. Quick facts, images, varieties, risks and all other layout remain untouched. The revised page was visually checked; [CHECKS.json](CHECKS.json) includes exact native text and pixel checks.

[COPY.json](COPY.json) binds the original and replacement sentence, complete print paragraph, and complete canonical introduction. [build.py](build.py) reproduces the single-page native-PDF derivative. [LIBRARY.json](LIBRARY.json) identifies the saved review version 0.

## Source changes

The consumed [save.mts](save.mts) transaction updates only `celeriac.introduction` in the source record, retaining the previous steady-watering instruction as a separate sentence and all other source detail. It also updates this crop's exact `.intro` expected/proposed pair in `src/print/book/workingCopy.ts`. Both unit routes are checked against the current source and exact requested display wording. No introduction extract exists; all other extract/layout metadata, signatures, locks and approvals remain intact and correctly stale where affected.

[SAVE-RECEIPT.json](SAVE-RECEIPT.json) records exact preceding-byte backups, both validated records and code fingerprints. The second record update is only the preceding Brussels Sprouts harvesting-extract approval (“Good - approved.”); no Sprouts copy changes. Do not repeat the transaction.

John approved this exact Celeriac page on 28 November 2026 (“Good - approved.”). [APPROVAL.json](APPROVAL.json) and the frozen `approved/` package bind the accepted proof and sources. No introduction extract exists for this crop, so the approval requires no further source-data transaction. Full-interior integration and supplier upload remain separate; the official PDF and all frozen earlier proofs are unchanged. Use this folio-38 derivative when next combining the approved vegetable-page changes.
