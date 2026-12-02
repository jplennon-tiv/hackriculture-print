# Interior refresh — index component

This is the four-page candidate index for folios **166–169** of the proposed
170-page interior. It is a derivative, not a replacement of the adopted edition
or canonical index JSON. The Appendix locators at **165** depend on the new
Appendix draft; this record does not approve that page.

The complete component is in the ignored output directory:
`output/pdf/interior-refresh-2026-11-29/index/Vegetable-Guru-Index-166-169.pdf`.
Its exact current hash and size are in [CHECKS.json](CHECKS.json).

## Source reconciliation and changes

All 307 original structured entries were reconciled against the actual four
index pages of the adopted 174-page PDF. The historical resolved data's two-page
offset was verified from those pages before use. Troubles destinations were then
rebuilt from the approved 218-condition `ENTRY-MAP.json`, including the tomato
regrouping and six-page reduction. Whole-group locators now use each group's
complete new page range. Technique locators follow the agreed new assembly map.

The candidate has **313 entries**: 305 retained entries plus eight useful new
locators. Celery heart rot and Lettuce root maggot are omitted only from this
print index because John removed those entries from the printed Troubles
section. Beetroot's separate Heart rot entry remains. Canonical data is unchanged.

New entries are Appendix, Calendar (reading the), Colour groups, Deer, Fences
(against pests), Natural predators, Organic pest control and Rabbits. Existing
Aphids and Slugs and snails entries gain folio161. Snails retains its existing
cross-reference. All **36 see-references** and **44 bold main-guide ranges** remain.
The exact content, changes and source hashes are in [ENTRIES.json](ENTRIES.json),
[CHANGES.json](CHANGES.json) and [SOURCES.json](SOURCES.json).

## Typography and checks

The PDF contains native vector font glyphs from the existing approved sources:
Lilita display/letter headings and the exact Nunito instances for terms780,
primary references800, ordinary references400, cross-references and footers.
Body type remains **9.45pt**, with **12.096pt** leading. There is no rasterised
text or image content. Native source font descriptors sometimes round a variable
weight, or give a different extraction box from the glyph's actual ink; the
original vector programs themselves are retained.

The eight columns are rebalanced to accommodate the new references without
shrinking type. Letter-heading spacing is slightly tightened. The deepest column
ends at223.68mm, leaving8.32mm to the footer baseline. Recto/verso margins remain
17/8mm. Actual renders of all four pages and a full-size page168 were inspected:
hierarchy, wrapping, whitespace, footer clearance and bold/regular distinction
pass. The source hash recheck and all430 link rectangles pass. See
[LAYOUT.json](LAYOUT.json) and [CHECKS.json](CHECKS.json).

The contact sheet and full-page PNGs are in the same ignored output folder.

## Assembly contract

[LINKS.json](LINKS.json) contains430 click areas:392 numeric-reference areas and
38 areas covering36 see-references (two targets wrap). Each row includes:

| Field | Meaning |
| --- | --- |
| `source_folio` | Final full-book folio166–169 |
| `source_pdf_page` | Component page1–4 |
| `destination_folio` | Final full-book folio, including index destinations |
| `rect` | PDF lower-left coordinates in points |
| `bbox_top` | Same area using top-origin coordinates |
| `entry_id` | Stable source index identity |
| `destination_entry_id` | Target index identity for a see-reference; otherwise null |
| `primary` | Whether the numeric locator is a main guide range |

The component already contains its38 internal see-link annotations. The full-book
assembler should either rebuild all430 links from this ledger, or retain/remap
those38 and add only the392 numeric destinations. Do not duplicate the see-links.
The component's numeric links are deliberately deferred until full-book assembly,
since their destination pages do not exist in a four-page standalone file.

Rebuild using the existing project Python runtime:

```sh
/Users/johnlennon/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 docs/publication/interior-refresh-2026-11-29/index/build_index.py
```

The build resets visual-inspection status to pending. Reinspect rendered outputs
after any further content or pagination change. No Git, supplier or adopted-edition
mutation is performed by the builder.
