# Latest-material navigation components — 29 November 2026

These candidate components update only the book navigation. They do not replace the official interior or any frozen source.

- `Contents-Pages-2-3.pdf`: native 185 × 240 mm pages. Folio 2 is content-stream identical to the adopted source. Folio 3 has the new destinations, Organic pest control 161 and Appendix 165. The four existing layers remain independent.
- `Troubles-Divider-97.pdf`: all 14 group ranges updated to the consolidated 41-page Troubles section. Same five layers, artwork, oval and 12.5 pt contents.
- `Techniques-Divider-139.pdf`: remapped destinations and Organic pest control 161 under Plant care. Same five layers, photograph, title and oval. Body stays 10.8 pt. The five Plant care rows have 4.7 mm pitch (previously 5.2 mm for four rows); Greenhouses moves down 1 mm. All other pitches and heading positions remain unchanged.

PDFs and rendered proofs are in `output/pdf/interior-refresh-2026-11-29/navigation/`. The divider PDFs retain their 191 × 246 mm source media with a 3 mm inset TrimBox. Their coordinates must be translated with the page when assembled at 185 × 240 mm.

`LINK-ROWS.json` supplies 120 navigation rows with destinations and bottom-left-origin PDF-point rectangles. Component page indices are one-based. `MANIFEST.json` records source/output hashes, page boxes and layers. `VERIFICATION.json` records the native-font, layer-binding and source-preservation checks and visual inspection of all four pages.

The untouched background, oval and title operators are byte-identical to the source layer operators; embedded photograph pixels are unchanged. All displayed lettering uses embedded fonts and remains searchable/selectable. No image generation, resampling, supplier upload or paid operation occurred. The original deferred resolution/print-proof checks still apply.

Appendix 165 is reserved as a draft reference. It is not recorded as approved by this task.

To rebuild, from the repository root:

```sh
swift -module-cache-path /tmp/nav-swift-cache docs/publication/interior-refresh-2026-11-29/navigation/build-native-contents.swift
/Users/johnlennon/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 docs/publication/interior-refresh-2026-11-29/navigation/build.py
/Users/johnlennon/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 docs/publication/interior-refresh-2026-11-29/navigation/verify.py
```

The Swift cache override only avoids writing outside the allowed workspace. Source documents, current-edition records and the main handover were not changed.
