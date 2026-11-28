# Troubles header navigation — approved 26 November 2026

26 November 2026. John requested a first trial of category labels matching the
vegetable guides and page-within-group navigation replacing the repeated
“Vegetable troubles” sticker. He liked the solution and requested removal of
the second line: **use only “Page x of y”.** John then explicitly approved this
revised design: “Great - approved!” The [approval record](APPROVAL.json) binds the
exact posted version 1 PDF and frozen sources in `approved/`. It is now present on the [eight revised FIX proof pages](../troubles-fix-revision-2026-11-27/README.md); the other 39 pages and complete-book assembly remain pending.

[Seven-page comparison PDF](../../../output/pdf/troubles-header-navigation-trial-2026-11-26/Vegetable-Guru-Troubles-Header-Trial.pdf)
starts with current/proposed headers, then six full-size 185 × 240 mm pages:
Beetroot 102–103, Brassicas 104–105 and Turnip, Swede & Radish 142–143.
The latter two pairs are samples of six- and three-page groups respectively.

- Exact native 10 pt/900 category lettering and category colours are reused
  from current vegetable pages 24 (Root Crops) and 30 (Brassicas), at the same
  height and mirrored left margins.
- Titles retain every native glyph, size, colour and horizontal position;
  both title runs move down 6.5 pt (2.29 mm) to accommodate the category.
- The existing tilted sticker shape remains. Embedded Lilita type reads only
  “Page 1 of 2”, with the correct count on each sample, centred vertically.
  The second-line folio range has been removed at John's request.
- All crop listings, introductions, diagnostic illustrations, advice, highlights,
  footers and pagination are retained. No gardening content was edited.

`build.py` is an isolated, checksum-guarded PDF composition. It reuses the adopted
native interior, rather than rerunning the historical guide renderer. Native
category lettering, titles and new sticker type remain text, not raster lettering.
`six-trial-pages.pdf` retains the separate trial pages without the comparison sheet.
`CHECKS.json` records exact source/output identities and preservation checks.

All six pages retain identical body glyph positions, sizes and colours. Rendered
pixels from 55 pt below the top to the bottom of every page match the original
exactly. Every title glyph was additionally checked for the intended 6.5 pt shift.
The original comparison and all three facing spreads were visually reviewed for
fit. The revised comparison was also inspected; all six full-size pages differ
from the two-line version only inside the sticker. The first version is retained
under `revision-01-two-line/` and in the downloadable file's version history.
This trial uses the current Traditional-measurement edition and does not test or
change shared rendering code. It is not a printer upload file.

The official 174-page PDF, ordered Bookvault pair, archived previous edition and
deferred colour/DPI work remain unchanged. The selected wording is now the single
line. This is the approved header design for the Troubles section; the eight revised FIX pages now carry it in their separate proof, while applying it
to the other 39 pages and assembling the next complete interior remains pending.
