# hackriculture-print

Local gardening editor and print generator. The active publication is a
UK-focused, non-waterproof POD book at **185 × 240 mm**. A4 sheets remain supported;
A5/A6 are selectable but unreviewed. Canonical gardening data lives beside this
repository in `hackriculture-data`, shared with the website and video projects.

## Start or resume

Read [AGENTS.md](AGENTS.md), [SHARED-DATA.md](SHARED-DATA.md) and
[the current handover](docs/handover/START-HERE.md). The handover is the single
entry point for current decisions, component status, outstanding work and
publication/automation boundaries. It distinguishes approved designs from
working book proofs and historical evidence. Follow John's latest instruction.

**Latest state, 25 November:** John adopted the photorealistic interior as the **official working edition** and retired the previous interior. [Current edition](docs/publication/current-edition/README.md) · [Official 174-page PDF](output/pdf/current/Vegetable-Guru-Interior.pdf) · [Verified archive and restoration guide](docs/publication/edition-transition-2026-11-25/README.md). Seven new opening/divider pages are installed with native lettering and independent layers; the other 167 pages retain the latest corrected proof source. The cream cover is unchanged. Previous publication files, editable sources, artwork, fonts and data are archived with checksums, including the exact ordered Bookvault pair.

Before another printer upload, upscale and inspect the low-resolution backgrounds, verify at least 300 ppi at placement, and complete bleed/colour preparation and print preflight. Adoption did not purchase services or change the order already placed. The physical second proof represents the 23 November edition and remains the comparison baseline. On 27 November, John authorised [ten Troubles FIX rewrites](docs/publication/troubles-fix-rewrite-2026-11-27/README.md): full and concise advice are saved in five canonical records, with a separate eight-page proof for review. The complete official interior has not yet been reassembled.

Before design or artwork work, use the handover's
[project skill map](docs/handover/START-HERE.md#design-skills--use-before-design-work)
and read the applicable skill files. They are the starting point for continued
work, together with the saved design system and approved source assets.

For drafting or rewriting prose in John's voice, use
[Write Like John](/Users/johnlennon/.codex/skills/write-like-john/SKILL.md),
the personal skill built from his three DIY Home Insulation books. It covers
sentences through chapters, including composition from notes/data, using correct
British English while preserving meaning. The handover records its use and
the current copy approvals; new book copy still needs John's review.

[Gardening Research](/Users/johnlennon/.codex/skills/gardening-research/SKILL.md)
is installed for practical summaries: exact canonical JSON first, John's own book
and corrected transcripts in the sibling
[hackriculture-resources library](../hackriculture-resources/README.md) next,
online sources last. Online disagreements use a simple majority; substantive
conflicts with John's local material require his clarification. The Vegetable
Expert has been removed from the active library. The skill uses Write Like John
and, when requested, the existing artwork
and layout skills to produce illustrated pages. The book-design skill's
[topic-page composition workflow](.agents/skills/vegetable-guru-book-design/references/illustrated-topic-pages.md)
covers headers, text/image relationships and visual revision. Research drafts
remain separate from structured JSON and approved book pages. For techniques,
read the relevant manuscript and video accounts before outlining, and record
John’s method and reasons; web research fills named gaps. The
[thirteen-page expansion preview](docs/publication/topic-pages/techniques-expansion/REVIEW.html)
is approved as a completed collection on 12 October, with Organic growing second. Its final sources are preserved and included in the whole-book order preview.

For shared JSON work, use the
[hackriculture-data skill](../hackriculture-data/.agents/skills/hackriculture-data/SKILL.md)
in this and future sessions. Its maintained source is shared across the data,
print, website and video projects.

The [current full preview](docs/publication/current-edition/REVIEW.html) contains **174 interior pages**, Traditional measurements edition, with PDF page equal to folio. Title is 1, contents 2–3, Introduction 5, Guides 7, Troubles 97, Techniques 145 and index 170–173. Contents have chard top right and aubergine bottom left. All 44 facing guide pairs and body advice remain. The previous 178-page screen book with four cover-review leaves is now historical. [Exact sources](docs/publication/current-edition/EDITION.json) · [Asset registry](docs/assets/README.md).

For the local app, run `zsh start.command` and open <http://127.0.0.1:5173>.
The launcher selects the pinned Node version and asks privately for a session
admin password. Keep its terminal open; Control-C stops it. Admin saves and
browser-rendered PDFs need this server. Normal exports use no AI service.
Detailed startup and check commands are in [SETUP.md](SETUP.md).

The current index has 307 entries and 36 see references on pages 170–173.
Contents use the adopted balanced two-photo spread with 84 entries, one Vegetable Guides section heading and no category colours/key. [Contents notes](docs/publication/contents-update/README.md) and
[index notes](docs/publication/book-index/README.md) distinguish current derivatives
from frozen approvals.

Book opening/cover copy, contents and index terms are editable in the sibling
[book-layout folder](../hackriculture-data/book-layout/README.md). Use its guarded
writer for AI/app edits. `npm run book:check` validates copy; `npm run book:preview`
verifies and publishes the exact accepted current PDF. See the
[current workflow](docs/publication/current-edition/README.md).
It never reruns retired installers or exports the guide catalogue. Earlier
`book:build`, `book:entries` and `book:guide-key` commands retain standalone source
compositions; they do not build the current full preview.

## Document ownership

| Document | Use it for |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Standing work, editorial, data and verification rules |
| [Current handover](docs/handover/START-HERE.md) | Current scope, decisions, next actions and exact resume links |
| [Kindle maintenance and rebuild](docs/publication/kindle-full-draft-2026-12-01/MAINTENANCE.md) | Reflowable EPUB, changes from print, source updates, rebuilds and external backup |
| [Shared data](SHARED-DATA.md) | Canonical ownership, safe writes and retained catalogue policy |
| [Book design system](docs/BOOK-DESIGN-SYSTEM.md) | Shared colour, typography, geometry and section relationships, with approval status |
| [Book guide style](docs/BOOK-PRINT-STYLE.md) | Detailed approved compact vegetable/Troubles composition and fit rules |
| [A4 vegetables](docs/VEGETABLE-PRINT-STYLE.md), [A4 Troubles](docs/TROUBLES-PRINT-STYLE.md) | Retained sheet designs, only when working on A4 |
| [Asset registry](docs/assets/README.md) | Approved source compositions, illustrations and provenance |
| [Assisted printing](docs/ASSISTED-PRINT.md) | Preparation, source comparison and proof-review workflow |
| [Development](DEVELOPMENT.md), [setup](SETUP.md) | Live implementation, export profiles and commands |
| [Publication research](docs/publication/README.md) | Dated supplier/cost evidence and research limits |
| [Preparation checkpoint](docs/publication/BOOK-PREPARATION-STATE.json) | Technical coverage, file evidence and explicitly dated earlier batches |

The [Vegetable Guru book-design skill](.agents/skills/vegetable-guru-book-design/SKILL.md)
coordinates the overall design, applying the shared system and using layout or
[artwork](.agents/skills/vegetable-guru-artwork/SKILL.md) skills when needed.
Two layout skills cover fit, proof review and assisted export:
[Layout — book pages](.agents/skills/book-layout-review/SKILL.md) for the bound book,
and [Layout — single sheets](.agents/skills/guide-layout-review/SKILL.md) for
retained A4 guides. Both allow automatic selection; the sheet skill keeps its
original `guide-layout-review` identifier.
Read only the format and implementation details needed for the current task.
Frozen approvals record decisions at their date; old pending items are not a new
work queue. Git retains superseded instructions; do not create handover archives.
