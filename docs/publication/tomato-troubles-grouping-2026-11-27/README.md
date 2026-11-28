# Tomato troubles grouped by plant part

27 November 2026. **Approved by John; not yet installed in the full interior.** See [exact approval](APPROVAL.json) and the frozen proof in `approved/`.

John requested a top-level regrouping of the tomato fruit and leaf troubles,
preserving their existing order within each group. The [five-page proof](../../../output/pdf/tomato-troubles-grouping-2026-11-27/Vegetable-Guru-Tomato-Troubles-Grouped.pdf)
retains folios 137–141 and all 28 entries. The [builder](build.py) and
[checks/source bindings](CHECKS.json) preserve the exact original sequence,
stable subsequences, source rectangles, new positions and input hashes.

John’s follow-up removes the three visible group headings. Grouping remains in
the entry sequence only, with normal gaps and no reserved heading space. The
previous proof and its build/check records are retained in `previous-with-headings/`.

| Group | Entries | Begins |
| --- | ---: | --- |
| Leaves & shoots | 9 | 137, left column |
| Fruit & flowers | 13 | 138, right column, below the final leaf entries |
| Stems & roots | 6 | 141, left column |

The current printed reading order—down the left column, then the right—is the
baseline. This is a stable partition, not a new importance ranking or the obsolete
A4 layout order. Leaf problems stay first because the original first entry is
leaf blight. The third group prevents stem/root conditions being forced into a
fruit/leaf category. Flowers and fruit-setting problems sit with fruit.

## Classification and preservation

Classification uses the main diagnostic subject in the existing canonical record
and printed entry. The leaf and fruit versions of blight remain distinct and go
into their respective groups. Grey mould sits with stems (its entry begins with
stem damage); eelworm with roots (root cysts/swellings); Verticillium wilt and
hormone damage with leaves (wilting/distortion). Tomato moth sits with fruit,
matching its damaged-fruit illustration and fruit-tunnelling diagnostic. Slugs
and sun scald also sit with fruit. Several conditions can affect more than one
part: grouping does not change or remove their broader symptoms or advice.

All entries come from the FIX-aligned 47-page proof, except folio 139 which comes
from the exact approved eight-page FIX rewrite. This retains the approved tomato
magnesium treatment. Native lettering, complete entry artwork, highlighted common
problems, sizes, wrapping and natural heights are carried across. Existing approved
category and single-line Page x of y headers are applied to all five pages.
No group headings are printed. Entries are never swapped, shrunk or
stretched to fill gaps. An entry moves to the next column when it will not fit.
Four former first-right-column entries contained a fragment of the page-header
oval in their raster background. Those fragments are removed and their normal
separator rules restored; native text and diagnostic drawings remain intact.

Checks compare every native glyph, font, colour, size and relative position within
all 28 entries (geometry tolerance 0.002 pt), verify exact whole-body character
coverage, confirm all three group headings are absent and the prior grouped order
is unchanged, validate five-page coverage, crop size, source hashes
and footer clearance. Both units are covered by reusing the same existing copy
and typography without changing measurements. Page renders and actual facing
spreads 136–137, 138–139 and 140–141 are retained in `renders/` for visual review.

The official 174-page PDF, canonical JSON/ranks, approved FIX sources and historical
A4 layout remain unchanged. This is a bounded source-linked print layout. The new
order is not yet wired into a general browser renderer. At the next assembly, carry
this grouped proof and its source bindings into the next interior assembly; retain
the other approved FIX pages, and check any condition-specific index references
against the new entry-to-folio map. Overall page count and downstream folios are
unchanged. The remaining full Troubles header rollout and deferred colour/DPI
review remain separate tasks.
