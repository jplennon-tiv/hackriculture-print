# Rendering correction sweep — 30 November 2026

John accepted all 129 correction proofs and requested the full set of pages again.
The sweep is now integrated into the [corrected complete170-page interior](../interior-corrected-refresh-2026-11-30/README.md).
These separate source proofs and before/after comparisons are retained as the
accepted checkpoint. Original files and the earlier complete PDFs are unchanged.

## Start the review

Open this local file in a browser:

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-rendering-sweep-2026-11-30/Rendering-Review.html`

Choose a folio to see its full-page pair, its illustration/detail pairs and a link
to its corrected one-page PDF. Before is left; corrected is right. Keep the
review folder together: the HTML uses neighbouring files.

Seven PDF comparison packs are in the same folder's `comparison-packs/`
subfolder, organised by colour group. `PACKS.json` records their exact names and
folio coverage. These are detailed review documents and some are large; they
remain in ignored output, not Git. Local PDFs are complete. The online save
attempt failed before transfer (DNS); see `DELIVERY.json`.

## Coverage and corrections

All 170 current book pages were screened in the preceding audit. The affected
129 recoloured pages are now corrected: 88 Vegetable Guides (8–95) and 41
Vegetable Troubles (98–138), across all seven palettes. The other 41 pages retain
the earlier audit and were not changed. Eleven contact sheets cover every new
page; representative guides and compacted Troubles layouts were enlarged.

- Native background shapes replace the faulty flattened recolour overlays,
  removing the old-colour panel edges and image fringes.
- Table and Troubles separators follow the new category palette. Obsolete thin
  bleed strips are omitted and the exposed canvas backdrop matches the paper.
- Season icons use tightly scoped PDF opacity masks. The carrot-fly grub inset
  retains the accepted selective checkerboard cleanup.
- Calendar background and inactive decorative colours follow the accepted
  themes; calendar timing colours and Core Needs meaning are preserved. The
  forest-green calendar background in five palettes is intentional; Roots &
  Onions uses plum and Perennials & Mushrooms uses warm earth.

There are **129 full-page pairs and 684 visible raster-image placement pairs**.
The detail count includes repeated placements and icons, not 684 unique altered
assets or defects. Tiny/clipped slivers excluded from enlarged detail extraction
remain visible in the full-page pairs. Vector illustrations and page graphics are
also covered by the full-page comparisons. `COMPARISONS.json` records the crop
bounds and source identities.

## Preservation and checks

`VERIFICATION.json` passed for all 129 pages: exact native text, fonts, character
positions/sizes and retained original encoded illustration streams. All four
accepted examples reproduce pixel-for-pixel (`ACCEPTED-COMPARISON.json`). Original
image files, the existing complete review PDF and eight backup copies retain
their checked hashes. `SOURCE-MAP.json` resolves 135 original background pages,
including the multiple clipped sources used by compacted Troubles layouts.

No illustration was regenerated or repainted. Original PNG files were not edited;
the limited transparency corrections exist only in the review PDF composition.
Some original artwork contains subtle near-white paper texture (for example two
Celery illustrations). This is retained rather than applying a blanket pale-pixel
removal that could erase diagnostic tissue or fine drawing. RGB recomposition
can look slightly different from the earlier flattened CMYK appearance; the
comparison pairs make that visible. These are visual proofs, not final press
colour/DPI certification. The physical-proof brightness and DPI work stays parked.

`REVIEW-CHECKS.json` covers the comparison documents and local file references.
The attempted interactive browser check could not launch Chromium under the
current permissions; no successful browser execution is claimed.

## Recovery and next steps

Read [RECOVERY.md](RECOVERY.md). The existing 170-page complete review remains
unchanged, so any or all corrected pages can be set aside without reverse editing.
The accepted four-page checkpoint is also frozen separately. These verified
copies are local; no off-device backup is claimed.

John subsequently authorised the complete refresh, now completed in the linked
report above. For later requested refreshes, use the per-folio source map and
corrected native composition, checking navigation, layers and print handling.
Do not rasterise the text or restore the former eroded recolour stencils.

Reproduction: `build.py` creates separate proofs, `verify.py` checks text/art,
`compare.py` creates all comparison crops and packs, and `repack.py` rebuilds
only the comparison packaging from existing crops. These use the project's
primary Python runtime; the ordinary system Python lacks some dependencies.
