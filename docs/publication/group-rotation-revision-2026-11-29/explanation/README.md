# Growing groups and rotation: explanation pages

Working review dated 29 November 2026. John has authorised the seven-group structure and the rebuild. The new copy, colours and finished layouts still require his review; these files do not record author approval.

## Components

| Folios | Component | Purpose |
| --- | --- | --- |
| 142–143 | `Vegetable-Guru-Rotation-and-Planning.pdf` | Basic explanation, seven colours, four rotation groups, retained photographs and succession advice, four-year matrix and flexible planning |
| 165–167 | `Vegetable-Guru-Appendix-Groups-and-Rotation.pdf` | Calendar schematic; complete guide membership and exceptions; worked planning instructions and protected-cropping caveats |
| Review only | `Vegetable-Guru-Growing-Groups-Five-Page-Review.pdf` | All five replacement/new pages together |

PDFs and page/spread PNGs are in `output/pdf/group-rotation-revision-2026-11-29/explanation/`. Exact delivery hashes are in `DELIVERY.json`. `CHECKS.json` contains text geometry, source hashes and page checks. `VISUAL-REVIEW.json` records inspection of the final pages and their real facing pairs.

The Appendix split is:

- 165: reading the retained runner-bean calendar; seven colours and their rotation numbers.
- 166: all 44 guide memberships; shungiku, spinach and sweetcorn exceptions; relatives that cross colour groups; perennials and mushrooms outside the annual cycle.
- 167: four-year worked matrix and exact key; choosing crops, allocating ground and recording succession; greenhouses, containers and flexible planning.

The page 166 membership key contains crop names, not printed guide locators. The complete crop-guide navigation remains in the book contents. The existing greenhouse page 164 faces Appendix 165; it is not owned or rebuilt here.

## Rebuilding

Run from the print repository with Python containing ReportLab, pypdf, pypdfium2 and Pillow:

```sh
python3 docs/publication/group-rotation-revision-2026-11-29/explanation/build.py --rotation-start 142 --appendix-start 165 --kale-pages 50-51
```

`copy.json` is the editable prose source. The builder reads live group labels/memberships from `../hackriculture-data/vegetable_groups.json`, the rotation mapping from `../hackriculture-data/growing_rotation.json`, and colours from `src/print/familyThemes.json`. It reads the selected calendar source directly and checks hashes for the five retained photographs. The type remains embedded native Nunito/Nunito Bold/Lilita and diagrams are vector paths; no page is flattened into an image.

Printed folios and cross-references are parameters. Mirrored 17 mm inner / 8 mm outer margins follow the folio parity. Trim remains 185 × 240 mm. Main body copy is 9.45 pt, lead copy 10.12 pt; normal body type was not reduced to fit. Source notes and compact diagram labels use their established smaller sizes.

This build produces its own physical spread previews for 142–143 and 166–167. The final 164–165 preview was assembled from the assembly agent's `Greenhouse-164-References.pdf` and this Appendix page. Its external source hash is retained in the visual review record.

## Content decisions

The earlier three-photo example is retained but labelled rotation groups 1, 2 and 4, rather than misleadingly presenting peas → cabbages → carrots as three consecutive years of the new four-group plan. All five selected photos remain unchanged, including their established crops.

The broad-bean–kale example remains. Both families must be recorded; a second crop does not create a fresh rotation year. The worked matrix returns a group in Year 5, leaving three intervening growing seasons in that example. Neither this timing nor a change of colour is presented as a cure for persistent soil disease.

The former family table is recast as the complete Appendix membership key and explicit cross-colour family notes. Useful advice on roots, fertility, records, soil disease, clearing dates and John's flexible small-plot approach is retained. The new group order is an editorial application of the authorised plan, supported by the recorded research, not a claim that all vegetables have identical requirements or that there is one universal rotation system.

No canonical crop record, approved source file, master interior, current-output pointer or approval file is modified by this builder. No paid service or new generated artwork is used.
