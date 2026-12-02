# `pdf-builder`

**Type:** skill · **Requires:** Node 22.12+ (the CLI is found in `node_modules`,
the npx cache or `PATH`, and only fetched through npx if absent); Python 3.9+ for
inspection (pypdf + pillow optional; poppler is the fallback) ·
**Bundles:** `render.mjs`, `build-html.mjs`, `specimen.mjs`, `inspect_pdf.py`,
`lint_layout.py`, `audit_type.py`, `review.py`, `preview.py`, `cover_probe.py`, `check_colors.py`,
`fonts.mjs`, `paper.mjs`, `colors.mjs`, `engine.mjs`, the design system with six
themes, a specimen, a nine-page showcase and six templates

## What it is

Creates magazine-grade PDF documents with **HTML/CSS paged media** rendered by
**Vivliostyle** on Chromium — real page boxes, running heads, folios, footnotes,
drop caps, named pages, crop marks, PDF bookmarks and a tagged PDF. A plain
**Chromium** engine is available for hand-composed fixed-page layouts.

It is written in the voice of a design director who signs the document off, and
it is a design system before it is a renderer:

- **Design system** — one `base.css` with the page model, type scale, layout,
  components and tokens; six themes that override tokens only (`ink`, `book`, `swiss`,
  `editorial`, `technical`, `editorial-serif`); core components shown once in
  `specimen.html` and used in context in `showcase/`.
- **Typography** — Lato as the default humanist sans (with Fira Mono), Fira Sans
  for technical work, and Spectral as an optional display serif. Packs are
  fetched once from pinned, checksummed sources into a cache, then embedded as
  static subsets. No installed font is required.
- **Colour** — OKLCH. `references/colors.css` ships starter ramps, but colour is
  chosen from the subject and declared in the theme. The build audits the
  contrast of the semantic pairs and reports it; it does not reject a colour.
- **Components** — covers (white, band, split, numeral), openers, dividers,
  half-titles, spec sheets, tags, feature grids, charts (bars, dots/ranges,
  stacks, heatmaps, bullet, matrix), diagram primitives (context, hub, rails,
  stages, layers, quadrant, timeline), tables, callouts, marginalia, footnotes,
  bylines, end marks, imprints, colophons.
- **Patterns** — `references/patterns.md` catalogues the print devices (openers,
  grid and rhythm, typography, charts, diagrams, covers and series) with when to
  use each and how to build it from the tokens.
- **Structure** — archetypes, page budgets, front matter, contents, endings.
- **Production** — embedded fonts, tagging, bookmarks, colour and contrast audits,
  layout lint, per-sheet reports, greyscale proof.

## Office print first

The default delivery is white A4 printed on an office laser or inkjet, so the
system avoids ink-heavy design:

- white paper, 20 mm margins, content inside the printable area;
- no full-page or half-page colour fields, no tinted callouts, no full-bleed;
- one accent in text, rules and small marks; target under 20% ink per sheet;
- band, split, full-field covers and `.plate` are press-only;
- `review.py --printer office` warns on ink coverage and edge contact.

## Design system at a glance

| Area | Elements |
| --- | --- |
| Page and rhythm | Page model and tokens, `.page-fill`, baseline grid, `.divider`, `.plate`, `.one-idea`, density ladder, paper and orientation |
| Type | Lato default, Fira technical, Spectral display; ratio ladder and size ranges, measure and leading, drop cap, standfirst, run-in head, sidehead, pull quote, captions |
| Covers | Typographic white, numeral (office); band and split (press only); half-title; series rule; imprint |
| Data | Zero-based bars, dot/range plots, 100% stacks, heatmaps, bullet rows, comparison matrices, spec sheets, tags, stats |
| Diagrams | Context frame, hub and rails, numbered stage grid, layer stack, quadrant, timeline, annotated key lists |
| Furniture | Running heads, alternating folios, margin notes, footnotes, bylines, end marks, colophon |

## When it triggers

- "Make this a PDF."
- "I need a report / brief / whitepaper / proposal / handout / printable guide."
- "Turn this research into a document I can email."
- "Design a cover and lay out this content."
- "Reproduce this Word document as a designed PDF."
- "Make it look like a high-end magazine."

