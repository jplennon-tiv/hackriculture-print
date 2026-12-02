# Rendering defects and bounded comparison proofs — 30 November 2026

Status: **four example corrections accepted, 30 November 2026**. John authorised the wider correction sweep and asked about recovery. The accepted proofs are frozen in `output/pdf/interior-detail-fixes-2026-11-30/accepted-2026-11-30/`; the exact instruction and hashes are in [the sweep approval record](../interior-rendering-sweep-2026-11-30/APPROVAL.json). The [completed wider sweep](../interior-rendering-sweep-2026-11-30/README.md) now contains 129 separate corrected pages and comparison pairs. The historical four-page findings below describe the accepted foundation. No complete-book refresh or source-image overwrite occurred.

## Deliverables

All outputs are in:

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-detail-fixes-2026-11-30/`

- `Vegetable-Guru-Rendering-Comparison-Review.pdf`: 18-page landscape comparison
  pack. Four full-page pairs, all 18 raster-image placements on those pages, and
  six enlarged page-graphics pairs. Current review left; proposed correction right.
- `Vegetable-Guru-Jerusalem-Artichoke-Colour-Fix-Review.pdf`: folio 10.
- `Vegetable-Guru-Parsnip-Colour-Fix-Review.pdf`: folio 71.
- `Vegetable-Guru-Salsify-Scorzonera-Colour-Fix-Review.pdf`: folio 81.
- `Vegetable-Guru-Carrot-Parsnip-Troubles-Colour-Fix-Review.pdf`: folio 110.

These are RGB/transparency-preserving visual proofs, not a new Bookvault export.
Neither the complete 170-page review nor the official/ordered editions was changed.
No horticultural data, copy, pagination or text layout changed.

## Findings

The palette pass recoloured flattened CMYK backgrounds using RGB/opacity masks.
Its colour tolerances and one-pixel erosion left old antialias edges visible.
This explains the recurring panel outlines, pale botanical/planting-image fringes,
season-square backgrounds and some rule artefacts. Some original rule colours
were also hard-coded rather than mapped to the new palette.

The carrot-fly grub inset on folio 110 contains a checkerboard in the original
RGB artwork itself. The faint right-hand line comes from an obsolete 76-pixel
bleed strip moved inside the page by the margin adjustment, plus a subpixel sliver
of the original grey-green browser canvas beyond the paper rectangle. Old narrow strip
resources occur on 85 pages, but some are fully clipped; **85 is not a count of
confirmed visible line defects**.

Additional faults found in the sweep: old colours remain in some inactive
calendar blocks and Core Needs indicators, and pale fringes affect planting
illustrations and leaf/root illustrations in several other palettes. Semantic
calendar colours (notably harvest orange) must remain fixed; they are not
category accents to be remapped.

All 170 pages were visually screened at overview scale. All 129 recoloured pages
were structurally inventoried: 88 guide pages and 41 Troubles pages. Detailed
image checks sampled every category plus the reported problem regions.

| Palette | Recoloured pages |
| --- | ---: |
| Brassicas | 29 |
| Roots & Onions | 24 |
| Potato & Tomato Family | 20 |
| Salads & Leafy Crops | 19 |
| Cucumbers, Squash & Sweetcorn | 15 |
| Peas & Beans | 12 |
| Perennials & Mushrooms | 10 |

`AUDIT-FINDINGS.json` gives examples, exact category/folio coverage and limits.
`AUDIT-INVENTORY.json` records 1,026 crop candidates; these include clipped and
retained source resources and **are not 1,026 visible illustrations or defects**.
The overview revealed no additional missing photograph on the title,
introduction, dividers or Techniques pages. This is not pixel-level certification;
photographic brightness and DPI work remains deferred until the print review.

## Safe correction method

`build.py` is deliberately limited to four known folios. It extracts original
native background graphics from the pre-flattening source, changes vector
category fills before compositing, and retains the current page's native text.
Original illustration encoded colour streams are preserved. Original file assets
are never overwritten. Two tightly scoped PDF opacity changes are made:

1. Season symbols: remove the faint square/background while retaining the symbol.
2. Grub inset: remove neutral checkerboard background pixels inside the ring,
   protecting coloured/dark drawing strokes and a two-source-pixel guard.

Proper original compositing eliminates the cream halo around the carrot without
repainting its fronds. Recomposition from RGB may still look slightly different
from the flattened CMYK source; the pairs are for visual review of that difference.
The image-generation cleanup experiment altered the appearance too much and was
rejected. It is not installed or used in any proof.

The old narrow bleed strips are omitted from these review pages and the original
top-level canvas backdrop is matched to the new paper colour. Accepted panel
geometry remains. Separator colour is a 22% deep / 78% paper mix, shared by the
proof builder and the single new scoped table-row rule in `src/print/richVegetable.css`.
That CSS change alone does not repair the assembled full-book PDF.

Do not generalise this builder blindly: its old-category mapping is bounded to
the four checked sources; compacted Troubles pages can contain multiple clipped
source backgrounds. Resolve each source and preserve calendar semantics before
extending the method. Do not call `compress_identical_objects` with removal of
unreferenced objects here: it removed an ICC profile still used by images during
development, causing invisible artwork. The final proofs retain those resources.

## Backups and validation

`BACKUPS.json` records byte-identical copies of both complete review PDFs, the
carrot-fly PNG, all four season PNGs, and the CSS before this task. They live in
`backups-before-corrections/` beneath the output directory. The four original
RGB source pages are additionally saved there as
`Original-RGB-Source-Pages-10-71-81-111.pdf`.

`VERIFICATION.json` confirms source/backup hashes, all original illustration
streams, native font names, and every native text character's coordinates and
size. Geometry differences are zero on the four proofs. `CHECKS.json` records
exact proof hashes and the scope of PDF opacity changes. `IMAGE-REVIEW.json`
maps all comparison pairs to their current page and source image placement.

An intermediate trial that remapped harvest orange was caught during final
review; it is retained under `revisions/01-calendar-colour-check/` for traceability,
and is not the deliverable. The final trial preserves bright harvest orange.
The intermediate trial before removal of the final subpixel canvas-edge sliver
is retained under `revisions/02-source-edge-check/`.

## Resume

Wait for John's review of the comparison pack. Extend the verified correction
method only within his requested scope. Keep originals and show comparison pairs
for every subsequent image change. Do not refresh the complete book, upload to
Bookvault, promote an edition or revise gardening data without the relevant
instruction. Use `review.py` to regenerate the comparison/verification records
after any authorised change to the four proof PDFs.
