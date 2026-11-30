# `pdf-builder`

**Type:** skill · **Requires:** Node 22.12+ and the pinned `@vivliostyle/cli`
(`npm ci`); Python 3.9+ with `pypdf` and `pillow` for inspection only ·
**Bundles:** `render.mjs`, `build-html.mjs`, `specimen.mjs`, `inspect_pdf.py`,
`preview.py`, `cover_probe.py`, `check_palette.py`, `fonts.mjs`, the design system with three
approved themes, a specimen, four templates and three examples

## What it is

Creates magazine-grade PDF documents with **HTML/CSS paged media** rendered by
**Vivliostyle** on Chromium: real page boxes, running heads, folios, footnotes,
drop caps, named pages, crop marks, PDF bookmarks and a tagged PDF.

It is a design system before it is a renderer:

- **Design system** — one `base.css` with the page model, type scale, layout and
  components; three themes that override tokens only (`swiss`, `editorial`,
  `technical`); every component shown once in `specimen.html`.
- **Typography** — Fira Sans and Fira Mono, fetched once from a pinned,
  checksummed source into a cache, then embedded as subsets. No installed font
  is required and none ships in the repository.
- **Colour** — one palette, `references/color-palette.css`, with 16 ramps. The
  build prepends it and refuses any hex outside it.
- **Structure** — archetypes, page budgets, front matter, contents, endings.
- **Production** — embedded fonts, tagging, bookmarks, palette checks,
  contact sheets, greyscale proof.

## When it triggers

- “Make this a PDF.”
- “I need a report / whitepaper / proposal / handout / printable guide.”
- “Turn this research into a document I can email.”
- “Design a cover and lay out this content.”
- “Reproduce this Word document as a designed PDF.”
- “Make it look like a high-end magazine.”

Adjacent tasks it should **not** take: slide decks (use `presentation-builder`),
fillable forms, signatures, OCR, or editing an existing PDF.

## Quickstart

```bash
cd skills/pdf-builder
npm ci
pip install -r scripts/requirements.txt

# Markdown → PDF, contents page included
node scripts/render.mjs report.md --theme editorial --toc

# The visual contract, all themes
node scripts/specimen.mjs            # writes out/pdf-builder/specimen-*.pdf

# A page-level template instead of Markdown
node scripts/build-html.mjs templates/report/template.html --theme editorial

# Inspect and preview
python3 scripts/inspect_pdf.py report.pdf --palette
python3 scripts/preview.py report.pdf --grey
```

`--theme` accepts `swiss` (default), `editorial` and `technical`. `--browser`
points at a system Chrome if you do not want the CLI's own download.

## Templates and examples

Four compositions ship; copy the closest one and cut it back. Each is
`template.html` plus `template.css`, built with `build-html.mjs`.

| Template | For | Pages |
| --- | --- | --- |
| `report` | Reports, white papers, proposals, annual reviews | 6 |
| `guide` | Handbooks, how-tos, procedures | 5 |
| `cheatsheet` | One- or two-page reference cards | 1 |
| `documentation` | Technical reference, API docs | 5 |

`examples/` holds three finished documents with source and PDF, one per theme:
`01-long-view` (editorial, A4, 4 pp), `02-night-shift` (swiss, A4, masthead
instead of a cover, 2 pp) and `03-field-notes` (technical, A5, 3 pp).

```bash
node scripts/build-html.mjs templates/report/template.html --theme editorial
node scripts/build-html.mjs examples/03-field-notes --theme technical --paper A5
```

## Frontmatter

| Key | Effect |
| --- | --- |
| `title`, `author`, `subtitle` / `kicker`, `date` | Masthead or cover, PDF metadata |
| `theme` | `swiss`, `editorial`, `technical` |
| `accent` | A palette hex; anything else fails the build |
| `paper` | `A4`, `A5`, `Letter`, or `210mm,297mm` |
| `toc` | Contents page with live page numbers |
| `cover` | Separate cover page instead of a masthead |
| `bleed` | Crop marks and 3 mm bleed |

## Components

- Headings h1–h4, lead paragraph, drop cap, pull quote, specimen block.
- Four callouts, one hue each: `note` (blue), `tip` (green), `warning` (orange),
  `takeaway` (warm gray), 600 on 50.
- Tables: bold identifying column, content-sized columns, no vertical rules.
- Statistics row, bar list, swatch list, figure cards, footnote, margin note.
- Cover, masthead, contents page, running heads, folios.

## Outputs

- A tagged PDF with embedded Fira subsets, bookmarks from the heading structure,
  and a contents page whose page numbers are live (`target-counter`).
- Optional crop marks and bleed.
- The Markdown source stays the editable original; the PDF is the reading copy.

## Files

| File | Purpose |
| --- | --- |
| `SKILL.md` | Workflow, house rules, Markdown and directive reference |
| `design-system/base.css` | Page model, type, layout, components, tokens |
| `design-system/specimen.html` | Every component once |
| `design-system/themes/*` | Token overrides + `theme.json` per theme |
| `scripts/render.mjs` | Markdown → directives → Vivliostyle → PDF |
| `scripts/specimen.mjs` | Builds the specimen for one or all themes |
| `scripts/build-html.mjs` | Page-level HTML template → PDF |
| `templates/` | `report`, `guide`, `cheatsheet`, `documentation` |
| `examples/` | Three finished documents with source and PDF |
| `scripts/inspect_pdf.py` | Fonts, boxes, tagging, bookmarks, palette (`--json`) |
| `scripts/preview.py` | Page PNGs and contact sheets, colour and greyscale |
| `scripts/cover_probe.py` | Crop and luminance proof for a cover image |
| `scripts/check_palette.py` | Repo-wide palette audit |
| `scripts/palette.mjs` | Palette contract enforced at build time |
| `scripts/fonts.mjs` | Resolves, downloads and checksums the font pack |
| `references/color-palette.css` | The only source of colour |
| `references/*.md` | Editorial, layout, covers, typography, structure, production |

## Limitations

- Node and a Chromium are required; the first build downloads the browser.
- No JavaScript in the pipeline — deterministic HTML/CSS only.
- Vivliostyle does not repeat `<thead>` when a table breaks, so tables are kept
  whole rather than split without their labels.
- Text inside inline SVG embeds as Type 3; charts with labels are built in HTML.
- No PDF/A or PDF/X by default.
- The renderer guarantees a valid, well-spaced PDF, not a good one. Read it.

## Related

- `research-outputs` calls this skill for guides and cheat sheets.
- `presentation-builder` for slide decks, including PDF exports of decks.
