# Final print review · 4 December 2026

Traditional and Metric interiors are ready for John’s final review. Each is 185 × 240 mm, 172 physical pages, with two unnumbered preliminary pages and unchanged printed folios 1–170. Each retains 677 internal links, 89 bookmarks and 37 layer controls. This is a review set, not a supplier release.

- [Traditional review copy](../../../output/pdf/final-review-2026-12-04/The-Vegetable-Guru-Traditional-Final-Review-2026-12-04-Browsing.pdf) — 246.2 MB.
- [Traditional full-quality interior](../../../output/pdf/final-review-2026-12-04/The-Vegetable-Guru-Traditional-Final-Review-2026-12-04.pdf) — 1183.9 MB.
- [Metric review copy](../../../output/pdf/final-review-2026-12-04/The-Vegetable-Guru-Metric-Final-Review-2026-12-04-Browsing.pdf) — 250.5 MB.
- [Metric full-quality interior](../../../output/pdf/final-review-2026-12-04/The-Vegetable-Guru-Metric-Final-Review-2026-12-04.pdf) — 1188.1 MB.

The approved corrections, selected photograph treatments, Tumbling Tom addition, Perennial Crops labels, revised turf title and contents/index changes are integrated. The Metric edition carries the corresponding stored measurement values, including °C and the 15 cm fence-diagram label. Both title leaves identify their edition. The seaweed page uses its separately approved unit-specific component. Two residual dual-unit Troubles phrases at 118 and 121 now select the appropriate half of the existing pair.

The full-quality files retain the selected image data. Recursive placement checks find no stored image sampling below 299.5 ppi. Guides 7 and Troubles 97 retain the approved conventional enlargement and original blur; upsampled pixels do not imply newly recovered optical detail.

Checks cover every page’s text preservation, geometry, blanks, navigation, Metric imperial-unit residuals, browsing-text equality and image placement. PDFium pixel comparisons on all adapted pages find no changes outside the intended text regions. Targeted visual inspections cover the opening, latest corrected Techniques pages, index, the 12 constrained Metric layouts, Asparagus 13 and fence 161. Detailed evidence and hashes are in [DELIVERY.json](DELIVERY.json) and the edition check reports.

## Rebuilding

Use the supplied scripts from the project root with the primary Python runtime (pypdf, pdfplumber, Pillow, NumPy, pdfium) and the cached PyMuPDF runtime identified in verify.py. Swift/CoreText loads the existing public Nunito Sans variable font; no replacement font is downloaded. Preserve this review set before a subsequent revision: set fresh output/scratch paths in prepare.py and a new documentation folder. Run fonts.swift, prepare.py, plan.py, layout.py; ensure LAYOUT-ISSUES is empty; then build.py for Traditional and Metric, browsing.py for each, and verify.py after each browsing job completes. The supplied build.py includes the corrected Metric plain title label. Intermediate TEXT-MAP is regenerated in ignored tmp; do not commit that 110 MB file. Build/check scripts and small manifests are durable here; generated books remain in ignored output.

The original full-book/source hashes are frozen in SOURCES.json. EDIT-PLAN and LAYOUT preserve the exact native selections and source-linked replacements. No generator-wide regeneration or approved-prose rewrite is involved. Source font, helper scripts, the approved component PDFs, this documentation and the four delivered PDFs should be included in the next external backup.

## Remaining work

Await John’s final review. Binding-specific paperback/hardback covers, supplier bleed/colour/spine preflight and uploads/orders remain separate. Gloss and £15.99 paperback / £18.99 hardback decisions stand. Nielsen and Kindle review outcomes were not checked in this build.
