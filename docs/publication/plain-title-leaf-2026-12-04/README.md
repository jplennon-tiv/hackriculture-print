# Plain text title leaf · 4 December 2026

John requested a plain text title before the photographic title, modelled on the successful Kindle version, with a completely blank reverse so the photographic title is one page turn later.

**John approved this exact opening on 4 December 2026:** “Perfect - approved.” [Approval and verified file hashes](APPROVAL.json). The title leaf and blank reverse are ready for the next interior assembly. It uses a white page, the existing Lilita One/Nunito Sans fonts, the Kindle title hierarchy and publication details, and the approved 2026 copyright. It omits the ebook ISBN. No gardening text or shared JSON is changed.

## Files

- [Three-page opening review](../../../output/pdf/plain-title-leaf-2026-12-04/Vegetable-Guru-New-Opening-Three-Page-Review.pdf): new text title, blank reverse, approved photographic title.
- [Two-page insertion component](../../../output/pdf/plain-title-leaf-2026-12-04/Vegetable-Guru-Plain-Title-and-Blank-Reverse.pdf): the exact new leaf for later assembly.
- [Text title preview](../../../output/pdf/plain-title-leaf-2026-12-04/opening-01.png).
- [Native PDF builder](build.py), [source/hash/layout checks](../../../output/pdf/plain-title-leaf-2026-12-04/CHECKS.json), and [assembly insertion plan](ASSEMBLY-INSERTION.json).

## Physical order and printed numbering

| Physical page in next assembly | Content | Printed page number |
| --- | --- | --- |
| 1, right/recto | New plain text title | None |
| 2, left/verso | Blank reverse | None |
| 3, right/recto | Approved photographic title | Existing logical page 1, undisplayed |
| 4 onwards | Existing contents and body | Existing numbering retained |

These two preliminary pages add one leaf: **170 → 172 physical pages**, before any later page-count changes. Every existing page moves by two physical positions, so all recto/verso placements and binding margins remain correct. Existing printed folios and printed contents/index references remain unchanged. At assembly, map logical page N to physical PDF page N+2, preserve/update navigation destinations and use PDF page labels to distinguish preliminary pages from the existing numbered sequence. Do not blindly renumber the body or add two to its printed references.

The full book has **not** been rebuilt. The approved 30 November interior remains frozen, and other approved corrections remain separate components awaiting the next assembly. The next supplier preparation must use the actual new total for Bookvault’s page count, print quote and spine template. No upload, account change, order or publication is authorised by this proof.

## Provenance and verification

The model is `OEBPS/copyright.xhtml` from the exact approved Traditional Kindle compact-layout-v6 EPUB. The new print page reuses its title, subtitle, author, Traditional edition label and “Published by Hackriculture in 2026” line. It uses the 2026 text-copyright statement and unchanged rights wording from current shared book copy, loaded through `readBookLayout` with a stable revision check. The Kindle ISBN is deliberately excluded. The build script validates source hashes and compares the inherited copy before drawing; it refuses to overwrite the review folder.

The photographed third page is the **approved 4 December title/copyright correction**, not the superseded placeholder version. Its native content stream and rendered pixels match exactly. All three fonts used on the new text page are embedded; text fits inside the 17 mm binding / 8 mm outer margins and established top/bottom safety. The blank reverse has no content stream, no text and a pure-white render. The new title was inspected in PDFium and Poppler renders. The actual blank-left/photo-right spread was rendered and inspected. Protected EPUB/photo hashes were rechecked.

This focused proof is the Traditional print edition. When the Metric print opening is prepared, reuse the treatment with the appropriate edition label; the same page-count and parity rules apply.