Adjacent tasks it should **not** take: slide decks (use `presentation-builder`),
fillable forms, signatures, OCR, or editing an existing PDF.

## How to use

```bash
cd skills/pdf-builder
# Optional; inspection falls back to poppler without these.
pip install -r scripts/requirements.txt

# Markdown → PDF, contents page included
node scripts/render.mjs report.md --theme editorial --toc

# Page-level HTML, with a fixed-page Chromium build
node scripts/build-html.mjs templates/brief --theme editorial-serif
node scripts/build-html.mjs templates/brief --theme editorial-serif --engine chromium

# The visual contract, all themes
node scripts/specimen.mjs            # writes out/pdf-builder/specimen-*.pdf

# Inspect, lint, preview one page
python3 scripts/inspect_pdf.py report.pdf --colours
python3 scripts/audit_type.py report.pdf --strict
python3 scripts/review.py report.pdf --budget 20:25
python3 scripts/lint_layout.py report.pdf
python3 scripts/preview.py report.pdf --page 4 --dpi 200
```

`--theme` accepts `ink` (default), `book`, `swiss`, `editorial`, `technical` and
`editorial-serif`. `--browser` points at a system Chrome, `--watch` rebuilds on
change, and `--engine` selects the renderer.

## Engines

| Engine | Use when | Gives up |
| --- | --- | --- |
| `vivliostyle` (default) | Editorial documents: running heads, contents page numbers, footnotes, bookmarks, crop marks | A little speed and a Node layer |
| `chromium` (`--engine chromium`) | Hand-composed fixed-page layouts where every page is a designed object | `string-set` running heads, `target-counter` page numbers, bookmarks; check every page for overflow |

A build that hits a private registry with bad credentials retries once against
registry.npmjs.org, then prints the command that fixes it.

## Themes

| Theme | Voice | Status |
| --- | --- | --- |
| `ink` | Ink navy, Lato, tight grid — the house default | approved |
| `book` | Ivory cover, navy spine, brass hairlines, serif cover only | approved |
| `swiss` | Petrol sans, tight grid, type does the work | approved |
| `editorial` | Red sans, warm margin, cover-led | approved |
| `technical` | Teal, denser, documentation and code | approved |
| `editorial-serif` | White paper, navy headings, rust accent, Lato + Spectral | experimental |

A theme is `approved`, `experimental` or `review`. Production work uses approved
themes; `experimental` is allowed with a stated reason; `review` is unexamined.

## Font packs

| Pack | Families | Faces | Role |
| --- | --- | --- | --- |
| `lato` | Lato, Fira Mono | 300–900 + italics; mono 400/700 | Default body, labels, furniture, code |
| `fira` | Fira Sans, Fira Mono | 400/500/600/700 + italics; mono 400/700 | Technical body, code |
| `serif` | Spectral | 300/400/500/600 + italics | Display; optional long-form body |

Themes declare their packs in `theme.json`; only the serif theme downloads
Spectral. Packs are pinned, checksummed and cached. `--font-pack lato,serif`
adds the serif to any theme; `--font-dir DIR` uses a local family instead.

## Colour and paper

The house default is **ink navy** (`ink`): use it unless the brief asks for another
colour or voice. Colour is otherwise chosen from the subject, built as 50–900 steps in
OKLCH, and audited:

```bash
node scripts/colors.mjs --audit design-system/base.css design-system/themes/editorial/theme.css
python3 scripts/check_colors.py          # advisory: hard-coded colours + every theme
```

Aim for 4.5:1 for text and 3:1 for large display. A warm paper tint is ink in a
PDF; if the stock matters, say so in the colophon.

A4 portrait is the default. `--paper` accepts `A5`, `Letter`, `16:9`, `4:3`,
`square`, a custom `210mm,297mm`, and `--orientation portrait|landscape`. The
geometry drives `--page-w`, `--page-h`, covers, plates and `.page-fill`.

## Templates

Six compositions ship; copy the closest one and cut it back. Each is
`template.html` plus `template.css`, built with `build-html.mjs`.

