# Organic pest control — approved additional page

**4 December measurement check:** the rabbit-fence schematic label is native text and switches with the edition: **6 in. outwards** / **15 cm outwards**. The body paragraph selects the matching unit-specific wording. Both approved PDF hashes and actual text were verified; no correction is required. [Check record](MEASUREMENT-CHECK-2026-12-04.json).

29 November 2026, revision 4. **Approved by John.** One additional page under
**GROWING TECHNIQUES - PLANT CARE**, after Watering and before Greenhouses.
[Approval and exact sources](APPROVAL.json) · [Insertion and reference plan](INTEGRATION.json).
The full-book assembly remains pending alongside the approved Troubles reductions;
final folio/parity, main contents, Techniques divider and index will be updated
together. The current full interior and ordered printer files are unchanged.

- [Traditional-measurements PDF](../../../../output/pdf/topic-pages/organic-pest-control/Vegetable-Guru-Organic-Pest-Control-Trial.pdf)
- [Metric PDF](../../../../output/pdf/topic-pages/organic-pest-control/Vegetable-Guru-Organic-Pest-Control-Trial-Metric.pdf)
- [Editable copy](../../../../../hackriculture-resources/summaries/organic-pest-control/copy.json)
- [Research, author approach and curation](../../../../../hackriculture-resources/summaries/organic-pest-control/SOURCES.md)
- [Versioned copy snapshot](source/copy.json), [research snapshot](source/SOURCES.md)
  and [exact local evidence](source/LOCAL-EVIDENCE.json)

The page has the requested balanced-ecosystem opening and three examples: slugs
and snails; aphids/predators/water removal; rabbit and deer barriers. Low fencing
is not presented as adequate for deer. The rabbit-fence base detail stays in place.
Revision 4 uses John’s revised first paragraph, changing only the semicolon
before the list of causes to a colon. All other copy and the layout are unchanged.
The exact revision-3 proof/source is retained in `revisions/03-compact-copy-with-photo/`.

Revision 3 condensed John’s introduction and slug paragraphs at his request,
preserving the key points and practical instructions. The original photograph
and caption are restored at their original 56 × 31.5 mm size, beside the slug
text. Aphid and fencing copy remain exact; body and introduction type sizes are
unchanged. The uncondensed revision-2 PDFs are retained under
`output/pdf/topic-pages/organic-pest-control/revisions/02-full-author-copy/`,
with their sources and records in `revisions/02-full-author-copy/` here.
The initial version remains separately preserved in `revisions/01-first-trial/`.

The visual references are current official Techniques folios 164 and 168:
cream paper, green/orange Lilita heading, Nunito Sans body, clear numbered
sections, fine dividing rules and a quiet source/footer line. The trial uses
normal 9.45 pt body type with 12.85 pt leading and a 10.125 pt introduction.
Font files are referenced from the existing separate layered masters.

`build.py` uses ReportLab for native text and vectors and PDFium for actual PDF
renders. It builds only these two single-page drafts, checks the content/source
gap and records actual PDF text bounds in `CHECKS.json`. Source is separate from
the photo, generated files are in ignored `output/`, and no full-book rebuild,
printer upload or image-upscale operation occurs.

Run from the print repository:

```sh
/Users/johnlennon/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 docs/publication/topic-pages/organic-pest-control/build.py
```

The restored photo is a full 1920 × 1080 frame from John’s own downloaded film at 230 s,
placed at 56 × 31.5 mm (about 871 pixels/inch). That numerical resolution does not
remove video compression or replace a future print-quality judgement. Full video
path, source hash and frame hash are in the local evidence record. The schematic
and its labels stay vectors/fonts, so they need no raster upscaling.

This approval covers the book page; canonical gardening records are unchanged. The earlier 27 November
decision to omit washing-up liquid continues to apply.
