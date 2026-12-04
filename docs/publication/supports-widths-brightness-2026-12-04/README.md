# Supports — matched photograph widths and pea brightness

4 December 2026. Approved by John with “Thanks - approved.” [Exact approval](APPROVAL.json). Full-book integration remains pending.

[Revised page](../../../output/pdf/supports-widths-brightness-2026-12-04/Vegetable-Guru-Supports-Beans-and-Peas.pdf) · [Facing spread](../../../output/pdf/supports-widths-brightness-2026-12-04/Supports-Facing-Spread.pdf) · [Exact sources, hashes and checks](REVIEW.json).

Logical folio **158**, physical page **160** after the approved preliminary leaf. Faces logical 159 / physical 161. The page has no variable measurements and can serve both print editions. No Kindle changes.

The top photographs now both measure **63.03 mm wide**, matching the original wider bean-row photo. The lower pair both measure **47.93 mm wide**, retaining the pea-photo width and reducing the broad-bean photo. Original approved crops and proportions remain. The larger wigwam needs extra height; its text and the lower sections move down, with small spacing adjustments and unchanged type sizes. All words, captions, headings and native glyph commands are retained. The live fonts and colours come from the current approved page; cream and rules are reconstructed from its CMYK plate. Folio and page count are unchanged.

The three unchanged pictures use the approved high-resolution images from the 19 November photographic source, prepared for CMYK printing under ISO Coated v2 300% without downsampling. Effective resolution exceeds 490 ppi. This avoids enlarging the lower-resolution flattened image plate from the complete interior. All original sources are preserved.

## Pea photograph

[Lightened working image](assets/Pea-Net-Lightened.png) · [Full edit prompt](IMAGE-EDIT-PROMPT.txt). The built-in image_gen editing tool produced a modest brightness lift from the exact approved pea print crop. The original is retained in `../supports-photo-trial/remaining-canes-02/artwork/03-pea-net.jpg`. Visually checked against the original for the complete cane frame, open net, plants, paths and background. This is an AI image edit, not a pixel-identical numerical adjustment; John approved the exact placed result on 4 December. The generated RGB file is retained separately and the print component uses a CMYK preparation.

## Rebuild and next action

Run `build.py` with the bundled Python runtime (pypdf, ReportLab, pypdfium2), from any directory. Ghostscript and the saved ICC profile prepare the image-only source PDF. The build reads the extracted baseline pages in the output folder and the unchanged photographic source listed in REVIEW.json. It stops if APPROVAL.json exists; create a new revision after approval.

The page and facing spread have been visually checked, all extracted words and original text-showing commands compared, embedded font encodings and geometry checked, image widths/proportions/resolution measured, and the full approved interior hash verified unchanged. This is a focused proof, not a supplier-approved print file. Use the exact approved component hash in APPROVAL.json for the next authorised assembly. Add this documentation/assets folder and its output folder to the external backup; no off-device copy is claimed.