| Template | For | Pages |
| --- | --- | --- |
| `report` | Reports, white papers, proposals, annual reviews | 6 |
| `brief` | Decision briefs, product briefs, memos; one section per page | 5–6 |
| `guide` | Handbooks, how-tos, procedures | 5 |
| `cheatsheet` | One- or two-page reference cards | 1 |
| `documentation` | Technical reference, API docs | 5 |
| `book` | Book/lecture edition: cover, contents, chapter, field notes | 5 |

```bash
node scripts/build-html.mjs templates/report/template.html --theme editorial
node scripts/build-html.mjs templates/brief --theme editorial-serif
node scripts/specimen.mjs --themes editorial-serif
```

`build-html.mjs` inlines the OKLCH ramps, `base.css` and the theme, picks up
`template.css`, `document.css`, `style.css` or `print.css` from the document's
directory, and writes the PDF beside the input unless `-o` says otherwise.

## Frontmatter

| Key | Effect |
| --- | --- |
| `title`, `author`, `subtitle` / `kicker`, `date` | Masthead or cover, PDF metadata |
| `theme` | `ink` (default), `book`, `swiss`, `editorial`, `technical`, `editorial-serif` |
| `orientation` | `portrait` or `landscape` |
| `direction`, `concept`, `signature`, `profile` | Art-direction record; `profile` sets lint thresholds |
| `accent` | A hex or `oklch()` value; audited for contrast |
| `paper` | `A4` (default), `A5`, `Letter`, `16:9`, or `210mm,297mm` |
| `toc` | Contents page with live page numbers |
| `cover` | Separate cover page instead of a masthead |
| `bleed` | Crop marks and 3 mm bleed |
| `font` | Font pack list, e.g. `lato,serif` |

## Components

| Group | Elements and classes |
| --- | --- |
| Covers | `.cover` (white), `.cover--numeral`; `.cover--band` and `.cover--split` are press-only; `.halftitle` |
| Openers and dividers | `.masthead`, `.kicker`, `.lead`, `.byline`, `.divider` with numeral, `.one-idea` |
| Typography | `.drop`, `.runin`, `.sidehead`, `.pullquote`, `.hang`, `.end`, `.specimen` |
| Fact and feature blocks | `.spec-sheet` (grouped definition list), `.tags`, `.feature-grid`, `.stats` |
| Charts | `.chart` + bars, `.chart-dots`, `.stack`, `.heatmap`, `table.matrix`, `.bullet`, `.key-list` |
| Diagrams | `.diagram`/`.diagram-context`, `.diagram-node`, `.diagram-hub`, `.rail`, `.stages`, `.layers`, `.quadrant`, `.timeline` |
| Tables and data | Bold identifying column, content-sized columns, `.num` rail, no vertical rules |
| Callouts | `note` (blue), `tip` (green), `warning` (orange), `takeaway` (indigo), 600 on 50 |
| Page furniture | Running heads, alternating folios, `.margin` notes, footnotes, `.imprint`, `.colophon` |
| Plates | `.plate` (full-measure figure), `.page-fill` with derived height |

Four callouts share one construction rule: one hue per kind, two steps of its own
ramp, a label, no icon.

## Outputs

- A tagged PDF with embedded font subsets, bookmarks from the heading structure,
  and a contents page whose page numbers are live (`target-counter`).
- Optional crop marks and bleed (Vivliostyle only).
- The Markdown or HTML source stays the editable original; the PDF is the reading
  copy.

## Files

