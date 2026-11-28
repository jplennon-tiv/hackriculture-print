# Troubles FIX wording and alignment · 27 November 2026

John requested removal of the FIX indentation and an audit of advice that refers
readers elsewhere for an organic remedy. **Advice rewriting was not requested at
the audit stage.** John subsequently authorised the [completed first-ten rewrite
and canonical source save](../troubles-fix-rewrite-2026-11-27/README.md). The findings
below and the audit PDFs remain frozen evidence of the preceding wording.

## Findings

All 220 Troubles entries on folios 98–144 were inspected. There are **217 printed
FIX paragraphs**; Green Top (112), Set Division (126) and Spindly Sprouts (131)
have none. Every FIX paragraph's wording was checked against native text in the
current 174-page official PDF, not inferred from the canonical dataset alone.

**Eight paragraphs (3.7%) defer to an unspecified organic-compatible correction:**

| Folio | Group | Condition |
| --- | --- | --- |
| 102 | Beetroot | Heart Rot |
| 103 | Beetroot | Speckled Yellows |
| 106 | Brassicas | Whiptail |
| 106 | Brassicas | Boron Deficiency |
| 107 | Brassicas | Magnesium Deficiency |
| 108 | Brassicas | Manganese Deficiency |
| 136 | Spinach | Manganese Deficiency |
| 139 | Tomato | Magnesium Deficiency |

Two related weaknesses bring a focused first review to **ten entries**:

- Brassica Black Rot (108): “There is no useful cure in the source” is source-facing
  editorial residue. Its instruction to remove diseased plants remains useful.
- Potato Magnesium Deficiency (132): checks are listed but no correction is given.
  The full canonical treatment still includes a vague organic-compatible referral,
  but this sentence is absent from the printed paragraph, so it is not one of the eight.

Eight explicit requests to seek identification/confirmation/diagnosis are recorded
separately, not presumed defective. Two biological-control supplier instructions
and two plant-health reporting instructions are excluded from the problem count.
Other cautions to confirm a cause are not treated as missing remedies merely for
being cautious. This audit is editorial, not a new horticultural evidence review.

Exact quotes, source-linked condition keys and classification for all entries:
[AUDIT.json](AUDIT.json). Verification and output hashes: [CHECKS.json](CHECKS.json).

## Alignment correction

The label had **3 pt / 4 CSS px (1.06 mm)** of left padding, left over from its old
highlight. There was no leading space. The compact CSS now clears the inherited
padding; the A4 contract is unchanged. The historical 22 November native painter
also carried the same 3 pt offset. It remains frozen historical evidence.

[build.py](build.py) makes a separate corrected 47-page section from the official
PDF, moving only the 217 FIX labels left by 3 pt. Existing native fonts and exact
advice, wrapping, illustrations and page geometry remain intact. Glyph checks
and 144 dpi comparisons verify that nothing outside the labels changed.

- [Corrected full Troubles section](../../../output/pdf/troubles-fix-audit-2026-11-27/Vegetable-Guru-Troubles-FIX-Alignment.pdf)
- [Audit report followed by all 47 corrected pages](../../../output/pdf/troubles-fix-audit-2026-11-27/Vegetable-Guru-FIX-Advice-Audit.pdf)

**Integration status:** the source correction and separate revised pages are ready.
The official full interior has not been rebuilt. Carry this correction forward
alongside the approved 26 November category headers and one-line Page x of y
stickers when assembling the next interior. Do not rebuild it through the retired
historical painter or overwrite the frozen six-page header approval. The standalone
section omits inter-page links; the complete interior's navigation must be preserved
on integration. Ordered Bookvault PDFs, canonical advice and all frozen proofs
remain unchanged. Colour/DPI work remains deferred until the physical proof review.

Build with the primary Python runtime. It reads the canonical names through the
shared readCollection API and checks every published paragraph against the current
PDF; it neither mutates data nor installs a new official edition.
