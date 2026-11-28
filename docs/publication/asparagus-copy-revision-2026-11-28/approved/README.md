# Asparagus wording revision — 28 November 2026

**Approved by John on 28 November: “Goo - approved.”** [Exact approval](APPROVAL.json) binds the delivered PDF and two revised source extracts.

John supplied two exact changes and explicitly requested matching updates in hackriculture-data. [Two-page current-book proof, folios 12–13](../../../output/pdf/asparagus-copy-revision-2026-11-28/Vegetable-Guru-Asparagus-Review.pdf).

The middle strip heading is now **Clear perennial weeds first.** The annual-care paragraph reads:

> Each year, pull soil onto established beds to build and keep a low mound or ridge above the plants, and add 1–2 in. of compost or well-rotted manure.

Both use the existing native font and type size. The new heading fits one line; its explanation moves up 12 pt to align with the neighbouring columns. The care paragraph remains three lines at 9 pt. Every rendered pixel outside these two text regions is identical to the current source; the opening page is wholly unchanged. The page and facing spread were visually inspected. No artwork, table, other copy or pagination changes.

## Data and source bindings

[COPY.json](COPY.json) holds the exact requested wording and the existing 2.5–5 cm metric equivalent. [save.mts](save.mts) is the consumed guarded transaction; [SAVE-RECEIPT.json](SAVE-RECEIPT.json) records the exact prior-byte backup, leaf-level changes, attribution and schema checks. Never rerun this save.

The single changed record is `hackriculture-data/vegetables/asparagus/asparagus.json`:

- `ai_print_extracts.sections.key_notes.value[1].title`: exact shortened strip heading. The distinct canonical key-note about raised beds remains intact.
- `looking_after_the_crop[1].text`: the requested mound/ridge advice in both units, preserving the existing feeding/moisture rationale and clear-growth-points caution in the full source.
- `looking_after_the_crop[1].short_text` and `ai_print_extracts.sections.looking_after_the_crop.value[1].text`: exact requested paragraph in each unit.
- The two edited extract review records were refreshed as source-linked drafts, then explicitly approved in the subsequent metadata-only update recorded in APPROVAL.json. Their locks remain unchanged. Other historical approvals/signatures remain intact and stale where affected; no layout approval is renewed.

Full-record Zod and ranked-entry checks pass before and after the save; all non-target content, ranks, artwork and unknown fields remain unchanged. Metric text retains 2.5–5 cm and is validated in data. This proof targets the active Traditional measurements edition. The retained older metric-source layout would require four care lines; a new complete metric page was not generated or approved.

## Reproduction and status

[build.py](build.py) makes this bounded native-PDF derivative from the exact current official interior plus its original font donors. [CHECKS.json](CHECKS.json) binds source/output hashes, glyph preservation and the 2× pixel comparison. [LIBRARY.json](LIBRARY.json) records the saved review version. The current official complete book, supplier files, prior approved Asparagus sources and other gardening records are unchanged. Use this two-page derivative for the next authorised complete-book integration following John’s approval.
