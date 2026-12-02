# Category colour review — 30 November 2026

**Colours accepted for the next requested refresh. No live palette installation or complete-book refresh.**

John chose option **8 for Roots & Onions**, **9 for Perennials & Mushrooms** and
**5 for Potato & Tomato Family**, replacing that group's option 3. These mean
plum/rose-white, warm earth/oatmeal and harvest orange/apricot respectively.
[SELECTION.json](SELECTION.json) records his instruction;
[STAGED-PALETTES.json](STAGED-PALETTES.json) retains the seven correct category
identities with these colour choices. John subsequently accepted the colour
treatment after reviewing the Troubles proof, including the retained options
1, 2, 4 and 6. The palette file's earlier notes remain dated provenance; the
current acceptance is recorded in SELECTION.json.

John then requested a focused [Troubles-page proof](../troubles-colour-proof/README.md).
He accepted its colours with “These colours look good - thanks”. The full-book
refresh still awaits his request. Perennials
& Mushrooms has no dedicated Troubles section, so its warm-earth treatment belongs
on the applicable growing guides and category key. The original comparison below
is retained unchanged as the numbered source of the choices.

John asked to restore coloured backgrounds, beginning with an old/new comparison.
`build.py` creates a separate five-page landscape review, not revised book pages:

1. Eight former palettes beside the seven current candidate palettes.
2. Actual Garlic pages: former folio 54 and candidate folio 48.
3. Actual Lettuce pages: former folio 62 and candidate folio 56.
4. Actual Asparagus pages: former folio 12 and candidate folio 90.
5. Seven proposed tinted-paper combinations plus two alternatives.

Output: `output/pdf/colour-review-2026-11-30/Vegetable-Guru-Category-Colour-Review.pdf`
in the print repository. The three PNGs there are visual previews of this review.

## Findings

The eight old categories used four page-paper colours: cream in five categories,
sage for Salads & Leaves, rose-white for Onion Family and green-grey for Stalks &
Shoots. The new seven-theme file specifies cream throughout and common forest body
ink. Some original calendar panels and small rules retain earlier category colours:
Garlic combines orange headings with a plum calendar, and Asparagus slate headings
with a teal calendar. This produces the mismatches John noticed.

Old swatches come from `group-rotation-revision-2026-11-29/palette/PRIOR-PALETTES.json`;
current swatches come from `src/print/familyThemes.json`. Page views come directly
from the 170-page and 172-page review PDFs, with no repainting. The recorded page
folios describe those preserved PDFs, not the staged A–Z rollback.

The declared swatches and PDF renders differ slightly because some retained
backgrounds are CMYK while replacement cream is RGB. These are screen comparisons,
not measurements of physical proofs. Photograph brightness/DPI work remains deferred.

## Options

Options 1–7 keep the seven candidate accents/panels and introduce related pale page
papers. Option 8 is an alternative to orange Roots & Onions: the old onion plum
headings/panels and rose-white paper, with common forest body text. Option 9 is an
alternative to slate Perennials & Mushrooms: warm earth with oatmeal paper.

At the eventual requested refresh, coordinate decorative calendar panels and rules
as well as paper; preserve timing colours and meaning. Retain native type and
original artwork. Keep selected colours in the staged palette until integration.

`REVIEW.json` records exact swatches, input hashes, measured PDF paper colours,
output hash and checks. Proposed small panel captions use forest ink; current
ochre deep text on its soft panel has only 4.14:1 screen contrast and should be
reviewed if used for small type. All text combinations actually used on the
options board exceed 4.5:1. Historic swatch captions retain their source colours.

All five review pages were visually checked for clipping, labels and placement.
Old/current source files and full book PDFs retain their hashes. The review
builder writes only this separate output folder and its review receipt.
