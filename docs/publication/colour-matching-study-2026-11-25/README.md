# Colour and brightness comparison — deferred pending printed proof

25 November 2026. John noticed that the cultivation photographs looked darker and more muted than the adopted Growing Techniques divider, and requested the proposed comparison sheet. No change has been installed in the official book or ordered printer files.

[Vegetable-Guru-Colour-Matching-Comparison.pdf](../../../output/pdf/colour-matching-study-2026-11-25/Vegetable-Guru-Colour-Matching-Comparison.pdf) contains a contact sheet of six A/B pairs, followed by an enlarged page for each pair. A is the original RGB source under the common print simulation; B adds a modest proposed adjustment under that same simulation. A is deliberately not a screenshot of the current mixed-preparation review PDF.

| Sample | Folio | Proposed B treatment |
| --- | --- | --- |
| 01 Digging | 156 | Lift soil midtones/shadows; protect highlights and retain dark soil |
| 02 No-dig | 156 | Smaller lift in compost, beds and lawn |
| 03 Techniques divider | 145 | Slight reduction of green-dominant chroma; unchanged overall brightness |
| 04 Compost | 154 | Small tonal lift; existing shadow-preserving conversion remains useful |
| 05 Greenhouse | 168 | Modest lift in shaded pots, soil and foliage |
| 06 Winter kale | 149 | Very small tonal lift; preserve cool seasonal character |

Both columns use the exact retained ISO Coated v2 300% / FOGRA39 profile, relative colourimetric conversion with black-point compensation. Samples are then converted to explicitly tagged sRGB for display. This is a controlled screen comparison without paper-white simulation, not a prediction or approval of physical print. Using shadow-preserving conversion uniformly for the control isolates proposed tonal edits from earlier conversion differences.

Sources come from the pre-conversion RGB production-preparation PDF, honouring embedded profiles when rendered, plus the independent new divider background. The winter-kale image is extracted from its RGB source object. Nothing is derived by reconverting the current CMYK page artwork. Photos retain identical crop and pixel dimensions within each pair; no scene, face, anatomy, lettering or geometry is regenerated. No sharpening, upscaling or book reassembly is performed. Source PNGs, exact CMYK samples, tagged screen versions and reproducible settings remain alongside build.py and STUDY.json.

Checks: all seven pages rendered without warnings after embedding the comparison fonts; all pairs visually reviewed at contact and larger sizes; seven-page count, live text and explicit image profiles checked. The official interior retains its adopted SHA-256. John has deferred this decision until the printed proof arrives, because the photographs he may want to lift are included in that copy. Revisit colour and brightness alongside the DPI/resolution uplift before the next print version. No A/B variant is selected or applied. Preserve this comparison for that review; colour selection is not printer release. [Exact decision](DECISION.json).

Initial visual judgement: B is most helpful for 01, 02 and 05. The compost benefit is smaller. The divider and winter image already work reasonably well after the common conversion; their B variants are deliberately subtle and A remains a sensible choice.
