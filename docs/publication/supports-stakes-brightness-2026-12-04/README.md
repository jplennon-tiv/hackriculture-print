# Supports — Stakes, cages and wind

4 December 2026. Approved by John with “That’s good - approved.” [Exact approval](APPROVAL.json). Full-book integration remains pending.

[Revised page](../../../output/pdf/supports-stakes-brightness-2026-12-04/Vegetable-Guru-Supports-Stakes-Cages-and-Wind.pdf) · [Updated facing spread](../../../output/pdf/supports-stakes-brightness-2026-12-04/Supports-Updated-Facing-Spread.pdf) · [Exact files, sources and checks](REVIEW.json).

Logical folio **159**, physical page **161** after the approved preliminary leaf. It faces John’s newly approved [Beans and peas component](../supports-widths-brightness-2026-12-04/APPROVAL.json), which is unchanged. This measurement-free page is suitable for both print editions; no Kindle work.

## Requested changes

The bottom bracing photograph is now **59.85 mm wide**, exactly from x = 48.045 pt to 217.703 pt, matching the outside edges of the image pair above. Its full view is retained with proportional enlargement. The caption and existing windbreak box move **7.96 mm down** to accommodate the extra height. Other text positions and all type sizes stay unchanged.

Images **3, 4 and 5** have gentle brightness lifts. Images **1 and 2** are retained exactly, verified by pixel comparison of the rendered PDFs. All original words, captions, font encodings and PDF text-showing commands match the baseline. No rendered pixels change outside the three edited photo areas, lower caption and moved windbreak box. The original paper, rules and unchanged photographs remain in the original encoded CMYK plate; the existing windbreak graphic is reused intact.

## Saved image edits

The built-in image_gen tool edited the exact approved image sources. Full prompts are saved in [IMAGE-EDIT-PROMPTS.txt](IMAGE-EDIT-PROMPTS.txt); source/edited hashes and provenance are in REVIEW.json. These are generative brightness edits, not pixel-identical numerical exposure adjustments. Each result was visually compared with its original for structure, framing, plants, cage wires, bracing and background. Original images are untouched.

- [Image 3: forming the cage](assets/03-Form-Cage-Lightened.png)
- [Image 4: tomato in its cage](assets/04-Tomato-Cage-Lightened.png)
- [Image 5: braced pea frame](assets/05-Braced-Frame-Lightened.png)

The separate RGB edits are retained as working assets; the print PDF uses CMYK preparation with the existing ISO Coated v2 300% profile, without downsampling.

## Rebuild, checks and next action

`build.py` uses the bundled Python runtime (pypdf, pypdfium2, numpy and ReportLab) and Ghostscript. It reads the extracted 30 November baseline folio 159 and the approved folio 158 component from `output/pdf/supports-widths-brightness-2026-12-04/`, verifies their hashes, and writes only this revision’s output folder. It refuses to run after APPROVAL.json exists; create a new revision after approval. The original complete interior hash was verified unchanged.

The actual page and updated facing spread were rendered and visually inspected. No text overlap, missing support parts or obstructed footer was found. Use the exact approved page hash in APPROVAL.json for the next authorised full-book assembly. This is not a supplier upload or order. Add this documentation/assets folder and the corresponding output folder to the external backup; no off-device copy is claimed.
