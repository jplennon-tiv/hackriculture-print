# The Vegetable Guru reflowable Kindle draft

**Submission update, 3 December:** John reports on 3 December 2026 that he clicked Publish for both Kindle editions and both are now In Review. This is user-reported, not a fresh browser verification. Live publication dates and final submitted metadata remain unverified; no additional publication or account action is authorised by this report. See [current check record](FINAL-CHECK-2026-12-03.json) for the ISBN metadata issue and remaining checks.

The current **67.3 MB Traditional measurements review EPUB** contains all 44 Vegetable Guides, 218 Troubles entries in 14 groups, 22 Growing Techniques chapters and 312 index entries. [Current EPUB](../../../output/kindle/full-draft-2026-12-03-compact-layout-v6/The-Vegetable-Guru-Traditional-Kindle-Compact-Layout.epub) · [Unpacked contents](../../../output/kindle/full-draft-2026-12-03-compact-layout-v6/epub-source/OEBPS/nav.xhtml)

The 3 December layout revision has compact single-column contents, smaller guide and troubles opening illustrations, and John-approved three-column calendars. It preserves the ISBN, publisher and approved cover. It has passed exact-file Kindle Previewer conversion (zero errors/quality issues), been checked in Amazon’s Phone and Kindle E-Reader calendar previews, and been saved in the existing unpublished KDP draft. Conversion and scoped visual evidence are recorded in [FINAL-CHECK-2026-12-03.json](FINAL-CHECK-2026-12-03.json); John has now approved the uploaded Traditional v6. Remaining release checks and publication decisions are separate from that approval.

Start with [maintenance and rebuild](MAINTENANCE.md) for final checks, source ownership, a new revision, and backup and restoration. This page records the dated EPUB revisions and their evidence.

## Metric edition and declarations — 3 December

