# Recovery for the rendering correction sweep

**Later on 30 November:** John accepted the sweep and authorised the [corrected
complete interior](../interior-corrected-refresh-2026-11-30/README.md). Its new files
are in `output/pdf/interior-corrected-refresh-2026-11-30/`. The unchanged preceding
complete PDF and backups below remain the recovery baseline.

The correction sweep writes to a separate output directory:

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-rendering-sweep-2026-11-30/`

The existing 170-page review, official edition, printer files and original image
assets are retained in place. The routine recovery is therefore to use this
unchanged complete review again:

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-refresh-2026-11-30/Vegetable-Guru-Interior-Refresh-2026-11-30.pdf`

No reverse image editing, Git history rewrite or regeneration is needed.
Individual corrected pages can also be set aside independently; their folios
and source pages are recorded in the sweep manifest.

## Independent copies of the pre-correction files

Verified copies of both complete PDFs, the carrot-fly PNG, all four season PNGs,
and the original CSS are here:

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-detail-fixes-2026-11-30/backups-before-corrections/`

`../interior-detail-fixes-2026-11-30/BACKUPS.json` records every original path,
backup path and SHA-256 checksum. Those eight backup checksums were reverified
before starting the wider sweep. The four original RGB source pages are also
saved in this folder; their checksum is in `VERIFICATION.json` beside the ledger.

If an original is accidentally changed later, stop the running build, check the
backup against its recorded checksum, preserve the current file under a new
name, then copy only the required backup to its recorded original path. Do not
restore the whole repository: it contains other approved and uncommitted work.

The single live CSS change from the four-page trial is the category-coloured
table-row separator rule. Its exact preceding file is backed up. If other CSS
work has happened since, revert just that rule rather than overwriting the file.

## Accepted reference checkpoint

John's accepted four pages and comparison pack are frozen here:

`/Users/johnlennon/Documents/web_site/hackriculture-print/output/pdf/interior-detail-fixes-2026-11-30/accepted-2026-11-30/`

`APPROVAL.json` records the accepted hashes and exact author instruction.
`accepted-source/` preserves the builder and validation records for those files.

This is recovery against incorrect edits. These are local copies on the same
computer, not a verified off-device/disaster-recovery backup. Online saving failed
earlier; no remote copy is claimed.
