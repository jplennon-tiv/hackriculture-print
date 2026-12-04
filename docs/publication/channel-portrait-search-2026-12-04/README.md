# Introduction: real channel portrait options — 4 December 2026

**Closed — 4 December 2026:** John chose the original tomato portrait and accepts the duplication on the rear cover. This replacement was not selected and must not be used in the next assembly. [Current corrected Introduction](../introduction-respectable-2026-12-04/README.md).

John requested a real channel-video alternative to the generated seated-shed image, then clarified: “The shed isn't the essential prop - I am!”

Three candidates have been extracted as native, unretouched 1920 × 1080 PNG frames. No choice is approved or installed. The generated-image trial remains a historical, unapproved alternative.

| Option | Archive video | Approximate time | Date evidence |
| --- | --- | --- | --- |
| A | A Self Sufficient Life - My Story | 00:34 | Unverified; the trial omits the caption year |
| B | 5 Money-Saving Tips For Food Growing | 00:14 | Local YouTube metadata: 16 May 2026 |
| C | Sow Your Salads Like Me - Chuck It Around! | 00:18 | Local YouTube metadata: 8 May 2026 |

**Review history:** A was the assistant’s initial recommendation. John explored a wider C to include the seed packets, then decided to retain the original tomato photograph. All candidates are now closed. B/C retain the 2026 caption in their historical proofs; A omits its unverified year.

The [four-page comparison](../../../output/pdf/channel-portrait-search-2026-12-04/Vegetable-Guru-Introduction-Channel-Portrait-Options.pdf) opens with the three full frames, followed by the three native Introduction trials in A/B/C order. [Still images](../../../output/pdf/channel-portrait-search-2026-12-04/stills/) and [checks](../../../output/pdf/channel-portrait-search-2026-12-04/CHECKS.json) are retained. [SEARCH.json](SEARCH.json) records source paths, times, hashes, metadata and actual search coverage. These were timed samples, not continuous viewing of the entire archive.

The original top-right oval, body text, lower 1991 photograph, typography and folio 5 are preserved. Only the upper image and, for A, the unverified caption year change. After the approved new title leaf this page is physical page 7, facing the existing blank verso. No full-book assembly, brightness correction, upload or order was performed. Native stills provide about 280 ppi at the 98 mm image height; no upscaling was applied.

Use the existing `docs/publication/summer-cover-photo-search/extract.py` with the retained `output/pdf/channel-portrait-search-2026-12-04/native-input.json` to reproduce the PNGs. `build-review.py` recreates the unapproved page trials using the retained baseline extract and the original layered master, with protected-master hashes and text/pixel checks. Run from the print-project root with the bundled Python runtime. Once an option is approved, freeze that exact component and do not overwrite it with this search builder.
