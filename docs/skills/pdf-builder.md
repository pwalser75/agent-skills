# `pdf-builder`

**Type:** skill · **Requires:** Python 3.9+, `weasyprint`, `pypdf`, `pillow`; optional `reportlab` for the legacy renderer · **Bundles:** `make_pdf.py`, `inspect_pdf.py`, `cover_probe.py`, five example documents, Source Sans 3, Source Code Pro

## What it is

Creates magazine-grade PDF documents with **HTML/CSS paged media**. The renderer is
WeasyPrint: real page boxes, running heads, folios, `string-set`, `target-counter`,
named pages, cover images, columns, grids, PDF bookmarks and embedded
fonts.

It covers the parts that decide whether a document feels designed:

- **Art direction** — five complete example documents: an A4 annual report, an
  A5 architecture monograph, an A4 magazine feature, an A4 landscape product
  report, and a square recipe book. Different formats, grids, covers and page
  rhythms.
- **Structure** — archetypes, page budgets, front matter, contents, executive
  summaries, headings, endings.
- **Typography** — Source Sans 3, magazine body sizes, 45–75 character measure,
  display scale, small-caps furniture, folios, captions.
- **Layout** — 12-column asymmetric grids, two-column features, margin notes,
  cover imagery, tables, figures, pull quotes. Interior pages stay white.
- **Production** — embedded fonts, metadata, bookmarks, `inspect_pdf.py`.

The old low-level ReportLab renderer remains as `make_pdf_reportlab.py` for quick
drafts. It is not the recommended path.

## When it triggers

- “Make this a PDF.”
- “I need a report / whitepaper / proposal / handout / printable guide.”
- “Turn this research into a document I can email.”
- “Design a cover and lay out this content.”
- “Make it look like a high-end magazine.”

Adjacent tasks it should **not** take: slide decks (use `presentation-builder`),
fillable forms, signatures, OCR, or editing an existing PDF.

## Quickstart

```bash
python3 -m venv .venv
.venv/bin/pip install -r skills/pdf-builder/scripts/requirements.txt

# Designed document from Markdown
.venv/bin/python skills/pdf-builder/scripts/make_pdf.py report.md \
  -o report.pdf --style editorial

# A different art direction
.venv/bin/python skills/pdf-builder/scripts/make_pdf.py report.md \
  -o report-swiss.pdf --style swiss

# Build the five example documents
.venv/bin/python skills/pdf-builder/examples/build.py

# Smoke test
.venv/bin/python skills/pdf-builder/scripts/inspect_pdf.py report.pdf
```

Frontmatter carries title, subtitle, author, date, style and design choices:

```yaml
---
title: "The Quiet Interface"
subtitle: "Notes on designing documents that respect the reader"
author: "Field Notes Studio"
date: "2026"
label: "Design study"
style: editorial
accent: "#6B2F3A"
toc: true
---
```

## The five directions

`skills/pdf-builder/examples/` contains five different documents, with different
subjects, formats and page counts:

| Folder | Document | Format | Pages |
| --- | --- | --- | --- |
| `01-long-view` | Annual report | A4 | 6 |
| `02-concrete-spring` | Architecture monograph | A5 | 8 |
| `03-night-shift` | Magazine feature | A4 | 4 |
| `04-surface` | Product report | A4 landscape | 4 |
| `05-salt-smoke` | Recipe book | 210 mm square | 6 |

All use Source Sans 3, justified body text with hyphenation, embedded fonts,
bookmarks and page numbers. Only three of the five use a separate cover; the
other two start with a masthead on page 1. Covers may carry images; every
interior page is white stock. The five are exploration artifacts, not a house
style: choose one, then reduce it for production.

## Why WeasyPrint

The tooling was chosen by comparing layout engines:

| Engine | What it gives | What it costs |
| --- | --- | --- |
| **WeasyPrint** | CSS paged media: page boxes, margin boxes, `string-set`, `target-counter`, named pages, bookmarks, columns, grids, footnotes | No JavaScript; some advanced CSS is partial |
| Chromium print-to-pdf | Best CSS support | No page margin boxes, running heads, `target-counter` or bookmarks; manual pagination |
| PrinceXML | The most complete paged media + tagged PDF | Commercial licence |
| LaTeX | Unmatched long-form typography | Magazine layouts become manual boxes |
| ReportLab | Low-level control from Python | You draw every page; no editorial flow |

## The Zen of print

