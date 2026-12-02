# One-page Appendix — 30 November 2026

John requested removal of the final two Appendix pages and a simpler **Vegetable groups** summary, concentrating on soil, feeding and shared growing
needs. Rotation is covered by one reference to pages 142–143 in the group introduction.

[Vegetable-Guru-Appendix-Review.pdf](../../../../output/pdf/appendix-summary-2026-11-30/Vegetable-Guru-Appendix-Review.pdf)
is a one-page review at folio 165. The earlier complete books remain unchanged.

The existing runner-bean calendar, its 48 month states and timing colours are
retained. Seven concise rows use the accepted category colours, with native
Nunito text and Lilita headings. They replace the numbered rotation cards.
Important differences within groups remain clear: leeks and celeriac need rich,
moist soil; celery is especially thirsty; mushrooms use a prepared growing medium.
The summary is derived from 39 relevant crop records and targeted RHS checks,
recorded in [EVIDENCE.json](EVIDENCE.json). No shared crop data was changed.

Revision 2 uses John’s longer title **Reading the vegetable guides** and his new
group introduction. The opening sentence and separate rotation footnote are removed.
The previous source/checks are retained in `revision-01/`, with its PDF under the
matching output revision folder. No complete-book PDF was regenerated.

## Editable sources and checks

- [copy.json](copy.json): page text, group identities and reference parameters.
- [build.py](build.py): focused native PDF build, reusing the preserved calendar
  and typography helper; it does not assemble the complete book.
- [CHECKS.json](CHECKS.json): text, font embedding, bounds, calendar and palette checks.
- [VISUAL-REVIEW.json](VISUAL-REVIEW.json): inspection of the final rendered page.
- [PRESERVATION.json](PRESERVATION.json): unchanged source and full-book hashes.
- [INTEGRATION.json](INTEGRATION.json): replacement/removal and navigation plan.
- [LIBRARY.json](LIBRARY.json): delivery identity and local source.

Run with the project's PDF-capable Python runtime:

```sh
/Users/johnlennon/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 docs/publication/interior-revisions-2026-11-30/appendix-summary/build.py
```

## Next requested refresh

Replace the 29 November candidate's folio 165 with this page; omit its 166–167.
Rebuild the index at 166–169 and move the final blank to 170. This restores a
170-page candidate, assuming no further additions or removals. Retarget references,
links and bookmarks together, and retain all earlier PDFs and sources. The staged
main contents now points to the index at 166; it has not been rendered.

This is a requested review draft, not a new approval or a promoted edition. Wait
for John's explicit complete-book refresh request.
