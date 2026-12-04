# Title photograph: Upscayl trial

4 December 2026. John requested Upscayl setup and a before/after trial on the photographic title page. **High Fidelity approved by John; remaining uplifts authorised.** [Exact approval](APPROVAL.json). The Standard alternate is retained but not selected.

[Four-page comparison](../../../output/pdf/title-upscayl-trial-2026-12-04/Vegetable-Guru-Title-Upscayl-Models-Comparison.pdf) · [Exact files, settings and checks](REVIEW.json).

Pages 1–2 compare the original with **High Fidelity 2x**; pages 3–4 compare it with **Upscayl Standard 2x**. Each pair has an actual-size title-page comparison on A3 landscape followed by enlarged face, leaves and wheelbarrow crops. Print the first/third sheets at 100%, without Fit, for true book-size judgement.

The input is the retained lossless **1101 × 1428** photograph, separate from the PDF lettering. Both variants are **2202 × 2856**, giving **302.26 ppi** in the existing placement. Upscayl uses its named 4x model then internally resizes to the requested 2x output, exactly as its desktop route does. There is no double-upscale or separate face-recovery pass.

Upscayl **2.15.0** is installed at `/Applications/Upscayl.app` from its official GitHub release. Signature and Apple notarisation checks passed. The desktop wizard is complete and optional Help Improve Upscayl was disabled. The app is left with the original photo loaded, High Fidelity selected, 2x scale, and the trial output folder. Its completed before/after slider is available. The desktop result and directly invoked bundled-engine High Fidelity result have identical RGB pixels.

## Judgement and preservation

High Fidelity is the gentler result, but both variants visibly smooth some skin, beard and foliage texture. Standard makes the face especially simplified. Neither is automatically a photographic improvement merely because it exceeds 300 ppi. John approved the gentler High Fidelity result with “Looks good enough to me - approved” and requested the remaining uplifts by the same method. Use its title component in the next authorised assembly.

All native lettering, fonts, seven layers, shading, pale oval, edition wording, 2026 copyright and removed ISBN placeholder are preserved. Text/content streams and font programs match exactly. Only the background image resource changes. The new plain title leaf still places this photographic page at physical 3, facing its blank reverse; that geometry was checked. Both complete trial pages and detail sheets were visually inspected. The combined four-page PDF matches those checked sheets in rendered pixels and text.

## Repeating this test

In Upscayl: select `output/pdf/title-upscayl-trial-2026-12-04/input/Title-Photograph-Original.png`; choose **High Fidelity** or **Upscayl Standard**, set **Image Scale 2x**, leave **Double Upscayl off**, select the sibling `upscaled` output directory and export **PNG**. No cloud service or payment is needed for this installed local run.

For an exact automated rerun, the bundled engine was invoked with `-s 2 -m /Applications/Upscayl.app/Contents/Resources/models -n high-fidelity-4x -f png -c 0`, or `-n upscayl-standard-4x`, with the named input and a new output filename. Engine/model hashes are in REVIEW.json. The checked native-background replacement helper is retained in the original layered title source. `build-high-fidelity.py` and `build-standard.py` document the proof construction and refuse to overwrite approved trials or existing title output files. Existing outputs must be preserved; use a new dated revision for further work.

Comparison SHA-256: `637cba9b24934826616c3b49aacfa7ca4de9cacfb68cf1bfc2e6a2f821e535fb`. All sources, raw model outputs and proofs remain separate. No full-book assembly, supplier upload, order or update to other pictures occurred.
