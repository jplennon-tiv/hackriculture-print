# Introduction — seated shed portrait · 4 December 2026

**Closed — 4 December 2026:** John chose the original tomato portrait and accepts the duplication on the rear cover. This replacement was not selected and must not be used in the next assembly. [Current corrected Introduction](../introduction-respectable-2026-12-04/README.md).

John requested replacement of the Introduction’s top-right tomato-harvest image, which duplicates a rear-cover picture, with the earlier image of him seated in front of the shed.

The exact retained image was found: **16, “A pause on the plot”**, one of the two thumbnails John selected and approved on 22 November. It is a previously generated photographic study, not a camera still. This revision reuses those existing pixels; no new image generation, retouching or brightness correction has been performed.

This larger-oval trial and its caption correction were prepared for review, then superseded by John’s decision to retain the tomatoes.

## Review files

- [Revised Introduction, logical page 5](../../../output/pdf/introduction-shed-photo-2026-12-04/Vegetable-Guru-Introduction-Seated-Shed-Review.pdf)
- [Page preview](../../../output/pdf/introduction-shed-photo-2026-12-04/introduction-preview.png)
- [Actual facing blank/Introduction spread](../../../output/pdf/introduction-shed-photo-2026-12-04/Facing-Blank-and-Introduction-Review.pdf)
- [Native PDF builder](build.py), [exact output hashes and checks](../../../output/pdf/introduction-shed-photo-2026-12-04/CHECKS.json), [staged replacement record](STAGED-SWAP.json)

Do not assemble this unselected component. It was designed to replace **logical page 5**, which becomes **physical PDF page 7** after the approved preliminary title leaf. Printed folio 5, all body text, sign-off, font sizes, text positions, page geometry, the lower 1991 photograph and the two original oval boundaries are unchanged. The same measurement-neutral Introduction can serve both print editions.

The old top caption, “Still from the author’s / YouTube channel 2026”, is replaced by **“A pause on the plot”** in the existing native font and caption position. This avoids falsely describing the reused study as a video still. The lower photograph’s caption is unchanged.

## Exact source and limits

The portrait is [the retained 623 × 623 PNG](../overnight-2026-11-19/openings/page-7-thumbnail-review/thumbnails/16-a-pause-on-the-plot.png), hash `06c91e0c4e76a39d48e3b45e8a96b2c83e163c4187f6d6f7f646f0a30f50eaf0`. Its origin and selection are recorded in the [22 November selection](../overnight-2026-11-19/openings/page-7-thumbnail-review/SELECTION.json) and [approved two-thumbnail page](../overnight-2026-11-19/openings/page-7-thumbnail-review/two-thumbnail-proof/APPROVAL.json).

For the existing upper-right oval, the square image is placed at x=100 mm, y=−4 mm, width=height=98 mm, without stretching. Its effective sampling is approximately **161 ppi**. It was originally used at 29 mm; this larger use would have needed a sharpness/resolution assessment. That follow-up is cancelled because this replacement was not selected. Do not describe enlargement as recovered original detail.

The current approved 170-page interior supplies the exact active image encodings and folio-5 reference. The seven-layer 25 November Introduction master supplies the native document structure; its drawing operations match the current page. The lower garden photograph’s encoded bytes remain identical. The new portrait remains a separate embedded image under the existing vector clip. The portrait layer is renamed to “02 Seated shed portrait”.

## Checks and preservation

The entire Introduction text matches the current approved folio 5 except for the corrected portrait caption. A 144 dpi before/after comparison finds changes only in the upper portrait/caption area; all remaining pixels match. Source hashes were checked before and after. The seven-layer edited page is copied into a clean document graph, preserving its current resources and layer controls; rendered pixels are unchanged by that size reduction. The actual page and facing spread were inspected, including an independent Poppler render of the final PDF.

The approved complete interior, prior Introduction versions, original thumbnail, submitted Kindle books and rear cover are untouched. No whole-book rebuild, upload, order, colour adjustment or supplier preflight has been performed. Shared `book-layout/introduction.json` is the retired welcome composition and is not this page’s source; no shared gardening or book-copy JSON was edited.
