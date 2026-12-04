# Print metadata corrections · 4 December 2026

John requested removal of the ISBN placeholder inside the print book and the white ISBN/BARCODE box on the rear cover. He then confirmed **2026** as the copyright year and requested correction of the paperback price to the already approved **£15.99**, with the price moved up a little.

The approved revision raises the price **10.90 mm**, aligning its baseline with the rear title. Its Lilita One face, 16 pt size, dark-green colour and right alignment are retained. The white panel and its lettering are removed as native PDF objects, revealing the existing woodgrain. No photograph has been retouched. John approved the title and rear-cover corrections on 4 December: “Looks good - approved.” [Exact approval and file hashes](APPROVAL.json).

## Review and next assembly

- [Two-page title and rear-cover proof](../../../output/pdf/print-metadata-corrections-2026-12-04/Vegetable-Guru-Title-and-Rear-Corrections-Review.pdf)
- [Replacement Traditional title/copyright page, folio 1](../../../output/pdf/print-metadata-corrections-2026-12-04/Vegetable-Guru-Title-Copyright-2026-No-ISBN.pdf)
- [Replacement rear panel, 185 × 240 mm](../../../output/pdf/print-metadata-corrections-2026-12-04/Vegetable-Guru-Rear-1599-No-Barcode.pdf)
- [Complete trim-only cover review](../../../output/pdf/print-metadata-corrections-2026-12-04/Vegetable-Guru-Cover-Wrap-1599-No-Barcode-Review.pdf)
- [Exact output hashes and checks](../../../output/pdf/print-metadata-corrections-2026-12-04/CHECKS.json)
- [Guarded shared-copy save receipt](../../../output/pdf/print-metadata-corrections-2026-12-04/BOOK-COPY-SAVE.json)

Use these approved components when assembling the next paperback revision. The 30 November approved full interior and earlier approved/ordered cover PDFs are preserved. The cover review has the predecessor’s **provisional 12.5 mm spine**, no new supplier bleed/preflight, and is not an upload file. The final binding-specific wrap must use Bookvault’s exact page-count/paper template.

The title is the Traditional measurements edition. Apply the same authorised year/ISBN treatment when the future Metric print title is prepared. The submitted Kindle editions and their separate ISBNs are unchanged. The rear section page counts remain as in the approved source and need reconciling with the final assembled book. Finish John’s correction list before the deferred photograph-brightness session.

## Sources and verification

[build.py](build.py) checks the exact hashes of the current 170-page interior, original seven-layer title master, approved rear panel and complete cream cover wrap. The current interior’s title operations match the layered title; its exact approved JPEG stream and page geometry are retained. The title keeps editable text and layers. The native source script refuses to overwrite an existing review folder.

The title text differs only by replacing `[year]` with `2026` and removing the ISBN line. All sixteen rear photograph streams and the woodgrain form are byte-identical. Front and spine drawing streams are unchanged. Before/after render comparisons at 144 dpi show changes only inside the authorised text/panel regions. The resulting title and rear were visually inspected. Original source hashes were rechecked after generation.

Shared `book-layout/book.json.isbn` and `covers.json.back.barcodeLabel` are now empty; `covers.json.back.priceGBP` is 15.99; `publication.json.copyright.paragraphs[0]` is `Text © John Lennon 2026.` The guarded `saveBookLayout` operation preserved all other fields. The retained opening/cover renderers now omit the ISBN row/box when those fields are blank, so a later legacy rebuild cannot bring back an empty placeholder box. Those older renderers are not the current photographic cover/title production route.

## Barcode decision

For the initial **UK-printed**, dummy-ISBN paperback sold through **The Great British Bookshop**, leave “Add barcode to cover” unticked. [Bookvault’s ISBN guidance](https://help.bookvault.app/do-i-have-to-have-an-isbn-number-to-sell-a-print-book) says the dummy number is an internal reference, not printed in the book.

[Bookvault’s barcode guidance](https://help.bookvault.app/does-bookvault-add-a-barcode-to-my-cover), checked 4 December 2026, says UK production can omit a cover barcode when the option is unticked. US, Canadian and Australian print partners require one and add it if missing. Their standard generated panel is 38.1 × 25.4 mm, positioned 6.35 mm from the bottom and spine. The rear’s lower-right area remains clear for that use or a later owned-ISBN barcode; no dummy barcode has been generated here. A registered-ISBN release should receive the correct edition’s barcode as part of its cover update.

Bookvault’s [internal production barcode](https://help.bookvault.app/blank-page-and-barcode) is separate from this rear-cover ISBN barcode. No portal settings, uploads, public activation or orders were changed in this task.
