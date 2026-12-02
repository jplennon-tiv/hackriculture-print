# Seven growing groups: complete interior assembly

**30 November status:** This dated candidate is preserved for comparison. Its annual/perennial split is superseded by the [staged A–Z rollback](../../interior-revisions-2026-11-30/README.md). No refreshed PDF has been requested or produced; use the new working sources for the next authorised refresh.

This isolated candidate implements the authorised seven-group scheme, preserving the official 174-page print file, the ordered Bookvault files, and the preceding verified 170-page candidate. It does not promote an edition or upload to a supplier.

## Structure

| Material | Final folios |
|---|---:|
| Opening pages and Guides divider | 1–7 |
| Annual vegetable guides, alphabetical, 39 pairs | 8–85 |
| Perennials & mushrooms, alphabetical, 5 pairs | 86–95 |
| Retained blank | 96 |
| Troubles divider and 41 approved Troubles pages | 97–138 |
| Techniques divider and body | 139–164 |
| Replacement Rotation & planning | 142–143 |
| Approved Organic pest control | 161 |
| Expanded Appendix | 165–167 |
| Index | 168–171 |
| Final blank | 172 |

The permanent/mushroom block is Artichoke, Globe; Artichoke, Jerusalem; Asparagus; Mushroom; Rhubarb. All 44 guide pairs retain their original even/odd facing arrangement and physical gutters. `GUIDE-ORDER.json` is the one-to-one source/final folio map.

## Components and scope

The baseline is `output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf`, SHA256 `b7406140e4ad2e4032704c6a42186c5f96f105bb8a12fdbf7cf46c1e88d3bd8d`.

The palette agent supplies 129 pages in baseline order: guides 8–95, then Troubles 98–138. Root supplies a separate native Oriental Leaves note page, replacing its baseline 68 component before the new folio 60 is applied. The explanation agent supplies two Rotation and three Appendix pages. This assembly owns contents 2–3, Guides divider 7, updated guide folios, two printed greenhouse references, the four-page index, all digital navigation, and the complete 172-page PDFs.

The seven-group scheme is authorised; new colour/layout presentation and explanatory copy remain a review candidate until John approves. Previously approved crop and Troubles advice remains approved. No photographic DPI uplift or photographic colour correction is performed; those remain deferred to the print-proof review.

## Rebuild order

Use the configured local Python runtime. All large PDF outputs belong in ignored `output/pdf/group-rotation-revision-2026-11-29/`.

1. `navigation/build-native-contents.swift`, using `swift -module-cache-path /tmp/vg-group-swift-cache …`, then `navigation/build.py`.
2. `index/build_index.py`, then `check-navigation.py`.
3. Confirm frozen palette, root Oriental override, and explanation component receipts.
4. `build-explanation-links.py`, then `build-body.py`.
5. `assemble.py`, then `verify-and-render.py`.
6. Inspect all full-book contact sheets and enlarged changed spreads; record `VISUAL-REVIEW.json`.
7. `build-browsing.py`, then `build-changed-review.py`.
8. Inspect representative browsing output; record final delivery checks and hashes.

`build-body.py --test-baseline` is an isolated test of bounded native footer/reference replacement, without claiming that the old colours are the revised candidate. Its 89 pages passed retained-glyph verification. TEST-prefixed outputs are not delivery files.

## Validation records

- `NAVIGATION-CHECKS.json`: all 433 index rectangles and 134 contents/divider rectangles checked against actual native glyphs; every prior 313 index entry and 36 see-reference retained; one subsection entry added.
- `BODY-CHECKS.json`: native retained glyph positions/font/colour unchanged outside 90 bounded number replacements; original guide parity retained.
- `SOURCE-LEDGER.json` and `PAGE-MAP.json`: exact selected component sources, hashes, source-page indices and final folios.
- `ASSEMBLY-CHECKS.json`: full 172 pages, 33 bound optional-content groups, text identity, digital targets and protected hashes.
- `RESOURCE-CHECKS.json`: every selected image stream, embedded displayed fonts, all 218 Troubles entries and 215 FIX paragraphs, approved crop wording, headers and bounds.
- `VISUAL-REVIEW.json`: actual full-book and enlarged-page inspection.
- `BROWSING-CHECKS.json`: native text, links and layers preserved while review photographs are compressed; transparent palette masks remain lossless.
- `CHANGED-REVIEW-CHECKS.json`: all 142 changed pages with original folio labels; links to omitted unchanged pages disabled and logged.

The full candidate is the authoritative review source. The smaller browsing and changed-pages copies are review derivatives, not printer files. The complete final hashes and exact deliverables are recorded in `DELIVERY.json`. The 172-page source-quality candidate, smaller full browsing copy and 142-page all-changes review pass the required checks.

The independent guide review caught old terminal-dot accents after the first assembly. The exact preceding working PDFs and review records are preserved under `pre-title-accent-correction/` in the output and assembly directories. The final rendered delta proves only 44 bounded title-dot regions differ; all other page pixels are identical to the version already inspected. The final browsing copy preserves its predecessor’s review image streams byte-for-byte while its native paint instructions exactly match the corrected full PDF. See `TITLE-ACCENT-DELTA-CHECKS.json` and `BROWSING-APPEARANCE-CHECKS.json`.
