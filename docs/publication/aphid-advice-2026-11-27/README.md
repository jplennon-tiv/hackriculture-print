# Aphid advice: water removal

27 November 2026. **Approved by John; pending incorporation into the next complete interior.**

John asked to work washing-up-liquid sprays and dislodging aphids with a garden
hose into the book’s aphid advice. The approved copy adds hose/rinsing options
where suitable, preserving existing manual control and predator advice.
John approved the delivered proof and recommendation to omit washing-up liquid.
This resolves the editorial question raised in the research note: no household
detergent recommendation or recipe is included.

[Exact approval and frozen-file checksums](APPROVAL.json) record the 23-page
proof, Library version 0, and John’s statement: “Ok that's good - approved.”
The unchanged approved PDF, copy and build/check records are frozen in `approved/`.

[Review PDF: 23 affected pages](../../../output/pdf/aphid-advice-2026-11-27/Vegetable-Guru-Aphid-Advice-Review.pdf)
· [Editable before/after copy](COPY.json)
· [Research and original editorial question](../../../../hackriculture-resources/summaries/aphid-control-2026-11-27/SOURCES.md)

## Exact scope

- Sixteen crop-guide control cells: folios 9, 15, 17, 19, 21, 31, 33, 35, 37,
  51, 57, 59, 63, 73, 91 and 93. Existing table heights and type size are retained.
- Seven Troubles FIX paragraphs: black bean aphid (98), pea aphid (101), mealy
  aphid (105), carrot-willow aphid (111), lettuce aphid (121), potato aphid/greenfly
  (131) and tomato aphids (137). Six retain the previous line count; tomato gains
  one line and its prevention paragraph moves down 11.25 pt into available space.
- Root aphid, virus entries, identification-only references, index entries and
  unprinted crop-table rows remain outside this change.

The 44-page keyword-hit count includes all those excluded contexts; it is not
44 treatment passages. Canonical reads and exact revision are in
[SOURCE-AUDIT.json](SOURCE-AUDIT.json); actual printed matches are in
[PRINT-AUDIT.json](PRINT-AUDIT.json). The source JSON is unchanged: these are
approved source-linked print copy. Canonical source synchronisation and
full-book assembly have not been performed in this approval-recording step.

## Sources and checks

Guides use the current official 174-page PDF. Troubles use the FIX-aligned section,
except tomato 137, which uses the exact newly approved heading-free grouped proof.
The frozen tomato approval remains intact; the additional aphid advice is now approved.
All seven revised Troubles pages carry the approved category and Page x of y
headers. There is no full-book rebuild or Bookvault upload.

[build-guides.py](build-guides.py) changes native text only in the 16 selected cells;
[GUIDE-CHECKS.json](GUIDE-CHECKS.json) verifies replacement text, original type size,
unchanged row heights and all other native glyphs. [build-troubles.py](build-troubles.py)
preserves diagnostic artwork and native type, verifies wrapping and clearance, and
checks every unaffected glyph. [CHECKS.json](CHECKS.json) records its seven revisions.
[assemble.py](assemble.py) applies the approved headers and assembles only the
23 affected pages. [FINAL-CHECKS.json](FINAL-CHECKS.json) records delivered file
identity, geometry and the header-pass body check. Actual renders are retained in
`renders/` for visual review. Copy is unit-neutral; both unit variants are covered
without altering any source measurements.

At the next assembly, use these approved replacements alongside the other approved
FIX pages and the rest of the approved grouped tomato set. The frozen source copy
and exact proof identity in APPROVAL.json govern this approval; the original draft
status in retained build records is historical.

Visual review completed 27 November: all 16 changed guide cells, all seven Troubles layouts, and the enlarged tomato page. No clipping or text/artwork collisions found.
