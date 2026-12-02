# Seven-group category styling

This is the working 29 November 2026 revision, awaiting John's review of the new
page styling. It preserves the latest 170-page candidate's approved crop copy,
entry layouts, drawing geometry, diagnostic art and native fonts. It is not a
replacement print master or an image-resolution uplift.

## Shared palette and classification

`src/print/familyThemes.json` is the single print-palette source. Its seven IDs and
labels match `hackriculture-data/growing_rotation.json` exactly. All groups share
warm cream paper and dark forest-green body ink, with olive, green, coral, ochre,
orange, teal and slate accents. The dark heading colours and body ink pass a 4.5:1
screen contrast check on their intended light fields. Names accompany colours.

`src/print/familyTheme.ts` maps every live Troubles subject to its primary palette.
Celery Troubles also covers celeriac, so its header names both **Salads & Leafy
Crops** and **Roots & Onions**, in their respective colours. This is a two-label
exception, not an eighth theme. Existing crop/condition labels retain their scope.

## Native component contract

Output: `output/pdf/group-rotation-revision-2026-11-29/palette/Vegetable-Guru-Seven-Group-Components.pdf`.

The component contains 129 pages in baseline order: 88 guide pages (old folios
8–95), then 41 Troubles pages (old folios 98–138). `PAGE-MAP.json` identifies every
baseline folio and zero-based component index. Assembly reorders complete guide
pairs, changes final folios and updates references. Oriental Leaves opens at
component index 60 (baseline folio 68); root supplies its separate rotation-note
overlay. This palette component does not include that note.

`DELIVERY.json` records source/output hashes. `PAINT-CHECKS.json` records each
source image, old/new category, role, flat CMYK colour, eligible pixel count and
painted pixel count. `PRESERVATION-CHECKS.json` verifies every page's non-header
native text, font, position and size, plus the exact bytes and colour metadata of
all original executed image streams. `MASK-CHECKS.json` documents the separate
vector-mask tests and visual samples.

`NATIVE-PAPER-CHECKS.json` additionally audits the three exact legacy CMYK paper
tokens retained in later composite layouts. Those native fills are changed to the
same shared cream as the image fragments, avoiding old green or rose margins
around cream entry rectangles. Their codes are independently corroborated by 42
source-image paper regions; no general light-colour threshold is used.

`TITLE-DOT-CHECKS.json` identifies the isolated native terminal dot on every one
of the 44 guide-opening titles. Each dot uses its new category's accent; its text,
font, size and transformation remain unchanged. The correction adds a local
colour state only around that glyph, so no calendar or artwork colours change.

## Bounded recolouring method

The baseline contains native text over flattened CMYK page graphics. Rebuilding
from the older browser layout would lose later approved changes, so `build.py`
retains the native pages and inserts small colour stencils immediately after each
affected image invocation, using its exact existing transformation and clipping.
It never replaces or recompresses original artwork streams.

`region_masks.py` derives category-fill eligibility from the earlier vector source,
not from guessed picture colours. Text is excluded; image alpha is respected;
botanical and diagnostic artwork is protected. For opaque Multiply images, only
near-white background connected to an image edge is eligible. Coloured art,
isolated white details and a protective boundary remain excluded. Growing-calendar
signals and Core Needs diagrams are explicitly excluded from non-paper changes.

Within each eligible region, the stencil additionally requires the actual current
CMYK pixel to match its dominant flat category fill within five channel levels.
This second test protects later content and clipped fragments. The original
palette is resolved from the embedded image's hash, which matters where later
Troubles layouts combine fragments from different source folios. Masks and image/
theme conversions are cached. Exact binary masks are retained as compressed NPZ
files in the output directory; per-source role masks and geometry records are in
its `masks` subdirectory.

Conservative boundaries, very thin rules, original calendar dark fields and tiny
bleed-repair strips retain their existing rendering. These are not substituted
with broad colour replacements. No photograph grading or source-art revision is
included. The resulting RGB stencils are for the review candidate; final print
colour/preflight and the deferred physical-proof comparison remain separate.

Native category labels use the original 10 pt Nunito Black glyph source. The
longest opening-page label has a bounded horizontal width adjustment to avoid
the inherited season symbols. Body text stays at its original size and location.

## Reproduction and checks

Use the project's Python runtime (pypdf, pypdfium2, Pillow and NumPy):

1. Run `build.py`. It checks the expected baseline SHA256 before changing anything.
2. Run `fix-title-dots.py` to apply the bounded native decorative-dot accents.
3. Run `check-preservation.py` against the completed component and page map.
4. Inspect the selected `after-*.png` pages and assembled full-book contact sheets.

`fix-celery-header.py` is the bounded correction used on the already-running first
batch; the current builder includes that mixed header directly. There is no need
to apply it again to a fresh build.
`fix-native-paper.py` is the equivalent post-pass paper correction for the first
batch; the current builder also includes those exact source tokens directly.

Run focused source tests with the pinned Node 24 runtime:
`npm run test:focused -- src/print/familyTheme.test.ts src/print/troubleContent.test.ts`.
The broader adapter test additionally reports pre-existing stale saved layouts;
these must not be silently approved merely to make tests green. Canonical
category-only dependency rebasing is owned and audited by the data migration.

The prior palette values are frozen in `PRIOR-PALETTES.json` solely to identify
legacy source colours. They are not live category definitions.