The **67.2 MB Metric edition** is now built and uploaded separately: [Metric EPUB](../../../output/kindle/full-draft-2026-12-03-metric-v2/The-Vegetable-Guru-Metric-Kindle.epub), ISBN **978-1-0656527-5-5**, SHA-256 `8a96ed9fa37427286ad34b83c7c2f5281d1cae5e1b76c9647bbb7d66735324b9`. It carries the approved Traditional v6 layout, with 243 text/alternative-text measurement nodes converted from canonical pairs or the existing yield converter. The cover badge, photographic title edition label and rabbit-fence diagram are Metric variants rendered from native sources; the other 541 images, CSS, all 88 calendars and 1,524 links are preserved. Kindle Previewer passed the exact EPUB with Enhanced Typesetting and zero errors/quality issues. [Metric build receipt](../../../output/kindle/full-draft-2026-12-03-metric-v2/BUILD-CHECKS.json) · [Review evidence](../../../output/kindle/full-draft-2026-12-03-metric-v2/REVIEW-CHECKS.json) · [Metric KDP draft](https://kdp.amazon.com/en_US/title-setup/kindle/ACVG9MRIX1UED/content). Amazon conversion completed; scoped Phone preview checked; no open quality issues; final Save Successful observed; unpublished.

Both drafts use John’s 3 December screenshot declaration: Texts **Some sections, with extensive editing**; Images **Many AI-generated images, with extensive editing**; tool **ChatGPT / OpenAI** for each; Translations **None**. DRM is off. Both editions are In Review according to John; neither is confirmed live. John approved **£6.99 / 35% royalties for both editions on 3 December**, and both KDP pricing pages confirmed Save Successful. Each displays **£0 delivery / £2.45 UK royalty**. Select remains unchecked and undecided.

## Compact contents, illustrations and calendars — 3 December

John requested closer spacing in every contents list, smaller crop illustrations below guide introductions, more readable calendars, and smaller illustrations opening each Troubles group. Kindle conversion retained excessive gaps in the two-column lists, so the final revision uses compact single-column lists: 160 linked entries across the main and three section contents. All 44 guide heroes now use 26% width (capped at 6.5em); all 14 Troubles group illustrations use 40% (capped at 11em). Diagnostic artwork and all original image files are preserved.

After the seven-column calendar trial became too small on Amazon's narrow Phone preview, John approved three columns. Each of the 88 six-month calendars now uses Month, the sow/plant task(s), and Harvest. For crops with several establishment tasks, the middle cell lists the tasks active that month with their original usual/less-usual symbols; an unlisted task is outside its indicated months. The cell's accessible label also retains every task's status. All **1,416 task-month states** are checked against the predecessor.

[Rebuild script](compact_layout_revision.py) · [Semantic calendar audit](audit_compact_calendars.py) · [Build receipt](../../../output/kindle/full-draft-2026-12-03-compact-layout-v6/BUILD-CHECKS.json). Rebuild into a fresh destination; the script starts from the verified ISBN-and-cover predecessor and incorporates all four changes. Native and Amazon evidence, limitations and exact uploaded hash are in the final-check record. Earlier trials remain checkpoints and are not current candidates. Print masters remain unchanged.

## ISBN, publisher, cover and reference corrections — 3 December

The new review candidate starts from the verified Original Trade-Offs Table EPUB. Only five of its 639 package members changed: the text title/copyright page, Introduction, greenhouse seasons chapter, package metadata and embedded cover. The other 634 members match byte for byte. ISBN **978-1-0656527-2-4** and **Hackriculture** are now visible and included in metadata; the package has a new UUID and modification date. The Introduction no longer refers to facing pages. The autumn greenhouse paragraph links directly to Lettuce and Oriental Leaves instead of printed page numbers.

The listing JPEG and embedded cover are identical, 1974 × 2560 pixels, RGB, rendered from the approved 22 November native front PDF. Its checksum was verified against the cover approval. This replaces the older 1100 × 1430 raster working image while retaining the approved artwork and proportions. [Listing cover](../../../output/kindle/full-draft-2026-12-03-isbn-and-cover/The-Vegetable-Guru-Traditional-Kindle-Cover.jpg) · [Build receipt](../../../output/kindle/full-draft-2026-12-03-isbn-and-cover/BUILD-CHECKS.json)

Package checks pass for 89 reading documents, 1,524 internal links and 544 images. Six preserved print PDF checksums still match. Kindle Previewer 3.77.1 converted the exact EPUB with Enhanced Typesetting, zero errors and zero quality issues; the embedded EPUB inside its KPF matches the review file byte for byte. [Conversion report](../../../output/kindle/full-draft-2026-12-03-isbn-and-cover/kindle-previewer/Summary_Log.csv) · [Current final-check status](FINAL-CHECK-2026-12-03.json)

Rebuild into a **fresh** destination with `isbn_and_cover_revision.py`; its default destination is immutable once created. All prior EPUBs and print masters are preserved. This is a review candidate, not a release approval.

## Original Cultivation trade-offs table restored

The original three-column **What are the trade-offs?** table and its stylesheet match the EPUB that preceded the panel trial byte for byte. **Organic growing · Rotation & planning** carries forward. The six approved print PDF checksums match. [Build checks](../../../output/kindle/full-draft-2026-12-03-trade-offs-table/BUILD-CHECKS.json)

Chromium and WebKit showed the restored table and verified the rotation link from Contents. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and reported zero errors or quality issues. [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-03-trade-offs-table/kindle-previewer/Summary_Log.csv)

Rebuild from the verified Trade-Offs panel trial and Nutrients and Rotation EPUBs with `python3 docs/publication/kindle-full-draft-2026-12-01/trade_offs_table_revision.py` from the repository root using the existing Python dependencies.

## Cultivation trade-offs panel trial and rotation heading

[Trade-Offs panel trial EPUB](../../../output/kindle/full-draft-2026-12-03-trade-offs/The-Vegetable-Guru-Kindle-Draft-Trade-Offs.epub)

**What are the trade-offs?** uses the grey, rounded Common problems panel style. Each of the six topics has separate Digging and No-dig entries with **Pro:** and **Con:** lead-ins. All 24 advice lines match the source table. **Organic growing · Rotation & planning** follows the same heading pattern as the neighbouring Organic growing chapters. Package checks verified 1,522 internal links, 544 images and six approved print PDFs. [Trade-offs panel preview](../../../output/kindle/full-draft-2026-12-03-trade-offs/Trade-Offs-Panel-Preview.png) · [Build checks](../../../output/kindle/full-draft-2026-12-03-trade-offs/BUILD-CHECKS.json)

Chromium and WebKit kept each topic with both sets of advice at four reading sizes. The panel heading stayed with its first topic. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and reported zero errors or quality issues. [Browser checks](../../../output/kindle/full-draft-2026-12-03-trade-offs/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-03-trade-offs/kindle-previewer/Summary_Log.csv)

Rebuild from the verified Nutrients and Rotation EPUB with `python3 docs/publication/kindle-full-draft-2026-12-01/trade_offs_revision.py` from the repository root using the existing Python dependencies.

## Nutrient cycles and Rotation & planning

[Nutrients and Rotation EPUB](../../../output/kindle/full-draft-2026-12-03-nutrients-and-rotation/The-Vegetable-Guru-Kindle-Draft-Nutrients-and-Rotation.epub)

The nutrient panel uses **Micronutrients (various)**, **What they do** and **Capture, store and use them**. The inline shortcut row in **Rotation & planning** is removed. The chapter still contains all three topics and opens from Contents and Growing Techniques. Package checks verified 1,522 internal links, 544 images and all six approved print PDF checksums. [Build checks](../../../output/kindle/full-draft-2026-12-03-nutrients-and-rotation/BUILD-CHECKS.json)

Chromium and WebKit verified the nutrient panel and rotation navigation at three reading sizes. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and reported zero errors or quality issues. [Browser checks](../../../output/kindle/full-draft-2026-12-03-nutrients-and-rotation/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-03-nutrients-and-rotation/kindle-previewer/Summary_Log.csv)

Rebuild from the verified Guide Lead-ins EPUB with `python3 docs/publication/kindle-full-draft-2026-12-01/nutrients_and_rotation_revision.py` from the repository root using the existing Python dependencies.

## Bold lead-ins across the Vegetable Guides

[Guide Lead-ins EPUB](../../../output/kindle/full-draft-2026-12-03-guide-lead-ins/The-Vegetable-Guru-Kindle-Draft-Guide-Lead-Ins.epub)

The full-guide audit covered both print folios for each of the 44 guides, including the approved Outdoor Tomato replacement page. The Kindle draft retains all 97 planting lead-ins and restores 227 bold step numbers, three Mushroom lead-ins and the Chicory figure lead-in **Forcing winter chicons**. The Mushroom lead-ins are **Prepare the straw**, **Add the oyster spawn** and **Button and chestnut mushrooms.** Aubergine's two plain step numbers match the print master. The wording and all six approved print PDF checksums match. [Build checks by guide](../../../output/kindle/full-draft-2026-12-03-guide-lead-ins/BUILD-CHECKS.json) · [Mushroom preview](../../../output/kindle/full-draft-2026-12-03-guide-lead-ins/Mushroom-Guide-Lead-Ins-Preview.png)

Chromium and WebKit rendered the restored emphasis at four reading sizes. The earlier checks for planting illustrations and their labels still pass. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and reported zero errors or quality issues. [Browser checks](../../../output/kindle/full-draft-2026-12-03-guide-lead-ins/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-03-guide-lead-ins/kindle-previewer/Summary_Log.csv)

Rebuild from the verified Planting Lead-ins EPUB with `python3 docs/publication/kindle-full-draft-2026-12-01/guide_lead_ins_revision.py` from the repository root using the existing Python dependencies.

## Bold lead-ins in Sowing & planting

[Planting Lead-ins EPUB](../../../output/kindle/full-draft-2026-12-03-planting-lead-ins/The-Vegetable-Guru-Kindle-Draft-Planting-Lead-Ins.epub)

The Kindle draft restores 97 bold lead-ins from the approved print master across all 44 guides, including the numbered Chicory steps and Starting a mushroom kit. Runner Bean now starts its three paragraphs with **Set the poles**, **Sow** and **Plant out**. The build checks record the print folio and exact lead-ins for each guide. The wording matches the preceding EPUB, and the six approved print PDF checksums match. [Runner Bean preview](../../../output/kindle/full-draft-2026-12-03-planting-lead-ins/Runner-Bean-Planting-Lead-Ins-Preview.png) · [Build checks by guide](../../../output/kindle/full-draft-2026-12-03-planting-lead-ins/BUILD-CHECKS.json)

Chromium and WebKit rendered all 97 lead-ins in bold at four reading sizes, with the planting artwork and its labels still together. Kindle Previewer converted the full EPUB with Enhanced Typesetting and reported zero errors or quality issues. [Browser checks](../../../output/kindle/full-draft-2026-12-03-planting-lead-ins/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-03-planting-lead-ins/kindle-previewer/Summary_Log.csv)

Rebuild from the verified Title and Planting EPUB with `python3 docs/publication/kindle-full-draft-2026-12-01/planting_lead_ins_revision.py` from the repository root using the existing Python dependencies.

## Title pages and Sowing & planting audit

[Title and Planting EPUB](../../../output/kindle/full-draft-2026-12-03-title-and-planting/The-Vegetable-Guru-Kindle-Draft-Title-and-Planting.epub)

The cover is followed by the text title page, then the photographic title page. The Introduction ends with the italicised *John Lennon — Cornwall, England, November 2026.*

The illustrations and captions in all 44 planting sections were compared with print folios 9–95, including Starting a mushroom kit. Runner Bean has three complete, selectable captions aligned directly under the original drawings. Sweet Corn's artwork no longer includes clipped heading fragments. Celeriac and Onions and Shallots have their alternative text in the correct illustration order. The planting advice, the guides' existing destinations and six approved print PDFs were verified. [Runner Bean preview](../../../output/kindle/full-draft-2026-12-03-title-and-planting/Runner-Bean-Planting-Preview.png) · [Build checks](../../../output/kindle/full-draft-2026-12-03-title-and-planting/BUILD-CHECKS.json)

Chromium and WebKit kept each planting figure with its label at four reading sizes, including the narrow view with large type. All three Runner Bean captions stayed with their drawings and its section heading. [Browser checks](../../../output/kindle/full-draft-2026-12-03-title-and-planting/BROWSER-CHECKS.json)

Kindle Previewer converted the full EPUB with Enhanced Typesetting and reported zero errors or quality issues. [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-03-title-and-planting/kindle-previewer/Summary_Log.csv)

Rebuild from the verified Growing Techniques Audit EPUB with `python3 docs/publication/kindle-full-draft-2026-12-01/title_and_planting_revision.py` from the repository root using the existing Python dependencies.

## Growing Techniques navigation and figure audit

[Growing Techniques Audit EPUB](../../../output/kindle/full-draft-2026-12-02-techniques-audit/The-Vegetable-Guru-Kindle-Draft-Techniques-Audit.epub)

The audit covered the 25 print folios, 24 Kindle topic openings and 47 figures in Growing Techniques. **Supports · Stakes, cages and wind** now begins a fresh page with its two navigation links and introductory paragraph. Its existing Contents destination stays at `#f159`, and the earlier Netting continuation follows the same page-opening rule. [Supports preview](../../../output/kindle/full-draft-2026-12-02-techniques-audit/Supports-Continuation-Preview.png)

The **Digging and No-dig** labels and their explanations now sit directly under their own photographs as selectable captions. **Smothering** marks the two pictured stages, 1 and 3, with stage 2 retained in the instructions. The compost cycle labels appear in the diagram and its alternative text. Eight other figure groups use a bounded image size to keep headings and captions with the artwork when the text is large. [Digging comparison](../../../output/kindle/full-draft-2026-12-02-techniques-audit/Digging-Comparison-Preview.png) · [Smothering](../../../output/kindle/full-draft-2026-12-02-techniques-audit/Smothering-Preview.png)

Chromium and WebKit passed 192 navigation-opening checks and 376 figure checks across four sizes. All destination IDs, link order and Techniques tables match the preceding EPUB. Package verification covered 1,525 links, 544 images and six approved print PDF checksums. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and zero reported errors or quality issues. [Build checks](../../../output/kindle/full-draft-2026-12-02-techniques-audit/BUILD-CHECKS.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-techniques-audit/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-02-techniques-audit/kindle-previewer/Summary_Log.csv)

Rebuild from the verified Families, Turf and Netting EPUB using the same Python dependencies as the preceding revision. Run `python3 docs/publication/kindle-full-draft-2026-12-01/techniques_audit_revision.py` from the repository root.

## Earlier guide families, buried turf and temporary netting

[Families, Turf and Netting EPUB](../../../output/kindle/full-draft-2026-12-02-family-turf-netting/The-Vegetable-Guru-Kindle-Draft-Families-Turf-and-Netting.epub)

All 44 guide openings restore the book's seven growing-group names with the requested **Family:** prefix. The line sits at the top right, alongside the navigation when there is space. [Broad Bean example](../../../output/kindle/full-draft-2026-12-02-family-turf-netting/Broad-Bean-Family-Preview.png)

The Kindle copy of the buried-turf photograph marks topsoil, turf grass-side down and loosened subsoil with 1–2–3. The original labels now form the live key directly under the image. The source photograph and print pages are preserved. **Netting · Temporary netting frames** starts on a new page with its navigation and opening paragraph. [Numbered turf figure](../../../output/kindle/full-draft-2026-12-02-family-turf-netting/Buried-Turf-Preview.png) · [Netting opening](../../../output/kindle/full-draft-2026-12-02-family-turf-netting/Temporary-Netting-Preview.png)

Chromium and WebKit passed the heading, figure and page-flow checks at three settings. Package verification covered 1,525 internal links, 544 image assets and all six approved print PDF checksums. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and zero reported errors or quality issues. [Build and sources](../../../output/kindle/full-draft-2026-12-02-family-turf-netting/BUILD-CHECKS.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-family-turf-netting/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-02-family-turf-netting/kindle-previewer/Summary_Log.csv)

Rebuild using the verified Contents and Troubles EPUB, the earlier navigation-group source and the approved turf photograph. Run `python3 docs/publication/kindle-full-draft-2026-12-01/detail_fixes_revision.py` from the repository root with the same Python dependencies as the preceding revision.

## Earlier text title, Contents and Troubles group openings

[Contents and Troubles EPUB](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/The-Vegetable-Guru-Kindle-Draft-Contents-and-Troubles.epub)

The selectable title page uses the Lilita font from the approved photographic title, with the SIL licence packaged alongside it. The publication line reads **Published in 2026**, with **ISBN [to be supplied]** below the existing copyright copy. The page fits at all four tested settings. [Text-title preview](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/Text-Title-Preview.png)

The native Kindle Contents presents Vegetable Guides, Vegetable Troubles and Growing Techniques in three grey panels. Links use two columns where space permits and one on narrow screens. Its original navigation hierarchy, destinations and link order are preserved. The Vegetable Troubles landing page uses two panels, A–M and N–Z. Each of the 14 Troubles groups reuses one appropriate guide illustration after its introduction. The illustration and introduction share a page at the three standard reading settings tested. On the narrow view with 26-pixel text, the illustrations flow to the following page. [Contents preview](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/Contents-Preview.png) · [Cucurbit example](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/Cucurbit-Troubles-Preview.png)

All 44 guides use the existing grey panel treatment for Sowing & planting, including **Starting a mushroom kit**. Final tips retains the icons and wrapping layout, with the grey fill and border removed. [Sowing & planting](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/Sowing-and-Planting-Preview.png) · [Final tips](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/Final-Tips-Preview.png)

Chromium and WebKit checked the title, Contents and all guide and Troubles group layouts at four settings. Package verification covered 1,525 internal links, 544 image assets and all six approved print PDF checksums. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and zero reported errors or quality issues. [Build and asset sources](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/BUILD-CHECKS.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-02-contents-and-troubles/kindle-previewer/Summary_Log.csv)

Rebuild from the repository root using the verified front-matter revision, the approved title font and Python with PyMuPDF, Pillow and pypdf. Run `python3 docs/publication/kindle-full-draft-2026-12-01/navigation_layout_revision.py`.

## Earlier opening pages, Quick facts trial and Techniques corrections

[Front-matter revision EPUB](../../../output/kindle/full-draft-2026-12-02-front-matter/The-Vegetable-Guru-Kindle-Draft-Front-Matter-Revision.epub)

The photographic title page again shows the copyright and rights notice on its sage footer. The following page repeats the title, edition and legal copy as selectable text. In the Introduction, the 1991 garden follows the opening paragraph and the YouTube still follows the third paragraph. Each image keeps its original caption. [Title-page preview](../../../output/kindle/full-draft-2026-12-02-front-matter/Photographic-Title-Preview.png) · [Introduction preview](../../../output/kindle/full-draft-2026-12-02-front-matter/Introduction-Preview.png)

The three section openers pair cropped versions of the approved photographs and original title lettering with responsive links. Vegetable Guides and Vegetable Troubles use alphabetic groups. Growing Techniques uses the six print subject groups. All 80 links retain their destinations and order. [Guides](../../../output/kindle/full-draft-2026-12-02-front-matter/Vegetable-Guides-Preview.png) · [Troubles](../../../output/kindle/full-draft-2026-12-02-front-matter/Vegetable-Troubles-Preview.png) · [Techniques](../../../output/kindle/full-draft-2026-12-02-front-matter/Growing-Techniques-Preview.png)

Nutrient cycles and Main vegetable families use grey panels with four and seven entries respectively. The remaining Techniques tables match the previous EPUB. Duplicate Rabbit fence and greenhouse footprint labels were removed from the body text and represented in the diagrams’ alternative text. The rabbit and deer lead-ins and the three greenhouse installation steps are bold, as in print. [Nutrient cycles preview](../../../output/kindle/full-draft-2026-12-02-front-matter/Nutrient-Cycles-Preview.png)

The review trial starts Quick facts on a new page in all 44 guides. The first fact stays with its heading. Chromium and WebKit passed 264 simulated page-boundary checks across three sizes. The package verified all 1,525 internal links and all six approved print PDF checksums. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and zero reported errors or quality issues. [Build and sources](../../../output/kindle/full-draft-2026-12-02-front-matter/BUILD-CHECKS.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-front-matter/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-02-front-matter/kindle-previewer/Summary_Log.csv)

Rebuild from the repository root using the verified approved-design EPUB, layered artwork and Python with PyMuPDF, Pillow and pypdf. Run `python3 docs/publication/kindle-full-draft-2026-12-01/front_matter_revision.py`.

## Earlier approved guide designs and photographic title page

[66.4 MB approved-design EPUB](../../../output/kindle/full-draft-2026-12-02-approved-design/The-Vegetable-Guru-Kindle-Draft-Approved-Design.epub)

John approved the Broad Bean and Kale design on 2 December and requested the full rollout and the wheelbarrow title page. The title artwork follows the cover and precedes Contents. It uses the approved layered title, with the existing Kindle copyright reproduced as live text immediately below. All three section openers now link back to Contents. [Approved pilot](../kindle-guide-icons-pilot-2026-12-02/README.md) · [Title-page preview](../../../output/kindle/full-draft-2026-12-02-approved-design/Kindle-Photographic-Title-Preview.png)

All guides use the approved grey panels, ratings, rounded calendars with larger dots, and responsive Final tips. The 306 illustrated Common problems entries combine Key risks and the former Pests & Diseases table using **Symptom:** and **Cure:**. Eleven entries use the existing inspection icon where the approved artwork library has no specific match. The print master supplied all 106 Final tips and their icons. Recovering the print panel boundary restored three tips and corrected ten pest-table rows that contained part of a tip. All 79 guide See also links resolve in the full book.

Chromium and WebKit checked all 44 guides at three widths, including 320 pixels with 26-pixel text. All 3,588 heading and opening-content checks passed at the tested settings. Package verification covered 1,525 internal links, 544 images and all six approved print PDF checksums. Kindle Previewer converted the exact EPUB with Enhanced Typesetting and zero reported errors or quality issues. [Build and sources](../../../output/kindle/full-draft-2026-12-02-approved-design/BUILD-CHECKS.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-approved-design/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-02-approved-design/kindle-previewer/Summary_Log.csv)

Rebuild from the repository root using the verified navigation-group EPUB and full-quality approved PDFs. With Node 24, macOS `sips`, Python 3.11 or later, PyMuPDF, Pillow, pypdf and lxml available, run `python3 docs/publication/kindle-full-draft-2026-12-01/apply_guide_design.py`.

## Earlier Contents and section navigation revision

[64.8 MB navigation-group EPUB](../../../output/kindle/full-draft-2026-12-02-navigation-groups/The-Vegetable-Guru-Kindle-Draft-Troubles-Group-Navigation.epub)

Every vegetable guide starts with **Contents | Vegetable Guides**. The 14 Troubles group introductions start with **Contents | Vegetable Troubles**. All 218 individual Troubles entries add a third link back to their own group. For example, Cabbage Caterpillars in the Brassica chapter opens with **Contents | Vegetable Troubles | Brassica Troubles**. Each entry’s navigation, title and diagnostic illustration share the existing page-opening group. Index links to individual entries land at the navigation line.

All 24 titled Techniques topics open with **Contents | Growing Techniques**. The 22 chapter files start on a fresh reading page. Two titled continuations flow within their chapters. The link stays immediately above each title.

The package verified 1,697 internal links and all six print PDF checksums. Browser tests covered all 218 entry link lines at 320, 375 and 760 pixels and followed the group links to all 14 introductions at each width. Longer link lines wrap when space is tight. The reading order, page-break rules and all 435 image files match the previous navigation revision. [Navigation checks](../../../output/kindle/full-draft-2026-12-02-navigation-groups/NAVIGATION-CHECKS.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-navigation-groups/BROWSER-CHECKS.json) · [Group links and content comparison](../../../output/kindle/full-draft-2026-12-02-navigation-groups/GROUP-LINK-CHECKS.json)

Kindle Previewer converted the EPUB with Enhanced Typesetting and reported zero errors or quality issues. Its phone view showed all three links above Cabbage Caterpillars on one line at Bookerly size 4. [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-02-navigation-groups/kindle-previewer/Summary_Log.csv)

## Vegetable Guides revision

Every guide has compact Difficulty and Harvest seasons lines with the original season symbols. Quick Facts, Core Needs and Key Risks use the print artwork. Core Needs and Difficulty retain their textual scores beside five squares.

All 44 opening reminder panels on the guides’ second print pages were omitted from the ebook. All 103 Final Tips items match the earlier draft. The Appendix is omitted. The index points readers to the Runner Bean calendar key and to Perennial Crops in Rotation & planning. The Oriental Leaves rotation note also points to Rotation & planning.

Kindle Previewer converted the draft with Enhanced Typesetting and reported zero quality issues. The Broad Bean phone preview showed Key Risks followed directly by Soil & preparation. At that setting the engine split a Quick Facts row across screens. Package checks verified 923 internal links and all six print PDF checksums. All 44 guides passed the layout checks at 320, 375 and 760 pixels. [Guide inventory](../../../output/kindle/full-draft-2026-12-02-guide-edition/GUIDE-REVISION-INVENTORY.json) · [Content comparison](../../../output/kindle/full-draft-2026-12-02-guide-edition/CONTENT-PARITY.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-guide-edition/BROWSER-CHECKS.json) · [Kindle Previewer report](../../../output/kindle/full-draft-2026-12-02-guide-edition/kindle-previewer/Summary_Log.csv)

Rebuild this revision using the verified production EPUB as input. On the Mac with Node 24, ImageMagick and `sips` available, run `python3 docs/publication/kindle-full-draft-2026-12-01/guide_edition.py`. If the source EPUB needs rebuilding, use the production build instructions below.

The source compost-caption revision is **63.6 MB (63,630,568 bytes)**. It includes 44 Vegetable Guides, 218 Troubles entries in 14 groups, 22 Growing Techniques chapters, the appendix and 314 linked index entries. [Source EPUB](../../../output/kindle/full-draft-2026-12-02-compost-caption/The-Vegetable-Guru-Kindle-Draft-Compost-Caption-Revision.epub) · [Editable contents and XHTML](../../../output/kindle/full-draft-2026-12-02-compost-caption/epub-source/OEBPS/nav.xhtml)

## Numbered compost bins

The Kindle photo shows markers 1, 2 and 3 on the three bin doors from left to right. A single numbered caption underneath preserves the approved Filling, Rotting and Ready wording as live text. The figure and all three lines stayed together in browser pagination at 760, 375 and 320 pixels, including 26-pixel type at the narrowest width. The approved photo checksum matches and all six approved print PDFs passed their checksum checks. [Figure preview](../../../output/kindle/full-draft-2026-12-02-compost-caption/Numbered-compost-bins-preview.png) · [Content comparison](../../../output/kindle/full-draft-2026-12-02-compost-caption/COMPOST-PARITY.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-compost-caption/COMPOST-BROWSER-CHECKS.json)

Kindle Previewer converted the revised EPUB with Enhanced Typesetting. On its phone profile at Bookerly size 4, the photo and all three numbered caption lines appear together.

## Troubles page breaks

All 218 Troubles entries now start on a new page, with the title and its original diagnostic illustration together where space allows. The rule follows the entry if the text is edited. The introduction to each Troubles group has its own opening page. The 27 print-folio link targets within groups now sit on the corresponding entry openings, preventing empty pages at these boundaries. Reading content, artwork, live tables and the three main section starts match the prior draft. [Package checks](../../../output/kindle/full-draft-2026-12-02-troubles-page-breaks/EPUB-CHECKS.json) · [Content comparison](../../../output/kindle/full-draft-2026-12-02-troubles-page-breaks/PAGE-BREAK-PARITY.json)

Browser pagination checked all 14 Troubles groups at 420 × 660 pixels with 17-pixel text, 590 × 820 pixels with 19-pixel text, and 320 × 560 pixels with 26-pixel text. All 218 titles started a page and all 218 illustrations appeared on the title page at each setting. No empty pages were found. [Render checks](../../../output/kindle/full-draft-2026-12-02-troubles-page-breaks/PAGE-BREAK-RENDER-CHECKS.json)

Kindle Previewer converted the final EPUB with Enhanced Typesetting. Mealy Aphid and Turnip Mosaic Virus both started with their title and illustration on the phone profile at Bookerly size 4. The page immediately before Mealy Aphid showed the preceding entry’s Prevention advice.

## Troubles and main section starts

All 218 Troubles entries now put the original diagnostic illustration immediately below the entry title, with the crop and symptom labels before Identification, Fix and Prevention. The title and image share a keep-together group. Every pair stayed together at all four tested browser sizes, including 320 × 560 pixels with 26-pixel text. Apple Books showed the Black Bean Aphid pair and Kindle Previewer showed both Black Bean Aphid and No Pods at Bookerly size 4. The words, alt text and all artwork files match the preceding revision. [Package checks](../../../output/kindle/full-draft-2026-12-02-troubles-and-sections/EPUB-CHECKS.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-troubles-and-sections/TROUBLES-BROWSER-CHECKS.json) · [Content comparison](../../../output/kindle/full-draft-2026-12-02-troubles-and-sections/TROUBLES-PARITY.json)

Vegetable Guides, Vegetable Troubles and Growing Techniques each start in their own reading document. All three explicitly request the first page of a fresh spread when a reader supports the EPUB spread setting. Apple Books showed Vegetable Guides starting on the left of its own spread. In Kindle Previewer’s single-page phone view, one page turn took the reader from the end of Troubles to the Growing Techniques opener. [EPUB spread placement](https://www.w3.org/TR/epub-33/#sec-package-spread)

## Previous page-flow revision

The audit examined the headings and their neighbouring content in all 89 EPUB documents. The approved print PDF helped identify figures that sat beside their own headings in print. Ten headings now precede the illustration they introduce, including the keyhole beds, the pea support and the temporary netting frames.

The tested keep-together rule now applies to 80 headings with illustrations, six figures with short labels, 218 Troubles titles with their crop and symptom labels, and 92 sequences of consecutive headings. The associated paragraphs and long tables can still flow across pages. The tall buried-turf diagram has a smaller maximum display width, using the same image file.

Browser pagination checked all 89 documents at three settings. All 396 groups stayed together at 375 × 640 and 740 × 850 pixels. At 320 × 560 pixels with 26-pixel text, 394 groups stayed together. The first path example and the compost-bin stages can span pages at that setting. All 359 images and 228 tables match the previous EPUB, 883 internal links resolve and all six approved print checksums match. [Page-flow inventory](../../../output/kindle/full-draft-2026-12-02-flow/FLOW-INVENTORY.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-flow/FLOW-BROWSER-CHECKS.json) · [Package checks](../../../output/kindle/full-draft-2026-12-02-flow/EPUB-CHECKS.json) · [Content comparison](../../../output/kindle/full-draft-2026-12-02-flow/FLOW-PARITY.json)

Apple Books showed the wigwam heading with its photo and caption and kept the Black Bean Aphid title with its crop and symptom labels. Kindle Previewer converted the final EPUB with Enhanced Typesetting and displayed the buried-turf heading, diagram and caption together on the phone profile at Bookerly size 4.

## Previous heading and caption revision

The draft rejoins 14 headings across six Techniques chapters where print line breaks became separate headings. Each heading can still wrap naturally as readers adjust text size. In “Beds and paths continued”, the finger-path and leaf-pattern examples each have their own photo, caption and explanation, followed by the shared advice. The surrounding Techniques now have 25 captioned figures in total. The existing composed sequences retain their artwork.

Package checks verified all 359 image files, 228 tables, 883 links and six approved print checksums. Each affected chapter retains the same wording and punctuation. The two path examples each kept their photograph, caption and explanation together in browser pagination at 760, 420 and 270 pixels, including 26-pixel text at the narrowest width. [Package checks](../../../output/kindle/full-draft-2026-12-02-layout/EPUB-CHECKS.json) · [Content comparison](../../../output/kindle/full-draft-2026-12-02-layout/LAYOUT-PARITY.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-02-layout/LAYOUT-BROWSER-CHECKS.json)

Apple Books showed each photograph with its full caption and explanation, and displayed “Look below the surface” and “Put it within easy reach” as single headings. Kindle Previewer converted the revision with Enhanced Typesetting. On its phone profile at Bookerly size 10, each caption remained beneath the correct photograph, with the explanation beginning on the same page and continuing onto the next.

## Tables

The draft uses **228 native XHTML tables**, of which 226 restore information previously linearised or rasterised. Nutrient cycles follows the print table with three columns and four nutrients. The four-year rotation table restores the original orientation and 16 bed assignments. The digging comparison uses one column per method, with both pro and con in each method cell. This keeps the two methods adjacent while giving the copy more width on small screens.

Every vegetable guide has tabular Quick facts, Core needs and Pests & diseases. The growing calendars and Appendix runner bean example use two aligned half-year tables so month-to-month relationships remain visible. Symbols distinguish usual, less usual and unmarked months independently of colour. The Appendix also restores the vegetable-groups table. [Table inventory](../../../output/kindle/full-draft-2026-12-01-tables/TABLE-INVENTORY.json)

Package checks verified all table extents and headers and 883 internal links. The parity check confirmed all 1,416 guide calendar cells, 461 quick facts, and 306 pest and disease rows against the previous draft. All 359 retained images match byte for byte. The appendix calendar is now live text, replacing its single image. Six print PDF checksums matched. [Package checks](../../../output/kindle/full-draft-2026-12-01-tables/EPUB-CHECKS.json) · [Content parity](../../../output/kindle/full-draft-2026-12-01-tables/CONTENT-PARITY.json) · [Browser checks](../../../output/kindle/full-draft-2026-12-01-tables/BROWSER-CHECKS.json)

Apple Books displayed all three nutrient columns on a 414-pixel reading page. Longer entries carry onto the next page at its current text size. Kindle Previewer converted the full draft with Enhanced Typesetting, showed three columns on its large-type phone profile and recognised all 228 tables in the Tables view. Browser checks verified the grids at 320, 375 and 768 pixels, including 26 px text on the 375 px profile. [Amazon's reflowable-table guidance](https://kdp.amazon.com/en_US/help/topic/GZ8BAXASXKB5JVML)

## Artwork

The build uses the full-quality, approved 170-folio production interior and the latest Outdoor Tomatoes, Perennial Crops and rotation wording. Standalone masters supply the crop heroes, diagnostics, Techniques photographs and rebuilt sequences wherever available. The earlier artwork audit recorded dimensions, placement and provenance for its **360** packaged assets, including the approved original image objects used from component proofs and the production PDF. Diagrams that require the approved page composition use the production artwork, with flat print backgrounds removed from the planting strips and selected technical figures. [Artwork and source audit](../../../output/kindle/full-draft-2026-12-01-artwork/BUILD-CHECKS.json) · [Print approval](../interior-corrected-refresh-2026-11-30/SET-APPROVAL.json)

The compost photograph uses its approved **1,030 × 1,030** crop at native size. The seaweed photograph uses its approved 1,850-pixel crop, exported at **1,200 × 1,200**. Both came from 4K stills and retain their recorded colour treatment. The smothering photos form one picture with a transparent gap. The explanatory paragraph and three steps remain live book text. The two rotation examples, double digging, no-dig, staking and other linked figures also keep their related pictures together. [Nutrient photos and crops](../overnight-2026-11-19/techniques/page-149-square-review/APPROVAL.json)

## Effects of the lighter PDF

All **170 pages** match for native text and its positions, page boxes, link positions and destinations. The two PDFs contain the same **677 links, 88 bookmarks and 33 layer switches**. The browsing export resamples and recompresses images. Enlarging a small print photograph can expose softness, compression and slight colour differences. Cropping a laid-out page can also capture adjacent paper or a line of type. The full-resolution source addresses sampling, while using standalone masters addresses adjacent layout material. [Independent PDF comparison](../../../output/kindle/full-draft-2026-12-01-artwork/SOURCE-PDF-COMPARISON.json) · [Browsing export checks](../interior-corrected-refresh-2026-11-30/BROWSING-CHECKS.json)

The EPUB audit found three separate conversion errors and corrected them. Nutrient cycles now links directly to Rotation & planning. The digging comparison preserves each topic and its four cells. The Introduction now reads from the approved text so the photograph caption stays outside the prose. The other XHTML text matches the prior draft. [Approved Introduction text](../artwork-proposals/2026-11-25-introduction-oval-layout-01/Introduction-Text.txt)

## Previous artwork revision

The previous 63.7 MB artwork EPUB and the 27.7 MB initial review copy are available for comparison. [Artwork EPUB](../../../output/kindle/full-draft-2026-12-01-artwork/The-Vegetable-Guru-Kindle-Draft-Artwork-Revision.epub) · [Initial EPUB](../../../output/kindle/full-draft-2026-12-01/The-Vegetable-Guru-Kindle-Draft.epub)

Apple Books displayed the remade smothering pair together with no paper or clipped type, with the three steps immediately beneath. The compost and seaweed photographs rendered as sharp-edged, standalone images. The package verifier checked 89 XHTML documents, 86 contents destinations, 883 internal links, 360 images, 322 source files and six approved print checksums. [Package checks](../../../output/kindle/full-draft-2026-12-01-artwork/EPUB-CHECKS.json)

Kindle Previewer converted the final EPUB with Enhanced Typesetting and 5,356 locations. The paired smothering photos held together on the tablet profile and on the phone profile at Bookerly sizes 4 and 10. At the largest font the surrounding prose reflows across several pages. Browser checks loaded all 360 images across all 89 documents at 320, 375 and 768 pixels without horizontal overflow and followed representative contents, troubleshooting and index links. [Browser checks](../../../output/kindle/full-draft-2026-12-01-artwork/BROWSER-CHECKS.json)

The compost-caption source EPUB measured 63.6 MB locally. Amazon’s chargeable download size remains unknown, and £6.99 remains a proposal. The file remains a local draft. Release proofreading, physical-device proofing, final cover and publication metadata remain open. [Pricing research](../pricing-2026-12-01/README.md) · [Kindle Create and Print Replica assessment](../kindle-sample-2026-12-01/README.md)

## Earlier base extractor

These commands generate and verify the **2 December Compost Caption** source EPUB. Follow the [maintenance guide](MAINTENANCE.md#rebuild-and-recovery-routes) for the current EPUB and for adapting the extractor to new copy or data. Use Python 3.11 or later, PyMuPDF, Pillow, lxml, Node.js and macOS Arial.

```sh
python3 docs/publication/kindle-full-draft-2026-12-01/build.py
python3 docs/publication/kindle-full-draft-2026-12-01/verify.py
```