1. One idea per page.
2. White space is a material.
3. One accent, under five percent.
4. One typeface, three weights.
5. One dominant element per page.
6. Rhythm: busy opener, calm reading page.
7. Hairlines, not boxes.
8. Small caps, folios, captions — the quiet details.
9. No decoration without a job.
10. Respect the reader's time.

## Markdown and directives

Supported: `#`–`###` headings, paragraphs, lists, fenced code, blockquotes, pipe
tables (`---:` right-aligns a column), images, links, and inline bold/italic/code.
Directives add `stats`, `note`, `statement`, `specimen`, `swatches`, `bars`.

```markdown
::: stats
66 | characters per line
1.6 | body leading
1 | accent per page
:::
```

Not supported: footnotes, nested tables, HTML, or text wrap around images. The
Markdown renderer is a flow; for a bespoke magazine spread, start from a
reference template and compose page-level HTML.

## Flags

| Flag | Effect |
| --- | --- |
| `--style swiss\|editorial\|book\|poster` | Art direction |
| `-o PATH` | Output PDF |
| `--cover` / `--no-cover` | Add or suppress the title page; default is no cover |
| `--toc` | Generate a contents page with page numbers |
| `--accent #RRGGBB` | Override the accent colour |
| `-` as input | Read Markdown from stdin |

## What it produces

A PDF and the intermediate HTML. The HTML is useful for debugging layout and for
handing the design to a human designer. The Markdown remains the source of truth.

`inspect_pdf.py` reports page count, size, metadata, bookmarks, fonts, links,
images and low-text pages. Use it as a smoke test, then look at the pages.

## Files

| File | Purpose |
| --- | --- |
| `skills/pdf-builder/SKILL.md` | Workflow, Zen of print, design system, directives |
| `skills/pdf-builder/references/editorial.md` | Monocle/Kinfolk/MIT Tech Review/Wired/coffee-table art direction |
| `skills/pdf-builder/references/covers.md` | Cover pattern language |
| `skills/pdf-builder/references/color-palette.css` | The fixed colour palette |
| `skills/pdf-builder/references/structure.md` | Archetypes, page budgets, front matter, writing |
| `skills/pdf-builder/references/typography.md` | Frutiger alternatives, scale, measure, details |
| `skills/pdf-builder/references/layout.md` | Page geometry, grids, covers, tables, figures |
| `skills/pdf-builder/references/production.md` | Fonts, images, metadata, accessibility, preflight |
| `skills/pdf-builder/scripts/make_pdf.py` | Markdown → HTML/CSS → PDF via WeasyPrint |
| `skills/pdf-builder/scripts/inspect_pdf.py` | PDF smoke test |
| `skills/pdf-builder/scripts/cover_probe.py` | Crop and contrast proof for cover images |
| `skills/pdf-builder/scripts/check_palette.py` | Enforce the fixed colour palette |
| `skills/pdf-builder/scripts/make_pdf_reportlab.py` | Legacy ReportLab renderer |
| `skills/pdf-builder/examples/build.py` | Builds the five example documents |
| `skills/pdf-builder/examples/base.css` | Shared page model, type, tables |
| `skills/pdf-builder/examples/make_covers.py` | Duotone cover and plate images |
| `skills/pdf-builder/assets/styles/` | Generic Markdown directions for `make_pdf.py` |
| `skills/pdf-builder/examples/01-…` … `05-…` | HTML, CSS, PDF, contact sheet |
| `skills/pdf-builder/assets/fonts/` | Source Sans 3 and Source Code Pro (OFL) |

## Limitations

- **WeasyPrint is not a browser.** Test grid, columns and named pages. Set
  `column-fill: auto` for short multi-column content; balanced columns can loop.
- **No tagged PDF by default.** WeasyPrint can emit PDF/UA with the right variant
  and semantic HTML; verify with a checker. ReportLab output is untagged.
- **No PDF/A by default.** Export a PDF/A copy from the source if the document is a
  record.
- **Page-level art direction is manual.** The generic Markdown renderer is a flow;
  for a magazine spread, start from a reference template.
- **It does not judge the document.** It guarantees a valid, well-spaced PDF, not a
  good one. Read it.

## Checking the output

Open the PDF at 100%. Check page 1, the widest table, every figure, the last page.
Run `inspect_pdf.py` for fonts, metadata, bookmarks and blank pages. Print one page
in greyscale. A PDF that has not been looked at is a draft.
