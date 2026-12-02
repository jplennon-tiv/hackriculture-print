# Sweet Corn Animals entry — 28 November 2026

John requested renaming the Pests & diseases row from **Badgers** to **Animals**, with this exact What to look for description:

> Plants flattened; cobs eaten near ripeness. Culprits can include Deer, Badgers and Rats

[Revised page, folio 89](../../../output/pdf/sweet-corn-animals-revision-2026-11-28/Vegetable-Guru-Sweet-Corn-Review.pdf). The existing What to do advice is retained: “Fit suitable crop barriers before cobs ripen.”

The longer description occupies three lines at the native 8.25 pt table type, adding one 10.5 pt line to this row. The table heading and upper rows move up 4.5 pt, the final two rows move down 6 pt, and Final tips moves down 3 pt. Native lettering, full artwork, complete row fill/separators and all other copy remain intact. No change to crop-guide page count or folios. Both the revised page and its facing spread with folio 88 were visually inspected. [CHECKS.json](CHECKS.json) verifies every other native glyph at its retained or intentionally translated position and zero changed pixels outside the adjusted table/tips region.

[COPY.json](COPY.json) binds the exact original/new row; [build.py](build.py) reproduces the native-PDF derivative. [LIBRARY.json](LIBRARY.json) identifies saved review version 0.

## Source changes

The consumed [save.mts](save.mts) performs one guarded record save: rename `sweet_corn.troubles.Badgers` to `Animals` at the same insertion position and update its `signs` to John's exact wording. Its rank, control and fuller badger-specific advice are unchanged, as are all other canonical fields, source links, locks and historical approvals/dependency signatures. [SAVE-RECEIPT.json](SAVE-RECEIPT.json) records the exact prior-byte backup, schema and preservation checks. Do not repeat this transaction.

The table consumes inline labels and signs directly, so no working-copy override is required. The actual vegetable-model consumer was checked in metric and imperial: eight entries, Animals still sixth, exact new description, original control and no duplicate Badgers row.

John approved this exact Sweet Corn page on 28 November 2026 (“All good - approved.”). [APPROVAL.json](APPROVAL.json) and the frozen `approved/` package bind the accepted proof and sources. The canonical label/signs are already saved; this approval does not require another data transaction. Use this folio-89 derivative in the next approved-page assembly. The official full interior and supplier files remain unchanged.
