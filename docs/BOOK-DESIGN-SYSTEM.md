# The Vegetable Guru — book design system

Consolidated 8 October; photorealistic interior adopted 25 November 2026. Based on the selected covers, approved Compact Book v1,
approved contents/how-to and current opening-page proposals. This is the shared
design reference for the 185 × 240 mm paperback. It records existing choices;
creating this document does not approve unfinished designs or change any artwork.

## Authority and use

This document owns the book-wide colour, type, geometry and section relationships.
[Compact Book v1](BOOK-PRINT-STYLE.md) owns detailed vegetable/Troubles composition
and fit behaviour. The [asset registry](assets/README.md) identifies actual source
files; its linked manifests establish exact approvals. The
[handover](handover/START-HERE.md) owns current scope, decisions and next work.
Latest instructions from John take precedence. Preserve the separate A4 contracts.

Editable words and image references live in the shared
[book-layout JSON folder](../../hackriculture-data/book-layout/README.md).
Use its validated builders for the components they own; shared style rules
stay here and in their existing CSS. The installed Introduction at folio 5 (former page 7) uses the [approved personal copy and photo composition](publication/introduction-revision/APPROVAL.json) from 15 November, replacing the earlier `why-grow` body. Shared `introduction.json` belongs to an omitted welcome layout. Consult the [source map](handover/START-HERE.md#resume-here) before later edits. Frozen source proofs remain unchanged.

Status labels below distinguish **approved** designs, **selected** visual
directions and **working** proposals/adaptations. Working values are useful
starting points, not new approvals. A section-specific rule is intentional;
consistency does not require the same title size or grid on every page.

## Adopted opening-page system — 25 November 2026

**4 December approved preliminary leaf:** precede the photographic title with a plain text title and a completely blank reverse. [Current print proof and insertion plan](publication/plain-title-leaf-2026-12-04/README.md) adapt the approved Kindle text title; John approved the exact print typography and sequence on 4 December. The new leaf is unnumbered. Existing logical page 1 becomes physical page 3, preserving printed folios, printed references and recto/verso parity; the 170-page baseline becomes 172 physical pages. Keep logical numbering separate from physical PDF destinations and supplier page count.

John adopted the complete photorealistic interior as official. The [current edition](publication/current-edition/README.md) and its exact component map supersede older title, contents, Introduction and divider compositions at 1, 2–3, 5, 7, 97 and 145. Use the selected full-page garden scenes, white display lettering and translucent coloured oval contents fields. Contents use the chosen two-page editorial layout with chard top right and aubergine bottom left. Introduction has two opaque irregular photographic ovals, flowing native text and matching “author's” captions, with unchanged prose.

Keep photographs, native font lettering, vector shapes and folios separate. Exact adopted masters govern title placement, oval geometry, colour and transparency; do not reapply retired thumbnail-grid or PART-label rules to them. Older recipes below remain historical references. Detailed body-page styles, the cream cover and all 167 unreplaced pages carry forward. [Retired edition archive](publication/edition-transition-2026-11-25/README.md).

Before printer upload, upscale and inspect low-resolution images and verify at least 300 ppi at placement, then complete print preparation. Replace the background layer; never upscale a flattened page with text.

## Current navigation treatment

John's 22 November correction uses **the crop name alone** on every vegetable
practical page, removing the earlier “Growing guide · ” prefix. References remain
limited to pages explicitly naming the crop, following the retained
[15 October navigation approval](publication/whole-book-order-preview/references/navigation-approved-2026-10-15/APPROVAL.json).
The [latest presentation record](publication/whole-book-order-preview/navigation-polish-2026-11-22/README.md)
owns the contents, index and Troubles follow-up; earlier six-fix changes remain except Pt labels in contents.

The approved navigation and heading treatment is:
- Use **Vegetable Guides**, **Vegetable Troubles** and **Growing Techniques**
  consistently in section navigation and related-reading labels.
- Adopted divider masters govern their title treatments at 7, 97 and 145. The PART labels belonged to retired 22 November openers. Contents retain plain section names without Pt labels.
- Every Troubles content page title ends in **troubles**, including continuation
  pages. The [26 November approved header](publication/troubles-header-navigation-trial-2026-11-26/APPROVAL.json)
  adds the uppercase category above it, matching the vegetable-guide position,
  10 pt Nunito Sans 900 and category colour. The existing upper-right sticker,
  tilted 4° clockwise, reads only **Page x of y**, centred on one line; x/y count
  pages within that Troubles group. Omit the second-line folio range. This replaces
  the repeated “Vegetable troubles” sticker as the approved design; full-section
  installation is pending and the current official PDF still retains that older wording.
  Entry labels are **IDENTIFICATION / FIX / PREVENTION**; FIX has no background
  highlight or inherited padding; align it flush with the other advice labels
  and paragraph margin. Existing advice and the full-entry feature panels are unchanged.
- In the index, use bold 800 for the 44 main vegetable-guide ranges and regular
  400 for other numeric references; retain orange, 9.45 pt size and all destinations.
- The vegetable title's coloured terminal dot has no inherited cream text
  shadow and has a small gap after the final letter. Preserve the lettering's
  own outline and all category colours.
- John's 22 November instruction reserves measurement-edition wording for the
  **cover and title page only**. Use **Traditional measurements**, not “Imperial”,
  for this edition. Do not repeat the edition label in publication details,
  contents or interior footers. Show only the folio at the right of the footer;
  retain section identification at left on content pages. The approved
  section/inside-title opener format below keeps only the folio. Frozen older
  proofs may still contain edition labels; remove those during the next
  authorised integration rather than regenerating the book for this rule change.
- Every Growing Techniques content page uses a flowing display heading:
  a shared topic name in green, then a page-specific qualifier in deep orange.
  Related pages repeat the topic name. The small running title groups pages into
  the subsections below; a subsection can contain several related topic names.
  The established heading sizes are 31.5 pt for the shared name and 22.5 pt for the
  qualifier, both Lilita. Keep both parts on one line wherever they fit; wrap the
  qualifier only when needed, retaining it as a readable phrase. Do not force
  line breaks or shrink the type to avoid necessary wrapping. Keep body type,
  artwork and page count.

Cultivation uses “Growing Techniques - Cultivation” on all four pages. John's
18 October correction uses green “Cultivation” followed by orange “Dig or No-Dig?”,
“No-Dig”, “Digging” and “Digging continued”, respectively. The same treatment covers the current technique pages;
Introduction 7 and the section divider 145 retain their established roles.

John's 19 October subsection grouping is retained; these current folios include
the 3 November turf integration. The [working heading definition](../src/print/book/techniques-subsections.json)
and [native-page derivative](publication/techniques-subsections/README.md) own the
current presentation; earlier frozen proofs retain their dated titles.

| Current folios | Running title after “GROWING TECHNIQUES -” | Display headings |
| --- | --- | --- |
| 148–152 | ORGANIC GROWING | Core ideas; Nutrient cycles; Rotation & planning; Testing and adjusting pH |
| 153–155 | PLANNING A NEW PLOT | Choosing the right spot; Beds and paths; continued |
| 156–157 | COMPOST | Making compost headings |
| 158–162 | CULTIVATION | Dig or No-Dig?; No-Dig; Digging; Digging continued; Lifting and using turf |
| 163–168 | PLANT CARE | Sowing; Netting; Supports; Watering |
| 169–171 | GREENHOUSES | Greenhouses headings |

Current placement is owned by the handover and assembly plan. The pH page follows Rotation & planning; the 3 November turf page completes
Cultivation. Watering follows Supports to preserve Netting and Supports facing
spreads without restoring an internal blank. Native
bodies on changed sides shift 9 mm to retain 17/8 mm gutters; cream fills the full
page. Body type, artwork and frozen source proofs remain unchanged.

These changes apply to the whole-book screen preview. The individual guide
exporter, frozen references and A4 outputs retain their existing treatments.

## Identity and colour

Front title: **The Vegetable Guru**. Subtitle: **Your at-a-glance growing companion**.
Guide counts are omitted from both covers at John’s request. The rear carries the title, blurb, working price and ISBN/barcode area. See the handover for the current proof.

The established interior colour vocabulary is:

| Role | RGB hex | Use |
| --- | --- | --- |
| Warm paper | `#fff8e9` | General opening pages and most guide families |
| Main ink | `#173e2c` | General opening-page text; family ink overrides in guides |
| Forest green | `#064d32` | Strong panels and cream-on-green contrast |
| Harvest orange | `#ff781f` | Bright accents; preserve calendar harvest meaning |
| Deep orange | `#a44007` | Warm display emphasis and root-family headings |
| Pale peach | `#ffe1b7` | Supporting fields, including the combined Guides/how-to panel |
| Light green | `#d6ea9b` | Supporting fields and established calendar keys |
| Quiet rule | `#d4d6bf` | Opening-page dividers and dotted navigation rules |

Use dark text on pale fields and cream text on sufficiently dark fields, following
the existing proofs. Do not make small explanatory text depend on a pale accent
alone. The selected cover rasters contain tonal variations; these interior tokens
are not permission to recolour the selected images or claim exact cover ink values.
These are RGB design values, not a confirmed CMYK/press specification.

The current cover choice is the **cream development of Version 1-1**, selected on 17 November. Its [layered working master](publication/cover-versions/version-1-1/layered-master/README.md) owns the cream scrubbed-wood treatment, photographic-style vegetables, yellow Organic ribbon and separate stickers. Preserve its source pixels and edit components independently. These are working cover values, not new interior tokens or a measured press specification. The [saved yellow photographic candidate](publication/cover-image-direction/COLOUR-SELECTION.json) and original sage/ivory Version 1-1 remain historical references. Follow the [handover](handover/START-HERE.md#resume-here) for current scope.

### Growing-group colours and alphabetical guide order — updated 30 November

John retains the seven practical growing groups, including Perennials & Mushrooms,
but on 30 November rejected the separation of the guide section into annual and
perennial/mushroom subsections. Keep the categories and a brief explanation of
their relationship to traditional rotation; do not reorganise the book around
the rotation scheme. [Current staged changes](publication/interior-revisions-2026-11-30/README.md)
supersede the corresponding parts of the preserved 29 November candidate.
The official 174-page edition and frozen approvals remain preserved. John authorised the full refresh on 30 November after approving the simplified Appendix. The 170-page review is recorded in [the refresh](publication/interior-refresh-2026-11-30/README.md); historical focused proofs remain preserved.

Use the exact shared group labels and identities from `hackriculture-data/vegetable_groups.json`
and `growing_rotation.json`. Some groups are botanical families and others combine
families deliberately; call them **growing groups** in reader-facing explanations.
The four numbered **rotation groups** are a practical planning example. Do not
identify every colour as a separate bed or imply that a change of colour necessarily
means a change of botanical family. Keep the factual mixed-guide exceptions;
the length and presentation of the explanation are being reconsidered separately.

All 44 guide pairs belong in one continuous A–Z sequence, including globe
artichoke, Jerusalem artichoke, asparagus, mushroom and rhubarb in their normal
alphabetical positions. Main contents and the Vegetable Guides divider have one
guide list, without Annual crops, Annual crops continued or Perennials & mushrooms
subsection headings. Retain Perennials & Mushrooms as a category on the applicable
guides and in the category key. No separate annual/perennial navigation branch,
subsection index range or divider leaf is needed. Preserve complete facing pairs,
the adopted photographic composition and house-green contents text.

Retain uppercase category headers at 10 pt Nunito Sans 900 on both guide pages
and all Troubles pages. A bounded width adjustment for the longest category label
may be used to clear inherited header art and season symbols; preserve the type
size and document the measured fit. Existing crop titles, artwork, body type,
Troubles Page x of y stickers and approved advice remain intact.

The current palette file is [familyThemes.json](../src/print/familyThemes.json).
Its legacy filename does not imply that all seven categories are botanical families.
On 30 November John rejected the loss of coloured page backgrounds. The live file now contains the accepted 30 November coloured-paper treatment. The [colour review and selected choices](publication/interior-revisions-2026-11-30/colour-review/README.md)
own the staged palette: option **8 for Roots & Onions**, **9 for Perennials &
Mushrooms**, and **5 for Potato & Tomato Family** instead of option 3. John then
accepted the colours after reviewing the representative Troubles proof. All seven accepted choices are installed in the live print palettes and integrated in the 30 November refresh. Coordinate page papers,
headings, panels and decorative calendar backgrounds at integration while
preserving the calendar's timing signals. Do not replace category identities
with the original identity of an option copied from another group.

| Growing group | Rotation group | Staged colour / paper | Choice status |
| --- | --- | --- | --- |
| Peas & Beans | 1 | Olive / pale olive | Option 1, accepted |
| Brassicas | 2 | Green / pale leaf green | Option 2, accepted |
| Potato & Tomato Family | 3 | Harvest orange / pale apricot | Option 5, accepted |
| Cucumbers, Squash & Sweetcorn | 3 | Ochre / pale straw | Option 4, accepted |
| Roots & Onions | 4 | Onion plum / rose-white | Option 8, accepted |
| Salads & Leafy Crops | 4 | Teal / cool green-grey | Option 6, accepted |
| Perennials & Mushrooms | Outside the annual cycle | Warm earth / oatmeal | Option 9, accepted |

Use names alongside colour swatches; colour alone must not carry instructions.
The [30 November Rotation & planning proof](publication/interior-revisions-2026-11-30/rotation-planning/README.md)
restores earlier material, with an updated seven-category examples table and a
simple mapping from six rotating categories to four traditional blocks. It
supersedes the 29 November rotation copy and is integrated at 142–143, including the authorised “one practical way” wording.
The [30 November one-page Appendix proof](publication/interior-revisions-2026-11-30/appendix-summary/README.md)
supersedes the expanded Appendix and was approved by John. Retain the calendar and
its exact timing states; show seven concise group summaries of soil, nutrition and
common growing needs in the accepted colours. Include one reference to Rotation &
planning 142–143, with no repeated mapping or rotation-number badges. The individual
guides own detailed care; do not imply identical feeding requirements within mixed
groups. Expanded-candidate Appendix pages166–167 are omitted. The approved page is integrated at 165; the index is 166–169 and final blank 170.

### Rendering corrections — accepted 30 November 2026

John accepted the complete rendering correction sweep and requested its full-book
integration. The [corrected complete interior](publication/interior-corrected-refresh-2026-11-30/README.md)
uses original native background graphics and artwork, with category fills applied
before compositing. Do not reuse the flattened recolour masks that introduced
old-colour outlines, pale illustration fringes and season-icon squares. Quiet
table and Troubles separators use a 22% category-deep / 78% paper mix. Original
calendar timing colours and Core Needs meaning remain fixed.

Preserve original image assets and encoded colour samples. The accepted season
symbols and carrot-fly inset have narrowly scoped PDF opacity corrections; no
blanket pale-colour removal or generated redraw is authorised. Keep before/after
pairs and source recovery paths. The sweep's approved proofs and full-book source
map record the exact implementation and review evidence.

### Printed source notes — 30 November 2026

John requested removal of the source notes at the bottom of every interior page.
Retain citations, exact source wording and research evidence in project metadata;
do not print these lines. This does not remove photo captions, copyright text,
page numbers or useful reader-facing cross-references. The complete refresh owns
the removal ledger in `publication/interior-refresh-2026-11-30/source-notes/REMOVAL.json`.
Active Appendix and Rotation builders now omit their source lines; earlier builder
sources and focused proof PDFs remain preserved as historical evidence.

Troubles categories follow the live explicit subject mapping in
[familyTheme.ts](../src/print/familyTheme.ts). Recolour only identified category
panels, headings and decorative fields. Preserve diagnostic and botanical artwork,
photographs, calendar signals and sun/water/nutrition scales. Calendar usual/less-usual
sowing and harvest colours have their own meanings and must not be repurposed.

Celery Troubles covers both celery and celeriac, so its header names both
**Salads & Leafy Crops** and **Roots & Onions**, each in its own deep heading
colour. Retain its primary teal panels; this is not an eighth growing group.
All other current Troubles subjects fall within one growing group. The Oriental
Leaves guide also states its rotation exception in native text: brassica leaves
use group 2, while shungiku uses group 4.

Earlier eight-group Family Tint studies, mixed family-block contents and rejected
how-to colour keys are historical source references, not current instructions.
New colour values are screen-design proposals; the deferred physical-proof colour
assessment and image-resolution uplift still precede the next print upload.

## Typography

Use **Lilita One, weight 400**, for the established chunky display headings and
**Nunito Sans** for body copy, labels, folios and navigation. Keep component-specific
body/emphasis weights from the source styles; labels commonly use 800/900.
The local faces are declared in [local-fonts.css](../src/print/local-fonts.css).
Opening CSS calls the same bundled faces `Lilita` and `Nunito`; these are aliases,
not a choice of the separate Nunito font family. Keep local font loading and PDF
embedding. Do not identify the generated G2/B5 lettering as an editable font.

The following sizes describe the established hierarchy. Values are **points at
print scale 1**; in existing CSS, 1 px = 0.75 pt. They are not screen zoom sizes.
Use the relevant component role rather than a universal heading/body size.

### Approved guide and entry-page hierarchy

| Role | Size | Source/status |
| --- | --- | --- |
| Vegetable crop title | 57 pt starting size; measured fit for longer titles | Approved Kale reference, Lilita |
| Growing & harvesting title | 28.5 pt | Approved guide reference, Lilita |
| Vegetable section headings | 15.75 pt | Approved guide reference, Lilita |
| Troubles opening / continuation title | 25.5 / 21.75 pt | Approved compact reference styling, Lilita |
| Troubles condition heading | 15 pt | Approved reference, Lilita |
| Main guide advice, introduction, fact values | 9 pt; approximately 11.2–11.7 pt leading | Approved reference, Nunito Sans |
| Variety descriptions | 8.625 pt | Approved reference |
| Risk descriptions / pest table | 8.25 pt | Approved reference |
| Planting captions and measurements / explanatory notes | 7.875 / 8.25 pt | Approved reference |
| Contents title: first / continued page | 32.25 / 29.25 pt | Approved pages 4–5, Lilita |
| How-to title: calendar / scales page | 31.5 / 30.75 pt | Approved pages 6–7, Lilita |
| Entry-page section / family headings | 20.25 / 16.5 pt | Approved entry-page defaults, Lilita; local overrides remain in CSS |
| Contents crop / Troubles rows | 9.75 / 9.375 pt | Approved pages 4–5, Nunito Sans |
| How-to explanations / contents notes | 10.5 / 9 pt | Approved pages 4–7, Nunito Sans |

Sources: frozen [pilot.css](publication/book-pilot/pilot.css), maintained
[compact.css](../src/print/book/compact.css), and approved
[entry-pages.css](publication/vegetable-guru-entry-pages/entry-pages.css).
Preserve existing local overrides such as climate-key headings. Main guide type
must not shrink to force two pages; use sensible reflow and extra pages instead.

### Title, publication and welcome hierarchy

These values are recorded from [opening-pages.css](publication/vegetable-guru-opening-pages/opening-pages.css)
for the retained original opening proposal. Current title/publication placement and approved copy are recorded in the handover; its omitted welcome page is not pending work.

| Role | Recorded size |
| --- | --- |
| Title-page The / Vegetable / Guru | 24.75 / 58.5 / 82.5 pt, Lilita |
| Title-page subtitle | 15.75 pt, Nunito Sans 800 |
| Publication title / section heading / paragraph | 24 / 18.75 / 9.375 pt |
| Welcome heading / lead / main paragraphs | 38.25 / 13.5 / 10.5 pt |
| Welcome pull quote / author heading / author body | 19.5 / 19.5 / 9.75 pt |

The **approved combined title/copyright C, 22 November**, supersedes the earlier option 01 in the assembled book. It retains the title/subtitle type sizes above and cream/dark-green palette. Three existing square photographs sit above the lower title block: tomatoes 54 mm at x23/y15 mm; pea 21 mm at x91/y25 mm; chard 36 mm at x132/y33 mm. Core copyright/ISBN are centred at the bottom in 8.25 pt Nunito Sans. HACKRICULTURE and the imprint line are omitted; “Traditional measurements edition” is approved as displayed. It remains folio 1 without a visible number. The [exact approval, copy and source positions](publication/title-copyright-trials/APPROVAL.json) own this composition. Former copyright/blank pages 2–3 are removed in the [current assembly](publication/whole-book-order-preview/README.md). Earlier option 01 is preserved as a historical source; other section thumbnail sizes are unchanged.

The separate **approved personal introduction** uses Lilita 32.25 pt, Nunito Sans body/sign-off 10.5 pt with 14.5 pt leading, and an 8.25 pt photograph caption. Its 78 × 53.1 mm garden photograph sits beside the closing message; exact composition is frozen in the [15 November approval](publication/introduction-revision/APPROVAL.json).

John selected **Lilita One** during the earlier photographic cover studies; its [type decision](publication/cover-image-direction/TYPE-SELECTION.json) and [trial history](publication/cover-image-direction/README.md) retain the exact preference and references. The official family supplies only Regular/400; do not label a generated thinning as an available font weight. Those dated requests are completed experiments, not current cover instructions.

The selected cream Version 1-1 master preserves the accepted-looking title, subtitle, author and badge lettering as separate **raster artwork**, not live fonts. Preserve that lettering when making layout changes. Exact editable production type is unresolved and must be compared visually with the selected source. Earlier one-typeface photographic trials do not require removing the later accepted distinct lettering in the Organic ribbon or measurement sticker. Interior type roles above remain unchanged.

Folios are an explicit profile exception: the frozen guide proof uses 6 pt;
the working supplier profile raises guide footers and sub-7-pt utility labels
to 9.4 CSS px (7.05 pt). The approved compact entry footer is 9.8 px (7.35 pt).
Do not propagate the older small proof labels into production or treat the
utility minimum as a target body size. See [production.ts](../src/print/book/production.ts).

## Page geometry and spacing

All dimensions below are measured from **trim**, not the bleed edge.

| Profile/component | Existing geometry and status |
| --- | --- |
| Book trim | 185 × 240 mm, approved format |
| Ordinary guide proof | Mirrored 15 mm inside / 10 mm outside; 160 mm body width; approved reference profile |
| Bookvault working interior | Mirrored 17 mm inside / 8 mm outside; same 160 mm width; 3 mm all-round bleed; 191 × 246 mm MediaBox. John reaffirmed this geometry on 23 November after the controlled supplier tests; the 20 mm shrink/shift remains diagnostic only. |
| Bookvault text safety | Working template checks: 17 mm at binding, 5 mm at other trim edges; supplier acceptance remains separate |
| Contents/how-to | Approved 17/8 mm mirrored sides; 12 mm top and 18 mm bottom content padding |
| Title/publication/welcome | Proposed 17/8 mm mirrored sides; 14 mm top and 18 mm bottom content padding |
| Footers | 8 mm from trim bottom; align horizontally to that page's body margins |
| Content-to-footer gap | At least 3 mm measured clearance in the current book fit check |

Even folios are left/verso and odd folios right/recto. Decorative guide headers
may reach the trim/bleed edge; informative text and diagnostic drawings must remain
safe. Guide header space is shaped by its composition, not the opening pages'
top-padding rule. Do not impose interior gutters on front/back covers: a final
cover wrap follows the confirmed stock, spine and supplier template.

Preserve section grids: contents use a 9 mm column gap; practical vegetable
columns use 18 CSS px (about 4.8 mm); Troubles uses 20 px (about 5.3 mm).
The source styles own finer spacing. Follow each section's text-edge rules and keep a clear reading
order; do not force a new universal baseline grid over the accepted layouts.

The [Bookvault profile](../src/print/book/bookvault.css) changes binding allocation,
not body scale. [DEVELOPMENT](../DEVELOPMENT.md#compact-book-exports) owns export
and normalisation mechanics. Screen previews may omit bleed and add cover leaves;
their page total is not the interior count used for print costing/spine calculations.

## Section treatments and sources

| Area | Carry forward | Status/source |
| --- | --- | --- |
| Front cover | Cream scrubbed-wood background; natural photographic-style vegetable groups; dark title; subtitle and author; original gold (#F2CC35) Organic corner ribbon; YouTube and black/gold Traditional Measurements stickers; selected Original harvest with upper and lower vegetable shadows | Selected [cream Version 1-1 development](publication/cover-versions/version-1-1/DIRECTION-SELECTION.json), [ten-layer starting master](publication/cover-versions/version-1-1/layered-master/README.md) and [completed cover design](publication/cover-versions/version-1-1/selected-gold-cover/README.md). Original sage/ivory 1-1 and G2/proof covers remain frozen references; final production approval is separate |
| Back cover | The selected working layout places sixteen garden and harvest photographs in a four-by-four grid on cream woodgrain. Below it sit the compact title, author name, three section page counts, YouTube invitation, price and ISBN/barcode space. | [Current rear-cover proof](publication/cover-versions/version-1-1/rear-cream-harvest/photo-grid/revision-04/README.md) and [earlier rectangular sticker](publication/cover-versions/version-1-1/rear-cream-harvest/rectangle/README.md) |
| Title/publication | Cover-related title strip and quieter publication page | [Original pages 1–3 proposal](publication/vegetable-guru-opening-pages/REVIEW.html) retained; current assembly omits the welcome/author page. Metadata placeholders remain. |
| Contents/how-to | Simple illustrated contents with calculated page references; calendar, difficulty and needs explanations in the combined Guides opening | [Approved source pages 4–7](publication/vegetable-guru-entry-pages/REVIEW.html) remain frozen. The accepted [two-page contents](publication/contents-update/REVIEW.html) and [approved combined Guides/how-to](publication/combined-guides-opening/APPROVAL.json) are integrated in the full preview. |
| Index | Two open columns; 9.45 pt reading type, orange folios (main vegetable-guide ranges 800 bold; other references 400 regular), ruled alphabet headings, continued labels, no decorative artwork | [Four-page index](publication/book-index/REVIEW.html), approved 12 October; [frozen sources](publication/book-index/APPROVAL.json); current integrated folios 170–173 |
| Section openers | Page 147 establishes the approved title, grouped mini-contents, scattered square-photo and folio format below. Apply with variations to other section and inside title pages as directed, starting with Vegetable Troubles at 99. Page 99 option D is also approved. Page 9 is now approved with a vegetable index without a separate heading, three selected photographs and the revised bottom calendar explanation, following John’s removal of the Difficulty/Core Needs panels and how-to heading. Its approved photographic revision is installed at current folio 7 (formerly 9). | [Exact page 147 approval](publication/overnight-2026-11-19/openings/page-147-layout-review/selected-d2-folio/APPROVAL.json); [page 99 D approval](publication/overnight-2026-11-19/openings/page-99-layout-review/APPROVAL.json); [page 9 approval](publication/overnight-2026-11-19/openings/page-9-index-review/selected-thumbnails/APPROVAL.json). Earlier opener studies remain historical. The [three-panel Guides revision](publication/guides-intro-detail/APPROVAL.json) is a retained historical source. |
| Vegetables | Expressive hero/circle/sticker opening, useful information hierarchy, practical continuation and full-width Final Tips | Approved [guide contract](BOOK-PRINT-STYLE.md#vegetable-opening-page); collection review remains separate |
| Troubles | Open two-column entries, complete diagnostics, small IDENTIFICATION / FIX / PREVENTION advice labels. Approved separate wrapping masks, 4 mm gap and 25% larger drawings. Natural book flow leaves unused space after the final content, with normal gaps and unequal lower edges where complete entries require them. The Brassica specimen is accepted for rollout: descending importance, bounded fit moves and separated pale panels with top-right ribbons and no panel border; alphabetical ties are withdrawn. All 14 guides now use exactly 24 approved Common Pest / Common Disease / Common Problem highlights; potato slugs remain ordinary. Both-unit [complete section proofs](publication/troubles-rollout/README.md) are built; these exact approved pages are now integrated in the main book. The guide entries retain their advice labels; the new page-99 brief replaces the earlier opener explanation with mini-contents. | [Guide contract](BOOK-PRINT-STYLE.md#troubles); [image-treatment approval](publication/troubles-image-size-study/APPROVAL.json); [header revision](publication/troubles-header-refinement/README.md); no enclosing equal-height cards |

<a id="approved-section-and-inside-title-opener-format"></a>

### Retired 22 November section and inside-title opener format

John approved the exact **page 147 D2 with restored folio** on 22 November and chose it as the model for other section and inside title pages, with variations. The [approved proof](publication/overnight-2026-11-19/openings/page-147-layout-review/selected-d2-folio/README.md), [approval and hash](publication/overnight-2026-11-19/openings/page-147-layout-review/selected-d2-folio/APPROVAL.json), and [editable builder](publication/overnight-2026-11-19/openings/page-147-layout-review/selected-d2-folio/build-proof.swift) are the direct design sources. Approval covers this standalone page and reusable format; new page compositions still need review and book integration remains separate.

Retain the title and page number, and restore PART 1 / PART 2 / PART 3 above the three section titles as requested on 22 November. Replace old branding lines, other section badges, straplines and prose with concise mini-contents using the section's actual topics and page references, retaining established subsection groups where present. Do not invent new groups as established book structure. For page 99, this supersedes the earlier opener's Recognise / Act / Prevent explanation; the guide entries retain their advice labels.

The approved reference geometry is:

| Role | Page 147 source |
| --- | --- |
| Page and palette | 185 × 240 mm; warm paper `#fff8e9`, main ink `#173e2c`, display emphasis `#a44007` |
| Title | Two lines, 45 pt Lilita One, green then deep orange; left 17 mm, top 14 mm |
| Mini-contents | Two 75.5 mm columns with 9 mm gap, starting 59 mm from top; 16 pt Lilita group headings; 10 pt Nunito Sans entries, weight 400, and folios, weight 700; 13 pt leading |
| Pictures | Proportionally cropped squares, approximately 29 mm: upper pair 29 mm and lower six 28.8 mm. Scatter in a partial checkerboard with purposeful empty cells, including pictures in the upper-right space. Preserve original files and photographic detail. |
| Folio | Lower-right Nunito Sans 7.35 pt, weight 900; 8 mm outer and ink-bottom margins; no left section label |

Use this hierarchy and thumbnail scale while varying the selected pictures, their positions and the contents arrangement to fit the new page. Eight pictures and the precise page-147 coordinates are reference choices, not a quota for every opener. Check the actual page at trim size and its contents destinations before presenting a new composition. Other opening pages remain separately scoped; do not remove their useful content or regenerate them as an incidental consequence of this rule.

Shared character comes from colour, typography and illustration language, with
different information densities. The selected cover permits natural vegetable
overflows; the earlier G2 flush-tile grid is a historical treatment, not a
constraint on this cover or on editorial pages. Rounded/asymmetric supporting fields,
small tilted ribbons and fine rules retain their existing roles. A diagnostic
entry stays open even when a contents panel has a coloured background.

Cover C remains an A4 approval and a book colour/style reference only. Preserve
its original files and the approved A4 entry pages. The compact entry adaptation
retains their useful explanations; this system does not reopen discarded sections.

All internal blank leaves use warm cream **#fff8e9**, as reaffirmed on 22 November. In the current 174-page book these are folios **4, 6, 96 and 174**, plus the two blank inside-cover review leaves. Fill the whole trim area; supplier bleed remains a separate production step. Earlier physical-proof blank-page numbers are historical. John accepted that proof’s physical quality on 28 October; the separately approved corrected cover wrap is preserved outside this interior update.

## Illustration and reuse

Whenever several plants appear together, draw them as individuals. Vary their size and placement within the spacing the technique teaches. Give each a recognisable silhouette through differences in leaf number, spread and direction. Check that the variation reads at the printed size.

For garden-grown photographic arrangements, use [Photorealistic Vegetables](skills/photorealistic-vegetables/SKILL.md). The [natural-pile cover](publication/cover-versions/version-1-1/garden-harvest-natural-pile/Allotment-Harvest.png) establishes the reference for anatomy, overlap and restrained handling marks. This treatment is also available for explicitly photographic interior commissions.

Graphic vegetable heroes use the bold simplified silhouettes, broad colour planes
and graphic highlights of the approved heroes. The
[artwork skill](../.agents/skills/vegetable-guru-artwork/SKILL.md) owns generation
and direct-reference comparison. Use existing assets before creating more.

Preserve separate visual roles: decorative heroes may be cropped; diagnostic,
planting and explanatory artwork must keep its useful detail and full meaning.
Do not redraw the latter to resemble cover vegetables. For related headers on
facing pages, use distinct compositions in the same style rather than duplicated
or mirrored images. Record allocations against the stock registry to prevent
accidental repetition. Repetition of functional symbols is intentional.

The [current whole-book preview](publication/whole-book-order-preview/REVIEW.html)
uses the accepted H1/H2 contents headers, H6 lower-page decoration and pale category key. H5
remains on the one-page guide key and H4 on the Vegetable Guides opener. H3
welcome and S1 author remain in retained proposals; that page is now omitted.
Approved original page files remain the references.

### Approved navigation and combined opener

John’s latest correction replaces the numbered three-page contents with two
simple pages. John has confirmed this structure. Contents and index pages are
now explicitly outside the layout skills’ scope; use the agreed component design
and PDF checks directly.
Each page uses one Contents title (25.5 pt), plain section titles and 10.5 pt
reading rows. Section numbers, family/topic subheadings and explanatory notes remain omitted. The later approved category key is the only contents panel. With the approved pH and turf additions, all 85 current destinations are included.
The [3 November composition](publication/contents-key-reflow/APPROVAL.json) restores
2 CSS px vertical row padding on page 5, retaining 10.5 pt type. H1/H2 decorate
the headers; H6 harvest remains 45 × 33.75 mm beneath the left column with an
8 mm top margin. The pale key spans the 160 mm text width beneath both columns:
four columns of two, 8 pt labels, 10 pt heading, about 19.7 mm overall height.
The original down-column category order is retained. H5 remains omitted.
A short deep-orange rule accents each header.
The later 30 October approval of option A colours the crop names and folios by
category without changing their positions, size or the two-column list. The
approved revised proof keeps that page clear and uses matching Troubles colours
with a paler key panel low on page 5; the how-to key stays rejected.
These reuse the current house-style stock verbatim; John accepted the illustrated
contents for integration into the full preview. The plain baseline and accepted
illustrated 4–5 proofs are retained. The current sequence puts a blank at 3,
contents facing at 4–5, blank 6 and the approved personal Introduction at 7.
The current complete preview retains John's approved opening sequence with
blank 8 / combined right-hand Vegetable Guides opener and how-to at 9;
Troubles 99 and Techniques 147 remain recto.

The shared guide-key title remains “Vegetable guides / how to use”. The
[31 October approved revision](publication/guides-intro-detail/APPROVAL.json)
uses “Vegetable Guides” with the unchanged H4 artwork, then “How to use the
guides” centred in deep orange **above three separate pale-peach panels**
(`#ffe1b7`). Retain 10.5 pt explanatory text, native calendar dates and Core Needs
values. Calendar copy uses John's UK wording and Normal planting / Extended
season headers. Difficulty has only radish 1/5 and outdoor tomato 3/5 badges,
each above its approved crop hero. Core Needs retains the dropper/wave, 1 and 5
endpoints and restored Low demand / High demand captions. The rejected third
example and numeric-only endpoint trial are superseded.

The exact accepted layout and dimensions are in the
[page source](publication/guides-intro-detail/README.md). This revision was integrated at page 9 on 2 November; the earlier
[15 October combined composition](publication/combined-guides-opening/APPROVAL.json)
remains a preserved source, not the current page.
Blank 8 / combined 9 and crop spreads beginning at 10 remain unchanged. Preserve
all earlier approved compact and A4 originals; do not back-port this revision.

## Changes and unresolved decisions

Retain the original light-green advice panels without a Top tip badge. John
[discarded the ribbon/splash proposals](publication/top-tip-panels/DECISION.json)
on 18 October; these are not a selected direction or a pending design task.

For a new page or element, begin with the closest established role and section
treatment. Any new font, colour role, type tier or structural treatment should
be a visible proposal alongside the relevant existing page. Compare individual
pages and facing spreads; maintain continuity without forcing identical layouts.
For illustrated topic summaries, use the book-design skill's
[composition workflow](../.agents/skills/vegetable-guru-book-design/references/illustrated-topic-pages.md)
to plan headers, reading order, copy/image allocation and visual revision. It
applies this system; it does not establish a new approved page template.
After John's decision, update the owning rule here (or the detailed guide
contract), the affected working implementation and its approval/source record.
Do not create another competing style guide or overwrite a frozen proof.

Cover design is complete. The next phase starts by cataloguing photographs and footage for interior artwork. The personal
introduction is approved and installed. The final
production typography checks, publication metadata, stock-dependent wrap/spine and
revised print files remain to be settled. Retain the current opening sequence
and cream blank-page treatment unless John changes them. Consult the handover
for current scope; old proposal-stage questions are not a renewed work queue. Creating this system does not
resolve them or authorise guide regeneration, publication or a physical-proof order.
