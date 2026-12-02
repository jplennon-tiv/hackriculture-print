# Git size review — 29 November 2026

John reported a GitHub warning. His screenshot shows a successful push of `print-proof` to `72d357e3`; this was not a rejected push. The local branch is also zero commits ahead of its local upstream. No fresh remote query was made.

GitHub warns above 50 MiB and rejects ordinary Git files above 100 MiB. [Official documentation](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

| Tracked file | Size |
| --- | ---: |
| Layered cover PSD (`docs/publication/cover-versions/version-1-1/layered-master/Vegetable-Guru-Layered-Master.psd`) | 64.51 MiB |
| Compost-bin source-images ZIP (`docs/assets/garden-media-library/local-references/compost-bins/Vegetable-Guru-Home-Compost-Bins-Source-Images.zip`) | 53.22 MiB |
| Approved combined Troubles PDF (`docs/publication/troubles-combined-review-2026-11-28/approved/Vegetable-Guru-Troubles-Current-Review.pdf`) | 52.17 MiB |

[AUDIT.json](AUDIT.json) records exact bytes, hashes and Git blob identities. There are also many 40–47 MiB source-image paths. The local object store reports 7.04 GiB packed and 1.44 GiB loose objects, about 8.5 GiB total. This is local Git storage, not a claim about the hosted repository's reported size; repeated paths can share objects. Git LFS is not installed.

## Applied prevention

The ignore file now excludes new Python bytecode/cache files; 40 previously tracked caches remain tracked until a separate index cleanup. No files were deleted or untracked. The project instructions now require new large full-book/combined-section deliveries to stay under ignored `output/`, with a verified durable accepted archive and checksum/recovery/source records in Git rather than another tracked PDF copy. This does not change existing approved archives or lower their image quality.

## Larger cleanup remains separate

Keep source, JSON, builders, approval records and manifests in Git. Large original photographs and layered masters should be considered for Git LFS; durable external storage can hold generated full-book proofs and delivery archives. The exact archive and recovery route must be verified before untracking any existing reference. The 52 MiB Troubles PDF currently provides a verified accepted copy and remains in place.

Removing a path in a new commit or adding an ignore rule does not remove its already-pushed history or reclaim those object-store bytes. A historical cleanup would need a planned migration, backups, and coordination of rewritten published commits. No LFS installation, migration, commit, push, history rewrite, pruning or image recompression was performed. The November 17 repair scripts were for an earlier rejected push; do not rerun them for this successful push.