| File | Purpose |
| --- | --- |
| `SKILL.md` | Workflow, house rules, Markdown and directive reference |
| `design-system/base.css` | Page model, type, layout, components, tokens |
| `design-system/specimen.html` | Core components once |
| `design-system/showcase/` | A finished nine-page example of the system in use |
| `design-system/themes/*` | Token overrides + `theme.json` per theme |
| `scripts/render.mjs` | Markdown → directives → Vivliostyle → PDF |
| `scripts/specimen.mjs` | Builds the specimen for one or all themes |
| `scripts/build-html.mjs` | Page-level HTML template → PDF (Vivliostyle or Chromium) |
| `scripts/engine.mjs` | CLI lookup, registry retry, Chromium runner |
| `templates/` | `report`, `brief`, `guide`, `cheatsheet`, `documentation`, `book` |
| `scripts/inspect_pdf.py` | Fonts, boxes, tagging, bookmarks, colours (`--json`) |
| `scripts/lint_layout.py` | Emptiness, voids, widows, overflow (`--json`, `--headings`) |
| `scripts/audit_type.py` | Font families and sizes; serif and size floor (`--strict`) |
| `scripts/preview.py` | Page PNGs, crops, contact sheets (`--page`, `--dpi`, `--crop`) |
| `scripts/review.py` | Per-sheet report: PNGs, fill/ink, issues, contrast |
| `scripts/cover_probe.py` | Crop and luminance proof for a cover image |
| `scripts/check_colors.py` | Advisory colour and contrast audit |
| `scripts/colors.mjs` | OKLCH conversion and contrast audit |
| `scripts/paper.mjs` | Paper geometry and orientation |
| `scripts/fonts.mjs` | Resolves, downloads and checksums the font packs |
| `references/colors.css` | OKLCH starter ramps, not enforced |
| `references/art-direction.md` | Direction cards, signature budget, colour and type method |
| `references/patterns.md` | Catalogue of print devices: when to use, how to build |
| `references/*.md` | Editorial, layout, covers, typography, structure, production |

## Checks

| Command | Answers |
| --- | --- |
| `inspect_pdf.py --colours` | Fonts embedded and not Type 3, page size, tagging, bookmarks, blank pages and rendered fills. Uses pypdf or poppler. |
| `lint_layout.py --profile house\|expressive` | Pages that stop early, mid-page voids, single-word last lines, text outside the page box. Craft errors fail; taste warnings are advisory. `--headings` adds a best-effort stranded-heading check. |
| `review.py --theme NAME` | Per-sheet PNGs, fill/ink measurements, layout issues and contrast. `--printer office` (default) also warns above 20% ink or within 2 mm of the edge. |
| `preview.py --page N --dpi 200` | One page, big; or a millimetre crop. `--grey` writes the honest contact sheet. |
| `check_colors.py` | Advisory hard-coded-colour scan plus the contrast audit of every theme. |

`lint_layout.py` is a net, not a substitute for looking. A PDF that has not been
looked at is a draft.

## Showcase

`design-system/showcase/` is a finished nine-page example — typographic cover,
contents, divider, essay, fact sheet, charts, system diagram, rules, colophon —
built from the same components, all office-print safe:

```bash
node scripts/build-html.mjs design-system/showcase --theme editorial-serif \
  -o out/pdf-builder/design-system-showcase.pdf
```

Use `preview.py` for the colour and greyscale contact sheets, and `review.py
--theme editorial-serif` for the per-sheet report. The specimen proves the
components exist; the showcase shows them doing a job.

## Revisions

Keep the source beside the PDF; never edit the PDF. Small changes go to one
layer only:

| Request | Edit |
| --- | --- |
| Content | Markdown or HTML |
| One section or page | local `template.css` or that section's markup |
| Colour, type, margins | theme tokens |
| Paper or orientation | `paper` / `orientation` |

An HTML source can remember its build settings, so a rebuild does not need the
flags again:

```html
<meta name="pdf-theme" content="editorial-serif">
<meta name="pdf-paper" content="A4">
```

`build-html.mjs --watch` watches the document, local CSS and images.
`preview.py --page N` and `review.py --page N` check only the changed page; run
the full review again before delivery.

## Limitations

- Node and a Chromium are required; the first build downloads the browser and
  the font packs.
- No JavaScript in the pipeline — deterministic HTML/CSS only.
- Vivliostyle does not repeat `<thead>` when a table breaks, so tables are kept
  whole rather than split without their labels.
- Text inside inline SVG embeds as Type 3; charts with labels are built in HTML.
- Variable fonts embed as Type 3; the serif pack uses static faces for this reason.
- Office printers cannot print to the edge; full-bleed patterns are press-only.
- The Chromium engine drops `string-set` running heads, `target-counter` and
  bookmarks.
- No PDF/A or PDF/X by default.
- The renderer guarantees a valid, well-spaced PDF, not a good one. Read it.

## Related

- `research-outputs` calls this skill for guides and cheat sheets.
- `presentation-builder` for slide decks, including PDF exports of decks.
