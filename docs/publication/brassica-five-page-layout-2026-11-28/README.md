# Brassica Troubles — five-page layout trial

28 November 2026. **Approved by John; pending incorporation into the complete interior.**

John asked to try layout changes first, bringing entries forward to absorb the
two entries on the sixth page. He permitted removing those two only if layout
changes did not work. This trial retains **all 29 entries on five pages**; no
removal is needed and no source conditions are deleted.

[Vegetable-Guru-Brassicas-Five-Page-Trial.pdf](../../../output/pdf/brassica-five-page-layout-2026-11-28/Vegetable-Guru-Brassicas-Five-Page-Trial.pdf)

| Page | Previous entries | Trial entries |
| --- | ---: | ---: |
| 104 | 4 | 5 |
| 105 | 5 | 6 |
| 106 | 6 | 6 |
| 107 | 6 | 6 |
| 108 | 6 | 6 |
| 109 | 2 | Absorbed into page 108 |

## What changed

Complete native entries move between columns and adjacent pages. First-page
introduction, type sizes, text wrapping, full diagnostic artwork and 6 pt entry
gaps are retained. Continuation-page entries begin at 64 pt instead of 66.012 pt,
a 2.012 pt reduction in the gap below the existing header. Progress stickers now
read Page 1 of 5 through Page 5 of 5.

Clubroot and Cabbage Caterpillars remain first. Both highlighted common pests stay
on the first two pages, separated in reading order and across the facing spread.
Every entry moves by at most one page relative to the current review. Small
priority reversals, at most two rank points, make the whole entries fit; the exact
moves and order are recorded in [PLAN.json](PLAN.json). This is a proposed
layout adjustment, not a change to the underlying source rankings.

Cabbage Stem Flea Beetle and Gall Weevil are retained at the end of page 108.
All five revised Brassica FIX paragraphs and the approved mealy-aphid advice are
retained exactly from the consolidated review.

## Source and checks

The exact source is the [28 November consolidated Troubles review](../troubles-current-review-2026-11-28/README.md).
[SOURCE-PRIORITY.json](SOURCE-PRIORITY.json) records the live canonical identities,
ranks and highlights, read through the shared record reader.
[plan.py](plan.py) finds a five-page whole-entry allocation;
[build.py](build.py) translates exact native PDF regions without resizing.

[CHECKS.json](CHECKS.json) binds the output to the source hash, every retained
entry and its exact glyph/style/geometry checks, footer clearances, counts and
header checks. Small fragments of the original page-header oval are removed
from five relocated first-right-column regions; their separator strips are
reused exactly from the corresponding left column. No diagnostic art is altered.
Text is reused verbatim with unchanged relative geometry; this introduces no
unit conversion, changed measurement or new wrapping difference.

The provisional folios are 104–108. Incorporating this saving into the complete
book will require subsequent pagination, mirrored-page placement, contents/index
and links to be reconciled. The official full interior, ordered Bookvault files,
current consolidated baseline and canonical data remain unchanged.

Visual review covers all five pages, both complete facing spreads (104–105 and
106–107), and the last page at full inspection size. No text/art collisions or
clipping were found. The tightest footer clearance is 7.94 pt (2.80 mm), with
unchanged body type and all 29 diagnostic drawings retained. John subsequently approved this exact proof: [approval record](APPROVAL.json).
Printer preflight and full-book integration remain separate.
