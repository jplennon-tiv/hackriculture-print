# Maintain the reflowable Vegetable Guru

**Submission update, 3 December:** John reports on 3 December 2026 that he clicked Publish for both Kindle editions and both are now In Review. This is user-reported, not a fresh browser verification. Live publication dates and final submitted metadata remain unverified; no additional publication or account action is authorised by this report. See [current check record](FINAL-CHECK-2026-12-03.json) for the ISBN metadata issue and remaining checks.

[Current EPUB and revision history](README.md) · [Project handover](../../handover/START-HERE.md) · [Shared data rules](../../../SHARED-DATA.md)

## Pick up the release candidate

Use the [3 December checked compact-layout review EPUB](../../../output/kindle/full-draft-2026-12-03-compact-layout-v6/The-Vegetable-Guru-Traditional-Kindle-Compact-Layout.epub) as the approved Traditional layout. It is the Traditional edition, **67,332,373 bytes**, SHA-256 `3269c003d490b2b15363702a1b37238b13ac1e0d2607e18e7c15412a930dace5`. [Build receipt](../../../output/kindle/full-draft-2026-12-03-compact-layout-v6/BUILD-CHECKS.json): 89 reading documents, 1,524 links, 544 unchanged images and six preserved print PDF hashes. The [final-check record](FINAL-CHECK-2026-12-03.json) records successful exact-file conversion, the saved KDP upload and scoped phone/e-reader visual checks. KDP still reports 33.98 MB chargeable after this conversion. The ISBN-and-cover and Original Trade-Offs Table EPUBs remain preserved predecessors.

