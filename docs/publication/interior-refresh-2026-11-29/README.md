# Complete interior refresh — 29 November 2026

The latest Traditional measurements interior is assembled as a separate **170-page candidate**. It incorporates the approved 41-page Troubles review, all 16 approved vegetable aphid updates, Asparagus / Brussels Sprouts / Celeriac / Mushroom / Parsnip / Sweet Corn changes, and the approved Organic pest control page. The new Appendix is included as a **draft awaiting John’s review**.

The adopted 174-page official interior and the ordered Bookvault interior and cover remain byte-for-byte unchanged. No candidate has been promoted or uploaded to a printer.

## Review PDFs

- Source-quality candidate: `output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29.pdf` — 163,778,011 bytes.
- Smaller browsing copy: `output/pdf/interior-refresh-2026-11-29/Vegetable-Guru-Interior-Refresh-2026-11-29-Browsing.pdf` — 57,038,741 bytes.

Both retain native text, 33 independently bound layers, 629 live links and 88 bookmarks. All large PDF files stay in ignored `output/`. The browsing derivative only resamples/recompresses images; it is not a printer file.

## Final candidate pagination

| Component | Folios |
|---|---:|
| Opening pages and Vegetable Guides | 1–97 |
| Vegetable Troubles | 98–138 |
| Growing Techniques divider | 139 |
| Existing Techniques through Watering | 140–160 |
| Organic pest control — approved | 161 |
| Greenhouses | 162–164 |
| Appendix — draft | 165 |
| Index | 166–169 |
| Final blank | 170 |

Rotation & planning is 142–143. Original guide folios are unchanged. Six Troubles pages are saved; Organic pest control and Appendix each add one page. The three Greenhouse pages change parity, with their native contents translated to the correct mirrored margins.

## Verification

- Every final page’s native text matches its selected component; all retained body glyphs keep their original geometry. There are 101 bounded numeric-reference/footer changes.
- Image streams in all 170 source-quality pages match the chosen source components exactly. No artwork was generated or resampled in the source-quality candidate.
- Displayed font resources remain embedded/native. Unused standard ReportLab font resources are checked separately.
- The 41 Troubles pages contain all 218 approved retained entries and 215 FIX paragraphs. Only the two authorised print omissions remain omitted; their canonical records are retained.
- The four-page index reconciles all 307 former entries: 305 retained, two authorised omissions, eight new entries, 36 see-references, 44 bold main-guide ranges.
- All link destinations, source hashes, trim dimensions and page order pass. Contact sheets cover all 170 pages, with larger changed-page and spread views in `renders/`.
- Legacy layer bindings on the title, introduction and Guides divider have been repaired in this candidate: their actual content properties now share the same indirect OCG objects as the layer panel. Layer content is unchanged.

See `DELIVERY.json`, `SOURCE-LEDGER.json`, `PAGE-MAP.json`, `BODY-CHECKS.json`, `ASSEMBLY-CHECKS.json`, `RESOURCE-CHECKS.json`, `VISUAL-REVIEW.json`, `BROWSING-CHECKS.json`, and the `navigation/` and `index/` records for the detailed provenance and checks.

## Reproduction

Use the Codex primary runtime Python. The build consumes frozen approved PDFs and native font donors; it does not rebuild artwork or run obsolete whole-book installers.

1. `navigation/build.py`, then `navigation/verify.py` (native contents uses the adjacent Swift renderer).
2. `index/build_index.py`.
3. `build-body.py`.
4. `assemble.py`.
5. `verify-and-render.py` (also calls `build-browsing.py`).

Final approval metadata and visual review are recorded separately from the deterministic technical passes. Re-running a candidate build does not grant author approval.

Before another print upload, revisit the existing deferred DPI/resolution uplift and colour/brightness assessment after inspecting the physical proof. No paid generation, canonical-data edit, Git commit/push, supplier upload or order was performed.
