# Guides and Troubles: restored soft focus

4 December 2026. John rejected the High Fidelity upscales of **Vegetable Guides 7** and **Vegetable Troubles 97** because they invented lines in the blurred backgrounds. He accepted the other five images; [exact partial approval](../remaining-upscayl-2026-12-04/APPROVAL-PARTIAL.json). The rejected two are retained for evidence and excluded from the active accepted-image map.

**Both corrected pages approved by John:** “These are much better - approved.” [Exact approval](APPROVAL.json). [Four-page comparison](../../../output/pdf/opener-soft-focus-correction-2026-12-04/Vegetable-Guru-Soft-Focus-Corrections-Review.pdf) · [Exact files and checks](REVIEW.json).

Both complete photographs were enlarged from the original PNGs using conventional **cubic interpolation, 3×**, with no AI, sharpening, denoising or extra blur. Thus no part of the rejected AI reconstruction survives. The original soft backgrounds and in-focus foreground information are retained. This adds pixels for output sampling; it does **not** recover photographic detail missing from the source. Delivered pixel density is 440.78 ppi for Guides and 435.21 ppi for Troubles, while original detail remains approximately 147/145 ppi.

The native content streams, text, font programs, optional layers, page boxes, crop and image placement were checked unchanged. The two whole pages, actual facing spreads and enlarged three-way comparisons were inspected. The earlier assessment missed the false background contours; John’s correction controls the selection.

## Review and integration

The PDF shows rejected/corrected full pages at actual size on A3, followed by original/rejected/corrected background details. Print at 100% for page-size judgement. Components are `output/pdf/opener-soft-focus-correction-2026-12-04/components/Vegetable-Guru-Vegetable-Guides-7-Soft-Focus-Corrected.pdf` and `Vegetable-Guru-Vegetable-Troubles-97-Soft-Focus-Corrected.pdf`. New clean image assets are under `images/` in the same directory.

Keep the accepted five images and the previously approved title. Use these two approved corrections in the next authorised assembly; do not use their rejected High Fidelity predecessors. On assembly, preserve edition-specific type, current approved navigation labels, links and page labels. Logical 7 and 97 remain rectos, physical 9 and 99 after the title leaf. The corrected image assets can serve both editions. No complete book, cover wrap or supplier file was rebuilt.

## Preservation

`enlarge.mjs`, `build-components.py`, `review.py`, `JOBS.json` and `REVIEW.json` preserve the exact process and source/output hashes. Scripts refuse to overwrite the existing image/component/review outputs; use a new dated revision for further changes. Do not rerun consumed previous scripts. Include this output directory and records in the external backup; no off-device copy is claimed. Originals, accepted five images and rejected trials are all retained separately.