The **67.2 MB Metric edition** is now built and uploaded separately: [Metric EPUB](../../../output/kindle/full-draft-2026-12-03-metric-v2/The-Vegetable-Guru-Metric-Kindle.epub), ISBN **978-1-0656527-5-5**, SHA-256 `8a96ed9fa37427286ad34b83c7c2f5281d1cae5e1b76c9647bbb7d66735324b9`. It carries the approved Traditional v6 layout, with 243 text/alternative-text measurement nodes converted from canonical pairs or the existing yield converter. The cover badge, photographic title edition label and rabbit-fence diagram are Metric variants rendered from native sources; the other 541 images, CSS, all 88 calendars and 1,524 links are preserved. Kindle Previewer passed the exact EPUB with Enhanced Typesetting and zero errors/quality issues. [Metric build receipt](../../../output/kindle/full-draft-2026-12-03-metric-v2/BUILD-CHECKS.json) · [Review evidence](../../../output/kindle/full-draft-2026-12-03-metric-v2/REVIEW-CHECKS.json) · [Metric KDP draft](https://kdp.amazon.com/en_US/title-setup/kindle/ACVG9MRIX1UED/content). Amazon conversion completed; scoped Phone preview checked; no open quality issues; final Save Successful observed; unpublished.

Both drafts use John’s 3 December screenshot declaration: Texts **Some sections, with extensive editing**; Images **Many AI-generated images, with extensive editing**; tool **ChatGPT / OpenAI** for each; Translations **None**. DRM is off. Both editions are In Review according to John; neither is confirmed live. John approved **£6.99 / 35% royalties for both editions on 3 December**, and both KDP pricing pages confirmed Save Successful. Each displays **£0 delivery / £2.45 UK royalty**. Select remains unchecked and undecided.

John's latest approved layout uses compact single-column contents, smaller guide heroes and Troubles group opening images, and 88 three-column calendars. Where a crop has multiple establishment tasks, the middle column lists active sow/plant jobs with their original symbols. An unlisted task is outside its indicated months; complete per-task status is retained in the cell's accessible label. `audit_compact_calendars.py` reconstructs and checks all 1,416 task-month states. All non-calendar text, links, alt text and image files remain unchanged.

The candidate carries the reflowable guide panels and calendars, title pages in text-then-photo order, the illustrated Troubles groups and entry navigation, the caption and heading repairs, and the restored print emphasis in the guides. Nutrient cycles and the vegetable families use Kindle panels. Dig or No-Dig retains the original three-column trade-offs table. Rotation has the heading **Organic growing · Rotation & planning** and three topics in the chapter body. The [revision history](README.md) links the individual changes and preview evidence. Starting Quick facts on a fresh reading page is carried forward as a trial to review.

This exact EPUB and its matching JPEG cover were uploaded on 3 December to [KDP draft A18JR5VH5IEV52](https://kdp.amazon.com/en_US/title-setup/kindle/A18JR5VH5IEV52/pricing), saved successfully and not published. See [the upload/check record](FINAL-CHECK-2026-12-03.json) for hashes, metadata and declarations. Continue in that draft; do not create a duplicate. The matching `epub-source/` is an unpacked inspection copy, `BUILD-CHECKS.json` is the file and source receipt, and `kindle-previewer/` is local conversion evidence. The EPUB's internal cover is `OEBPS/images/cover.jpg`; the photographic title page is separate. The [Kindle Create and Print Replica evaluation](../kindle-sample-2026-12-01/README.md) records the sample comparison. The full book was maintained as EPUB throughout the subsequent passes.

### Before release

1. Review the latest EPUB in Kindle Previewer on phone, tablet and Kindle E-reader profiles, including larger type. Step through the title pages, one full guide and its calendar, a linked Troubles entry, the nutrient panel, the restored trade-offs table and the index. Include a physical Kindle and accessibility checks where available. Current samples cover the phone cover/copyright, tablet Broad Bean opening/hero/quick facts/calendar/core needs, and Amazon phone/e-reader trade-offs table and index. Full proofreading, full-guide sequencing, nutrient panel and inline link/device checks remain; the online preview did not respond to an index-link click. Conversion and limited visual checks do not establish final approval.
2. The Traditional Kindle ISBN **978-1-0656527-2-4**, publisher Hackriculture and approved cover are now installed in the current review candidate. Check the actual KDP listing against this package. The title page says **Published by Hackriculture in 2026**. A UUID remains the package identifier; a second identifier carries the ISBN. The six edition/format reservations are in the [allocation register](../isbn-registration-2026-12-01/ALLOCATION.json). The Metric EPUB and KDP draft now contain **978-1-0656527-5-5**. Neither ISBN title record has been submitted to Nielsen; Title Editor credentials are pending within the quoted 5–10 working days from 1 December. This does not block Kindle draft upload.
3. Bookvault paperback **£15.99** and hardback **£18.99** are approved. Kindle **£6.99 / 35% royalties** is approved and saved in both drafts on 3 December. KDP delivery sizes are **33.98 MB Traditional / 33.99 MB Metric**; both show **£0 delivery / £2.45 UK royalty**. Overseas prices use automatic conversion (currently **US$9.10**, **US$3.18 royalty**); review those local prices before release. John approved DRM off (PDF/EPUB downloads); Select remains unchecked and undecided. Local EPUB size and the historical PDF size estimate are not the chargeable delivery sizes. [Pricing decisions and evidence](../pricing-2026-12-01/README.md)
4. Handle KDP and Bookvault as separate release routes. John reports both uploaded Kindle books submitted for publication and In Review; no further publication action is requested. Gloss is approved for both print bindings; brightness review is deferred to another session. For the print uploads, use the print handover to select the newly checked interior and the cover wrap for the chosen binding. The 170-page PDF below is the approved baseline for wording and artwork comparisons. The earlier ordered proof and the browsing PDF serve their original review purposes.

## Where edits belong

| Change | Source and update path |
| --- | --- |
| Growing advice, measurements, varieties or Troubles | Start with the sibling `hackriculture-data` record and its source-linked print companion. Follow the [shared data skill](../../../../hackriculture-data/.agents/skills/hackriculture-data/SKILL.md), including guarded saves and rollback receipts. Review full and short wording, relevant measurement variants, and affected approved extracts. After saving the shared record, refresh the affected print proof and Kindle text explicitly. |
| Print opening, cover, contents or index copy | Use the [shared book-layout source and guarded writer](../../../../hackriculture-data/book-layout/README.md) where the relevant component reads them. Validate affected book-layout changes from the print checkout with `npm run book:check`. Confirm the renderer's actual source for each installed component. The Kindle Introduction, for example, starts from the retained [Introduction-Text.txt](../artwork-proposals/2026-11-25-introduction-oval-layout-01/Introduction-Text.txt), with later EPUB placement and sign-off changes applied by the revision scripts. |
| Shared print and Kindle copy | Prepare a separate print proof of the affected page or section and record the accepted wording and source hashes. Carry the same accepted change into the next Kindle revision. Review any linked references and the measurement wording in both editions. For a bounded edit, patching the affected EPUB chapter from the verified current EPUB preserves all approved Kindle adaptations. |
| Kindle wording, layout or navigation only | Add a narrowly scoped revision script in this folder using the latest verified EPUB. [Nutrients and rotation](nutrients_and_rotation_revision.py) shows the pattern. Keep Kindle-specific copy here, such as **Micronutrients (various)** and the plural labels. Generated XHTML and CSS for each revision are useful for reading and comparison. Make the reproducible change in the revision script. |
| Replacement illustration | Use the approved standalone master and the current [artwork recipe](artwork.py). Preserve the relationship between the picture, its caption and its alternative text. Approve the crop or grouping in context. Record the source and hash. Use the full-resolution production source when the native print diagram is required. |

For an affected compact guide, use the single-guide PDF route in [Setup](../../../SETUP.md#quick-poc-checks) and the [compact book export checks](../../../DEVELOPMENT.md#compact-book-exports). The book profile is `paper=185x240`. Check both measurement variants when their wording or wrapping changes. A new complete print interior needs the corresponding assembly and preflight workflow from the project handover. `npm run book:preview` is for reinstating its configured frozen print assembly.

### Build a new dated output

1. Start with the current EPUB and its `BUILD-CHECKS.json`. In the new script, bind the predecessor by SHA-256, choose a new dated output folder and name, and check the exact old wording or markup before editing it. Give the new package an identifier, set its metadata modification date and record its checksum. The guide filenames and named anchors are based on the checked edition. If pagination or chapter identity shifts, resolve the affected links again from the new sources.
2. Apply changes to the owning chapter or asset. Check both the local wording and the book-wide reading order, contents, landmarks and index targets where affected. For a shared change, compare both proofs with the new approved wording. Record purposeful differences between print and Kindle in the revision notes.
3. Use [`verify_package()` and `write_epub()`](guide_edition.py) to check and write the package. They check the spine, manifest, internal link targets, referenced images and ZIP integrity. Save a new `BUILD-CHECKS.json` with source paths and hashes, the new EPUB hash and size, and the checks that ran. Keep previous approved print files and earlier Kindle versions as checkpoints.
4. Preview the device-sensitive changes in Kindle Previewer. For styles and figures, use both narrow and wide sizes, large type and representative page turns. For navigation, follow the links from Contents and the index to the affected headings. The local CLI used for the review candidate is below. Pass the new manuscript and a fresh results directory.

```sh
'/Applications/Kindle Previewer 3.app/Contents/MacOS/Kindle Previewer 3' \
  "$kindle_manuscript" -convert -qualitychecks -output "$kindle_preview_dir"
```

Here `kindle_manuscript` is the full path to the EPUB and `kindle_preview_dir` is the full path to an existing destination directory. Verify the actual conversion report, including Enhanced Typesetting, and compare the delivered EPUB hash with the build receipt. Then update the current EPUB link in [the revision record](README.md) and [START-HERE](../../handover/START-HERE.md).

## Current revision and outstanding review

`compact_layout_revision.py` builds the current candidate from the verified ISBN-and-cover EPUB and its receipt. It refuses an existing output destination. To replay, override `OUT` and `EPUB` with a fresh folder before calling `main()`. It uses standard-library Python and the existing package helpers. Run `audit_compact_calendars.py /absolute/path/to/new/output` for the independent semantic calendar check. Preserve the six print PDFs named in the receipt.

[Final-check status](FINAL-CHECK-2026-12-03.json) records the current exact-file conversion, device samples and outstanding release review. John approved the uploaded Traditional v6 on 3 December. That does not approve the new Metric adaptation or authorise publication. Nothing may be published or ordered without John's instruction. Print gloss is approved; photograph brightness review is deferred to another session.

### Rebuild the Metric adaptation

`metric_revision.py` starts only from the approved Traditional v6 hash and applies `metric-measurements-2026-12-03.json`. Each replacement checks its exact original node value; canonical gardening records are read-only. The frozen manifest records source paths and the bounded arithmetic conversions. Do not convert the already-Metric EPUB a second time. For a future revision, update the owning Traditional/Metric source deliberately and recheck both editions.

Use Python 3.11+ with PyMuPDF, Pillow, pypdf and NumPy, plus `rsvg-convert`, clang/FreeType and system Arial Bold. The script uses `clean_type.py` and `font_outlines.c` beside the approved native cover SVG. It modifies only edition-specific type in a new SVG, edits the title PDF’s existing text layer, and renders the retained Metric rabbit diagram without its page-paper fill. The source masters remain intact. Artwork paths/hashes are in the Metric receipt. Retain the SVG/font helper, layered title master and Metric pest-control PDF as replay inputs.

The default output is immutable. Override `OUT` with a fresh **nonexistent** directory and `EPUB = OUT / EPUB.name` before `main()`. The script checks all six print-master hashes, CSS/calendar identity, link targets, image completeness and unchanged XHTML structure. Inspect the new native artwork and converted device pages; rerun Kindle Previewer on the exact delivered EPUB.

## Rebuild and recovery routes

### Rebuild the preceding trade-offs package from saved inputs

Use macOS and Python 3.11 or later with PyMuPDF, Pillow, lxml and pypdf. Python 3.12 was used for the current build. Keep the repositories in their usual sibling layout. Earlier artwork and record stages also use Node 24 on the command path, ImageMagick, macOS `sips` and the installed fonts, including Arial. The preceding table restore needs its two predecessor EPUBs and their receipts under `output/kindle/`.

- `full-draft-2026-12-03-nutrients-and-rotation/` supplies the original table and stylesheet.
- `full-draft-2026-12-03-trade-offs/` supplies the later rotation heading and package state.

With those folders and all six print PDF paths from the latest receipt restored, run this from the print repository root. It writes to a fresh folder under `output/kindle/` and prints the resulting EPUB path.

```sh
python3 -B - <<'PY'
from pathlib import Path
import sys
from tempfile import mkdtemp

sys.path.insert(0, "docs/publication/kindle-full-draft-2026-12-01")
import trade_offs_table_revision as revision

revision.OUT = Path(mkdtemp(prefix="rebuild-trade-offs-table-", dir=revision.KINDLE))
revision.EPUB = revision.OUT / revision.EPUB.name
revision.main()
PY
```

A scratch rebuild matched all 639 ZIP member names and contents of the review EPUB. The ZIP timestamps can differ on replay, so use the new build receipt for its checksum. Restore the saved EPUB itself when the exact original uploaded or reviewed byte sequence is required.

### Replay the later Kindle formatting

The earliest retained starting point for the full approved guide design is the [navigation-group EPUB](../../../output/kindle/full-draft-2026-12-02-navigation-groups/The-Vegetable-Guru-Kindle-Draft-Troubles-Group-Navigation.epub) plus its [build receipt](../../../output/kindle/full-draft-2026-12-02-navigation-groups/BUILD-CHECKS.json). Preserve both at their original paths. Run the revision scripts in the order below from a separate working copy if replaying the chain. The scripts use dated destinations and later steps read the preceding outputs at those paths.

1. `apply_guide_design.py`, then `front_matter_revision.py`, then `navigation_layout_revision.py`
2. `detail_fixes_revision.py`, then `techniques_audit_revision.py`
3. `title_and_planting_revision.py`, then `planting_lead_ins_revision.py`, then `guide_lead_ins_revision.py`
4. `nutrients_and_rotation_revision.py`, then `trade_offs_revision.py`, then `trade_offs_table_revision.py`

The last two steps preserve the rotation title from the panel trial and restore the original table. Use the dated receipts for additional inputs, including the source PDFs and standalone imagery in their recorded locations. The navigation-group EPUB is a saved checkpoint in this replay. The checked-in `navigation_revision.py` produces the earlier `full-draft-2026-12-02-section-contents` edition.

### Re-extract a substantially changed print edition

The [full-quality 170-folio print baseline](../interior-corrected-refresh-2026-11-30/README.md), the [approved Outdoor Tomato folio 92](../outdoor-tomato-variety-2026-12-01/APPROVAL.json), the approved illustration masters and the retained sample `output/kindle/sample-2026-12-01/epub-source/OEBPS/rotation.xhtml` feed the [base extractor](build.py). It also reads selected live Troubles artwork metadata through [`trouble-artwork.mjs`](trouble-artwork.mjs). The old build uses frozen input paths, checksums, PDF folios and expected text. For changes to rotation copy, review the retained sample chapter as well as the print source since the extractor draws parts of that chapter from the sample.

First prepare and check a new print candidate from the appropriate source and update its placement and source records. Then adapt the base extractor and its verification for that new batch. Revalidate folio ranges, live text, companion selections, Unicode, captions, images, contents and index links. The base extractor and its [verifier](verify.py) produce the earlier Compost Caption edition. For a new source edition, port the later Kindle changes from the current saved EPUB and the revision scripts, including the navigation-group stage. Review each stage against the new source when old text or folio assertions fire. The retained checkpoints allow exact recovery of the reviewed drafts. A full re-extraction from revised data requires this rebase and review.

## Keep and restore project outputs

Keep `hackriculture-print` and `hackriculture-data` together as siblings. Keep the source scripts and revision notes with the repositories, including the latest local source changes when taking a backup. Keep the ignored `output/` deliverables and approved proof inputs separately from the GitHub copies. The build receipts name the exact assets needed by the current and earlier stages. Preserve the latest shared-data rollback and any unresolved transactions.

The mounted drive has the verified 2 December snapshot at `/Volumes/five_backup/Vegetable-Guru-Print-and-Kindle-Backup-2026-12-02`. Its `RESTORE.md` and `SHA256SUMS` describe that snapshot. Its selection excludes the separate previous-edition archive as requested. The snapshot predates the later Kindle revisions. Add these paths to the next external backup with their relative folder structure.

| Keep | Location within `hackriculture-print` |
| --- | --- |
| Latest review files | Entire `output/kindle/full-draft-2026-12-03-metric-v2/` (including native artwork derivatives, EPUB and conversion/review evidence), plus `output/kindle/full-draft-2026-12-03-compact-layout-v6/`, its source `output/kindle/full-draft-2026-12-03-isbn-and-cover/`, plus the predecessor `output/kindle/full-draft-2026-12-03-trade-offs-table/`, including the EPUB, unpacked source, receipt and Previewer report |
| Near-term rebuild inputs | EPUB and `BUILD-CHECKS.json` in each of `output/kindle/full-draft-2026-12-03-nutrients-and-rotation/` and `output/kindle/full-draft-2026-12-03-trade-offs/` |
| Earlier replay checkpoint | EPUB and `BUILD-CHECKS.json` in `output/kindle/full-draft-2026-12-02-navigation-groups/` |
| Code and notes still present only in the working checkout | The current Kindle source folder and handover changes, until the source revisions are saved with the repository |

When restoring, clone the sibling source repos, return the retained files to their original relative paths, and verify their receipts. Run `shasum -a 256 -c SHA256SUMS` from a snapshot root to verify the files listed by that snapshot. Verify the new Kindle backup against its new receipt or checksum manifest. The 2 December manifest describes only the 2 December backup.
