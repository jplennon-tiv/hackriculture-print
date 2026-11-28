# Official edition adoption and previous-edition archive

On **25 November 2026**, John adopted the complete photorealistic preview as the official working interior and requested retirement and thorough archiving of its predecessor. [Exact authorisation and edition record](ADOPTION.json).

[Official Vegetable-Guru-Interior.pdf](../../../output/pdf/current/Vegetable-Guru-Interior.pdf) is the exact accepted 174-page PDF, unchanged byte for byte. [Current edition sources and workflow](../current-edition/README.md). The approved cover is unchanged. Low-resolution image upscaling, detail inspection, minimum-300-ppi placement checks and printer preparation remain outstanding before another supplier upload.

The previous edition is archived at:

`/Users/johnlennon/Documents/web_site/hackriculture-print/archives/vegetable-guru-previous-edition-2026-11-25/`

[Restoration instructions](../../../archives/vegetable-guru-previous-edition-2026-11-25/RESTORE.md) · [Recovery tool](../../../archives/vegetable-guru-previous-edition-2026-11-25/restore.py) · [Full inventory](../../../archives/vegetable-guru-previous-edition-2026-11-25/MANIFEST.json) · [Verification record](VERIFICATION.json).

The archive preserves **13,079 files, 34.4 GB**, including the ordered printer pair, reading and native PDFs, individual page proofs, editable builders, artwork, photographs, fonts, colour profile, source data and documentation. Every archived file matches its original SHA-256; all 115 frozen assembly dependencies match. Copies are independent of live files, with the original paths preserved for selective recovery. This is a local publication archive on the project volume; it is not an off-device backup.

Recovery testing restored the complete old printer and native interiors plus selected artwork, fonts, code and book-layout data: 22 files, all matching exactly. An extracted old title page retained native text/fonts and rendered pixel-identically to the original. No full source rebuild was required or attempted. The original Bookvault pair still matches its order hashes.

Old files remain at their historical paths where needed as build inputs or comparisons. Their README and viewer now identify them as retired. The normal `npm run book:preview` command verifies/publishes the adopted edition and cannot silently reinstall the old book. No publication assets were deleted, and no paid service, new supplier upload or order was performed.
