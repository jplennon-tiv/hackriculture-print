# Complete interior refresh — 30 November 2026

John approved Appendix revision 2, requested removal of all printed source notes, and called for a complete refresh. This folder owns the new 170-page review assembly. All 170 pages passed native-resource checks and were rendered and visually reviewed. Both PDFs are ready locally; the online save failed before transfer (DNS). `DELIVERY.json` binds their exact paths, sizes and hashes. Checks are in `ASSEMBLY-CHECKS.json`, `RESOURCE-CHECKS.json` and `BROWSING-CHECKS.json`. Previous editions and ordered printer files remain preserved.

## Included changes

- All 44 vegetable guides in their original A–Z sequence, folios 8–95. Perennials & Mushrooms remains a category within that sequence.
- Seven accepted palettes with coloured papers, coordinated category panels and decorative calendar backgrounds. Original artwork and calendar timing marks retained.
- All approved vegetable wording, compact Troubles layouts, revised FIX advice, and the Organic pest control page at 161.
- Restored Rotation & planning at 142–143, including the qualified four-block mapping.
- Approved single-page Appendix at 165: Reading the vegetable guides, calendar, Vegetable groups, needs summaries and reference to 142–143.
- Printed source notes removed from 22 pages; exact omitted text and provenance retained in `source-notes/REMOVAL.json`. Captions, copyright, folios and all other text preserved.
- Updated contents, divider navigation, index at 166–169, internal links and bookmarks. Blank final folio 170.

## Build and checks

Use the primary Python runtime with pypdf, pdfplumber, pypdfium2, reportlab, Pillow and numpy. Components write only to `output/pdf/interior-refresh-2026-11-30/`.

1. `palette/build.py` builds the 129 coloured guide/Troubles components from the preserved A–Z 29 November baseline and accepted palette snapshot.
2. `palette/fix-title-dots.py`, `palette/check-title-dots.py` and `palette/check-preservation.py` finish and verify the native category treatment.
3. `index/build_index.py`; Swift `navigation/build-native-contents.swift` followed by `navigation/build.py`; `source-notes/build.py` generate the other components.
4. `add-oriental-note.py` adds the existing shungiku exception to component index 60 (folio 68), saving `Oriental-Leaves-Rotation-Note.pdf` in the output folder.
5. `check-navigation.py`, `assemble.py`, `verify-and-render.py`, and `build-browsing.py` validate navigation, assemble the full file, verify resources/render all pages, and create the smaller browsing derivative.

`finish-components.py` is a convenience sequence for steps 2, 4 and assembly after the other receipts exist. Do not use it to launch duplicate builds. `EXPLANATION-LINKS.json` carries exact native text rectangles for the three new reference links.

## Preservation and standing print rule

Keep research citations in project/source metadata, not as printed source-note lines. The active Appendix and Rotation builders now follow this rule; their earlier builders are preserved under each component’s `source-note-removal-2026-11-30/before/`. Historical focused PDFs remain source evidence. The current refreshed full book contains the cleaned pages.

All original image streams are preserved in the full-quality assembly. Browsing compression is confined to its separately named derivative. Native fonts, editable opening layers, captions and page geometry are retained. Neither PDF promotes a new official edition or uploads a supplier file. Photo brightness matching and minimum-300-ppi background uplift remain deferred until the physical proof review.

The canonical `hackriculture-data` growing groups and crop advice already contain the approved changes. This refresh changes their print presentation and navigation, not the horticultural dataset.
