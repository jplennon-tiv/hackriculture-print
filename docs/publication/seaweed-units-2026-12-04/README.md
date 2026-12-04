# Seaweed depth: edition-specific units — 4 December 2026

**Approved by John on 4 December 2026:** “That’s good now - approved.” [Exact both-edition approval](APPROVAL.json). Full-book integration remains pending.

John requested removal of the dual measurement on **Organic growing · Nutrient cycles**, logical folio 141 (physical page 143 after the new title leaf). The editable source is `hackriculture-resources/summaries/nutrient-cycles/copy.json`; it had a literal dual-unit phrase and no measurement field. The canonical crop/Troubles records contain no corresponding seaweed mulch-depth value to repair. Their canonical revision is unchanged.

The source now reads `Pile it up to {seaweedDepth} deep`, with `measurements.seaweedDepth.imperial = "6 inches"` and `.metric = "15 cm"`, matching the existing topic-page convention. Values and surrounding advice are unchanged. Print `scripts/lib/nutrient-cycle-copy.mjs` resolves the selected edition and rejects missing or incomplete measurement pairs; both the focused proof and the standalone renderer use it.

[Both-edition review: Traditional first, Metric second](../../../output/pdf/seaweed-units-2026-12-04/Vegetable-Guru-Nutrient-Cycles-Both-Editions.pdf) · [Traditional page](../../../output/pdf/seaweed-units-2026-12-04/Vegetable-Guru-Nutrient-Cycles-Traditional.pdf) · [Metric page](../../../output/pdf/seaweed-units-2026-12-04/Vegetable-Guru-Nutrient-Cycles-Metric.pdf) · [Exact proof sources and checks](MANIFEST.json)

Use the two distinct, checksum-bound page components for the next print assembly. The legacy full-book source map retains frozen historic approvals; its old shared dual-unit page is superseded by these edition-specific components. Do not substitute one corrected edition for both. The existing full-book masters remain intact; no complete interior was rebuilt.

## Source and verification

[Source change](SOURCE-CHANGE.json) records the exact fields. [Save receipt and rollback location](SOURCE-RECEIPT.json) identify the shared-lock, exact-byte transaction, including renderer changes. No other gardening advice or measurements changed. The data skill's maintained resource map documents the binding and owner.

`build.py` uses the retained folio-141 native PDF, resolves the selected unit through the JS reader, and replaces only the seaweed depth line using its original embedded font. Original line breaks remain; no font, colour, photograph, heading, folio, or corrected rotation reference changes. Both page and facing-spread renders were inspected in PDFium, with independent Poppler checks of both pages. Pixel differences are confined to the changed text line; image streams and all other rendered pixels are identical.

Focused regression checks passed: `node --test scripts/nutrient-cycle-copy.test.mjs` (two tests: actual source output in both editions and missing token/value rejection); `node --check scripts/build-nutrient-cycles.mjs`. This is a topic-page source/renderer change, so no website build or crop regeneration was needed.

Run `build.py` from any directory with the bundled Python runtime; it locates the project from its own path. It checks the retained baseline and current source-copy fingerprints before rebuilding, and stops if an approval has since frozen this revision. The legacy standalone builder, `scripts/build-nutrient-cycles.mjs`, also resolves both editions (or accepts `--units=imperial|metric`) but retains its older folio-158 layout; it writes separate files under `output/pdf/nutrient-cycles/by-edition/`, preserving the historical approved proof.

Both corrected pages are approved for the next print refresh. No submitted Kindle package, website output, supplier account or print order was changed.
