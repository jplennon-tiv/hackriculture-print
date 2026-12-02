# Approved complete interior — 30 November 2026

**Approved by John on 30 November 2026 as the baseline for the remaining minor
changes.** [SET-APPROVAL.json](SET-APPROVAL.json) records his exact instruction and
the verified hashes of both complete PDFs. Exact copies are preserved in
`output/pdf/interior-corrected-refresh-2026-11-30/approved/`, with build/check
snapshots in [approved/](approved/README.md). Use separate outputs for subsequent
changes; preserve this accepted set.

John previously accepted the complete rendering sweep and explicitly requested the full
set of pages again. `APPROVAL.json` records that instruction and the hashes of
all 129 accepted correction pages. This assembly combines those exact pages
with the other 41 pages of the preceding 170-page review. **Complete:** all 170
pages passed exact source/render checks; both PDFs are ready locally. The online
save failed before transfer (DNS).

## Files

Full-quality interior (1.078 GB, preserving original encoded artwork):

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30.pdf`

Smaller browsing derivative (229.3 MB):

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-corrected-refresh-2026-11-30/Vegetable-Guru-Interior-Corrected-2026-11-30-Browsing.pdf`

Both are 170 pages at 185 × 240 mm, Traditional measurements. `DELIVERY.json`
records exact sizes, checksums and save status. The browsing copy reduces image
sampling/compression only; use the full-quality file as the working master.
These are the latest approved complete interiors and the working baseline for further edits. The official 174-page baseline
and ordered Bookvault files remain preserved; no supplier upload or order occurs.

## Content and verification

The 88 Vegetable Guide pages and 41 Troubles pages carry the accepted native
background corrections: coordinated panels/rules, clean icon transparency,
original illustration compositing and the selective grub-inset cleanup. All
other approved copy, layouts and artwork are retained, including the A–Z guide
sequence, Rotation & planning, Organic pest control and the one-page Appendix.

Pagination remains: guides 8–95; Troubles 98–138; Techniques divider 139;
Rotation 142–143; Organic pest control 161; Appendix 165; index 166–169; final
blank 170. Blank pages 4, 6 and 96 are also retained. Contents and index need no
renumbering for this rendering-only rebuild.

`CHECKS.json` records source comparison for every page: native text and content
operators, page boxes, active illustration/mask data, rendered pixels, all 677
links, 88 bookmarks and 33 bound optional-content layer controls. Every full
page must reproduce its selected accepted source. The smaller copy has separate
`BROWSING-CHECKS.json` and `BROWSING-VISUAL-CHECKS.json` records.

Full-resolution encoded illustration data is retained. No drawing was
regenerated, source PNG overwritten or canonical horticultural JSON changed.
Photo brightness matching, minimum-300-ppi background uplift and final press
colour conversion remain separate deferred tasks.

## Recovery

The previous complete interior is unchanged at:

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-refresh-2026-11-30/Vegetable-Guru-Interior-Refresh-2026-11-30.pdf`

All single-page correction proofs and before/after pairs remain in
`output/pdf/interior-rendering-sweep-2026-11-30/`. Original images, earlier official
and printer files, and the eight verified pre-correction backups are preserved.
See [the recovery instructions](../interior-rendering-sweep-2026-11-30/RECOVERY.md).
Returning to the previous full PDF needs no reverse editing or source rebuild.

## Reproduction

Run `assemble.py`, then `verify.py` and `build-browsing.py`, then
`check-browsing.py`, using the primary project Python runtime. Assembly uses the
accepted source hashes; it never reruns the obsolete flattened palette pass.

The assembler updates both the reader's flattened PageObject and its underlying
indirect dictionary before cloning the document root. This preserves page
identities for navigation and prevents an old page background surviving cloning.
An explicit accepted-content assertion checks that boundary before writing.
Unused XObject name bindings are removed only after collecting actual uses
across shared resource dictionaries; original colour profiles, masks and drawing
samples remain. Do not use `remove_unreferenced=True`: it has previously removed
an ICC profile needed by the illustration resources. A `ContentStream` can
be false in a Boolean test while containing drawing operators; use an explicit
`is not None` check when collecting resource uses.

Generated PDFs and renders stay in ignored output. Source/check/approval records
are small project files; no large generated PDF is added to Git.
