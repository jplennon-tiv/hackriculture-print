# Interior revisions — 30 November 2026

**Integrated in the [30 November full refresh](../interior-refresh-2026-11-30/README.md), now ready for author review.** John approved Appendix revision 2 and requested this refresh together with removal of printed source notes. The staging history below records the individual decisions. The
29 November PDFs still show the previous arrangement and remain intact for review.

John wants to keep the new vegetable categories with a brief explanation of their
relationship to traditional rotation, while carefully undoing the wider structural
changes. This folder owns the working changes; the dated 29 November builders and
delivery records remain historical and reproducible.

## First rollback: one alphabetical guide sequence

All 44 guides are restored to their original A–Z order across folios 8–95. The five
perennial/mushroom guides return to their normal positions: globe artichoke 8–9,
Jerusalem artichoke 10–11, asparagus 12–13, mushroom 64–65 and rhubarb 78–79.
Perennials & Mushrooms remains a growing category; its membership and individual
guide headers are retained. The accepted colour choices are staged separately below.

## Second change: review category page colours

John wants the coloured backgrounds restored and first requested a side-by-side
comparison of old and new category palettes. The [five-page colour review](colour-review/README.md)
shows saved swatches, actual Garlic/Lettuce/Asparagus page pairs, and nine numbered
options. John subsequently selected **8 for Roots & Onions**, **9 for Perennials
& Mushrooms**, and **5 for Potato & Tomato Family** instead of 3. The exact
identity-safe choices are staged in [STAGED-PALETTES.json](colour-review/STAGED-PALETTES.json)
with scope in [SELECTION.json](colour-review/SELECTION.json). After reviewing the
[Troubles-page proof](troubles-colour-proof/README.md), John accepted the colours
for the next refresh (“These colours look good - thanks”). The full staged set is
now accepted; the original palette file's dated notes remain historical. No live
palette, category data or full book PDF changes. The earlier loss of sage, rose-white and green-grey
paper, common forest text, and retained old calendar panels are documented in the
review. Calendar timing colours must keep their meaning in a later fix.

The main contents and Vegetable Guides divider now have source definitions for one
continuous guide list, with the **Annual crops**, **Annual crops continued** and
**Perennials & mushrooms** subsection labels removed. The main **Vegetable Guides**
heading and adopted artwork/overlays are retained. The two native render sources
use 22 entries per column without a category split.

## Working sources

- [GUIDE-ORDER.json](assembly/GUIDE-ORDER.json): all 44 ordered pairs, their baseline
  and restored folios, and the previous review folios for remapping.
- [CONTENTS.json](assembly/navigation/CONTENTS.json): flat A–Z guide entries;
  contents page 3 now stages the index start at 166 after the Appendix reduction.
- [Native contents builder](assembly/navigation/build-native-contents.swift) and
  [navigation-layer builder](assembly/navigation/build.py): edited source copies
  pointing to an isolated future output folder. Neither has been run.
- [REFERENCE-PLAN.json](REFERENCE-PLAN.json): guide folios, cross-references,
  index ranges, links and bookmarks to update together at the next refresh.
- [CHANGES.json](CHANGES.json), [CHECKS.json](CHECKS.json) and
  [PRESERVED-INPUTS.json](PRESERVED-INPUTS.json): author scope, source checks and
  unchanged upstream inputs.

No shared gardening/category JSON mutation is needed: the seven category
definitions already express the requested grouping. Their names are classification
metadata, not instructions to divide the printed guide list into sections.

## Next requested refresh

Use these staged order/navigation sources instead of the hardcoded 39-plus-5 split
in the 29 November builders. Integrate further requested rollbacks first. Update
all guide page numbers, contents/divider links, index references and bookmarks
together; do not blindly rerun the old complete-book assembler. In particular,
Kale returns to 56–57, Lettuce to 62–63 and Oriental Leaves to 68–69. Remove the
obsolete perennial subsection range 86–95 while retaining any useful category-key
reference in the index. This order change alone adds or removes no pages.

## Third change: restore the earlier Rotation & planning pages

The [two-page restoration proof](rotation-planning/README.md), folios 142–143,
restores the earlier prose, five photographs, named four-year rotation and flexible
alternative. Only the category-examples table and the two lower planning notes
change: the latter become **Extending the four-block rotation** with a compact
mapping table. Seven groups total means six rotating groups plus Perennials &
Mushrooms; the supplied paragraph's count is corrected. The optional Appendix
reference is omitted for space. This focused proof awaits review and is staged as
a two-page replacement at the next requested refresh, with no page-count change.
## Fourth change: one-page Appendix

The [one-page Appendix proof](appendix-summary/README.md) retains the calendar
schematic at folio 165 and replaces the rotation-number key with seven concise
summaries of soil, nutrition and shared growing needs. It uses the accepted colours
and refers once to Rotation & planning, pages 142–143. The individual guides remain
the source of detailed crop care; differences within the mixed groups are stated.

The last two Appendix pages, candidate folios 166–167, are staged for removal.
The future index moves from 168–171 to 166–169 and the final blank to 170, giving
170 pages if there are no other page-count changes. Main contents source now points
to Index 166. The old complete PDFs and their sources remain unchanged; this proof
was approved and is integrated in the 170-page refresh, with its printed source line removed.

Order-source checks performed: complete unique 44-guide coverage, alphabetical order, original
baseline folios, facing-pair parity, absence of subsection rows/labels in the new
navigation sources, contents page 3 unchanged at that first stage and Python syntax. The later Appendix change updates only its Index destination, with separate checks. Navigation has
not been rendered. The separate colour/Troubles and Rotation & planning and Appendix proof
checks are recorded in their own folders. No full-book rebuild is claimed.
