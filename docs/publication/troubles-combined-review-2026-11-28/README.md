# All approved Troubles changes — 28 November 2026

**Approved by John, 28 November: “These are all good.”** The exact PDF and component map are frozen in `approved/`, with [APPROVAL.json](APPROVAL.json).

John approved the Lettuce two-page layout and requested the full Troubles section with all new material together. This is the latest combined section review, superseding the earlier unreflowed 47-page review for visual assessment.

[Vegetable-Guru-Troubles-Current-Review.pdf](../../../output/pdf/troubles-combined-review-2026-11-28/Vegetable-Guru-Troubles-Current-Review.pdf) contains **41 pages, folios 98–138, 218 entries and 215 FIX paragraphs**. This saves six pages. The divider at 97 is outside this content-page review.

## Included changes

- All approved FIX alignment and organic advice rewrites, including manganese-fortified seaweed extract; seven approved Troubles aphid revisions.
- Approved Tomato grouping with no extra headings, preserving order within each group.
- Category headers and single-line Page x of y stickers throughout.
- Exact frozen approved Brassica (5), Celery (1), Lettuce (2), Onion & Leek (3), Spinach (1), and Turnip/Swede/Radish (2) page layouts.
- Only the author-approved Celery Heart Rot and Lettuce Root Maggot omissions. Both canonical records remain intact.
- Cumulative folio updates and mirrored 17 mm inside / 8 mm outside margins. Fourteen pages change parity; native content translates horizontally without scaling.
- Complete header oval curves restored where historical component assembly had clipped them. Native crop labels remain above these backgrounds.

The approved text, font sizes, line wrapping and illustration sizes are preserved relative to each approved component. Spinach retains its already-approved 88 pt drawings; this assembly introduces no further shrinking or copy changes.

## Folio map

| Group | Previous folios | Combined folios | Entries |
|---|---|---|---:|
| Bean & Pea | 98–101 | 98–101 | 21 |
| Beetroot | 102–103 | 102–103 | 8 |
| Brassica | 104–109 | 104–108 | 29 |
| Carrot & Parsnip | 110–112 | 109–111 | 15 |
| Celery | 113–114 | 112 | 6 |
| Cucurbit | 115–119 | 113–117 | 26 |
| Florence Fennel | 120 | 118 | 4 |
| Lettuce | 121–123 | 119–120 | 12 |
| Onion & Leek | 124–127 | 121–123 | 17 |
| Oriental Leaves | 128–129 | 124–125 | 8 |
| Potato | 130–134 | 126–130 | 27 |
| Spinach | 135–136 | 131 | 6 |
| Tomato | 137–141 | 132–136 | 28 |
| Turnip, Swede & Radish | 142–144 | 137–138 | 11 |

## Evidence and rebuild

[build.py](build.py) assembles exact source pages using [SOURCE-MAP.json](SOURCE-MAP.json). [ENTRY-MAP.json](ENTRY-MAP.json) records each retained condition identity and its new page. [CHECKS.json](CHECKS.json) binds the final PDF hash, source hashes and per-page checks. Every source glyph retains its text, font, colour, size and geometry apart from the intended horizontal translation. Entry/FIX totals, footer text, stickers, page size and margins pass. [VISUAL-CHECKS.json](VISUAL-CHECKS.json) records rendered-page inspection.

Build with the project Python runtime: `python3 docs/publication/troubles-combined-review-2026-11-28/build.py`. Keep the previous baseline and frozen component proofs at their existing paths; they are build inputs. The historical native-reading PDF supplies only original vector oval curves for background repairs.

## Delivery and integration status

The final PDF is complete and saved locally. The attempted replacement of the existing Library current-review item failed during service discovery with a DNS error, before preparation/transfer; no replacement was confirmed or retried. [Transfer record](LIBRARY-TRANSFER-RESULT.json). The remote version 0 still represents the old 47-page baseline and must not be presented as this new review.

This section review does not replace the official 174-page complete interior or supplier files, and does not mutate canonical gardening data. Full-book contents, index, guide references, section-divider contents and later folios must adopt this map when the complete interior is next integrated. No printed body page references occur inside the Troubles section. The sixteen crop-guide aphid changes remain outside this section-only PDF. The deferred colour/brightness review and DPI uplift remain outstanding before the next print version.
