# Appendix — calendar and colour key

29 November 2026. **Draft awaiting John's review.** One additional page, after Growing Techniques and before the Index. The concurrent full-interior candidate places it on folio 165; this standalone review retains TRIAL. It is not installed as the official edition.

The page restores the approved runner-bean calendar schematic from the retired Vegetable Guides opener, then shows all eight live navigation-group palettes. Native text and vector shapes remain editable. No photographic resolution uplift is involved.

## Sources and editorial distinction

- Calendar data, wording and colours: `source/CALENDAR.json`, retained byte-for-byte from `overnight-2026-11-19/openings/page-9-index-review/selected-thumbnails/PANEL-COPY.json`. Its adjacent APPROVAL.json records acceptance of the final opener. Earlier calendar trials are not the selected source.
- Colour tokens: `src/print/familyThemes.json`; group membership: sibling `hackriculture-data/vegetable_groups.json`.
- Editable appendix copy: sibling `hackriculture-resources/summaries/appendix-guide-key/copy.json`; reproducible snapshot: `source/copy.json`.
- Rotation explanation: existing approved Rotation & planning spread, plus the checked RHS reference. Full evidence and limits are in [SOURCES.md](SOURCES.md) and `source/EVIDENCE.json`.

The colour groups are practical navigation categories, not botanical families or eight rotation beds. The existing four-block rotation plan remains unchanged. Explicit exceptions explain brassica roots, mixed oriental leaves, tomatoes/potatoes and the mixed Onions & roots block. Do not map each colour to one rotation block. Chapter-title cross-references avoid stale folios; the new complete candidate places Rotation & planning on 142–143.

## Build and review

Run `build.py` from this directory using the project's Python runtime. It emits recto and verso PDFs plus previews in ignored `output/pdf/appendix-guide-key/`. Trim is 185 × 240 mm, with mirrored 17/8 mm inside/outside margins. Three native fonts are embedded. Body text remains 9.45 pt and the retained calendar explanation 10.5 pt. Both unit editions can use this unit-neutral page.

`CHECKS.json` records PDF hashes, text presence, calendar states, palette values, embedded fonts and bounds. `SOURCE-CHECKS.json` records source agreement. `VISUAL-REVIEW.json` records the rendered page review; author approval is still pending. `DELIVERY.json`, when present, records the delivered PDF.

The full-interior rebuild must create its numbered derivative separately: `build(side, folio)` writes to the normal review output paths and must not be invoked there to overwrite the standalone proof. Preserve the official baseline and all approved source packages. The full rebuild is owned by `docs/publication/interior-refresh-2026-11-29/`.

No canonical crop record or gardening advice was changed for this explanatory appendix.
