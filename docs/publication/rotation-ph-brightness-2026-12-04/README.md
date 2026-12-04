# Remaining photograph brightness — Rotation and pH

4 December 2026. Approved by John with “Much better - changes approved.” [Exact approval](APPROVAL.json). Full-book integration remains pending. John says the photograph-size changes are complete and requested a little brightening of these three remaining pictures.

[Two-page photo review — Rotation 143, then pH 144](../../../output/pdf/rotation-ph-brightness-2026-12-04/Vegetable-Guru-Remaining-Photo-Brightness-Review.pdf) · [Rotation facing spread](../../../output/pdf/rotation-ph-brightness-2026-12-04/Rotation-Facing-Spread.pdf) · [pH facing spread](../../../output/pdf/rotation-ph-brightness-2026-12-04/pH-Facing-Spread.pdf) · [Sources, checks and exact hashes](REVIEW.json).

## Images and copy

- Rotation & planning, folio 143: [lightened kale thumbnail](assets/Kale-Lightened.png), retaining its 19.05 mm square frame, existing position and cool early-winter colour.
- Testing and adjusting pH, folio 144: [lightened soil-testing picture](assets/Soil-Test-Lightened.png) and [lightened lime application](assets/Applying-Lime-Lightened.png), in the exact original frames.

The built-in image_gen tool made modest shadow/midtone lifts from the approved original sources. Original pictures remain intact. [Full prompts](IMAGE-EDIT-PROMPTS.txt) and edited/source hashes are saved. The results were visually compared with the originals for framing, plant and tool detail, the test-card swatches and lime application. These are generative edits, not pixel-identical numerical exposure transforms. The kale retains the Rotation PDF’s existing RGB workflow; the two pH images use CMYK preparation under the retained ISO Coated v2 300% profile, without downsampling.

The Rotation refresh also carries forward John’s **previously requested 1 December wording**, read directly from the owning copy.json: **Main vegetable families**, **Perennial Crops**, and **“The table shows one practical way to fit the six rotating groups into the four traditional blocks.”** Both Rotation pages are prepared so this image revision cannot overwrite those saved corrections later. Compared with the November baseline, these are the only word changes. The original five photograph positions/crops and the layout remain; no Appendix line was added. The pH text is entirely unchanged.

## Components for the next assembly

| Printed folio | Physical page after the preliminary leaf | Component |
| --- | --- | --- |
| 142 | 144 | [Rotation first page — saved heading/category wording](../../../output/pdf/rotation-ph-brightness-2026-12-04/Vegetable-Guru-Rotation-Planning-142.pdf) |
| 143 | 145 | [Rotation second page — saved wording and brighter kale](../../../output/pdf/rotation-ph-brightness-2026-12-04/Vegetable-Guru-Rotation-Planning-143.pdf) |
| 144 | 146 | [Testing and adjusting pH — brighter photographs](../../../output/pdf/rotation-ph-brightness-2026-12-04/Vegetable-Guru-Testing-and-Adjusting-pH.pdf) |

Include these three approved components, retaining the exact hashes in APPROVAL.json, in the next authorised full-book assembly. This supersedes the unbuilt 1 December Rotation components, not the frozen November masters. Do not revert to the old Rotation wording or apply the brightness adjustment twice. Neither the complete book nor Kindle files have been rebuilt; no supplier upload or order.

## Checks and rebuild

The actual pages and both physical facing spreads were rendered and visually inspected. All image frames are unchanged. Pixel comparison shows no changes outside the targeted photographs relative to the current-wording Rotation control and the pH baseline. Native text-showing commands are identical for both brightness edits. The Rotation source renderer reports no layout violations, with the same content bottoms (217.55 and 218.23 mm). Extracted Rotation copy matches only the saved author-requested wording changes. The complete approved interior hash is unchanged.

Run `build.py` using the bundled Python runtime (ReportLab, pypdf, pypdfium2, Pillow and numpy) and Ghostscript. It imports the retained Rotation renderer without running its historical main/assembler, redirects its output to this revision, and verifies the exact input hashes. No old output or source manifest is overwritten. It refuses to run after APPROVAL.json exists; create a separate revision for later changes.

Back up this documentation/assets folder and the corresponding ignored output folder externally. Source originals, prior approvals and the approved Supports components are retained. No off-device backup is claimed.
