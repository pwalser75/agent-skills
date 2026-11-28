# `pdf-builder`

**Type:** skill · **Requires:** Python 3.9+, `reportlab`, optionally a TrueType font · **Bundles:** `scripts/make_pdf.py`

## What it is

Renders a Markdown document into a modern, printable PDF: humanist sans type, 1.6 line
spacing, one accent colour, generous margins, captioned diagrams, and tables without
vertical rules.

Two things are bundled. The renderer does the typography, so output is consistent and
nobody has to hand-tune spacing. The guidance covers the part a renderer cannot do:
structure, figure captions, and when a diagram is worth a page.

It needs no LaTeX, LibreOffice, or headless browser — one Python package, so it works
on a bare machine and inside a container.

## When it triggers

- "Make this a PDF."
- "I need a handout / one-pager / printable guide."
- "Write a tutorial for the team and send it to me."
- "Turn the research into a document I can email."
- "Give me something to print for the workshop."

Adjacent tasks it should **not** take: slides (use `presentation-builder`), fillable
forms, signatures, OCR, or editing an existing PDF. It renders documents; it does not
manipulate them.

## How to use it

```bash
python3 -m venv .venv
.venv/bin/pip install -r skills/pdf-builder/scripts/requirements.txt

.venv/bin/python skills/pdf-builder/scripts/make_pdf.py guide.md \
  -o guide.pdf --title "Doing the Thing"
```

| Flag | Effect |
| --- | --- |
| `-` as input | Read Markdown from stdin |
| `-o PATH` | Output path (default: input with `.pdf`) |
| `--font FAMILY` | `lato` (default), `source-sans`, `inter`, `plex`, `fira`, `dejavu`, `noto`, or a `.ttf` path |
| `--ttf PATH` | Alias for `--font <path>` |
| `--line-spacing N` | Body leading, default `1.62` |
| `--font-size N` | Base size in points, default `11` |
| `--margin N` | Margin in mm, default `22` |
| `--page-size a4\|letter` | Paper size |
| `--title`, `--author` | Override frontmatter |
| `--no-page-numbers` | Drop the footer |

Supported Markdown: `#`–`####` headings, paragraphs, bullets (one nesting level),
numbered lists, fenced code, blockquotes, `---` rules, pipe tables, `![alt](path)`
images, and inline `**bold**`, `*italic*`, `` `code` ``.

### Typography

The default font is Lato — a humanist sans in the spirit of Frutiger, with real
italics and an open licence. If it is not installed the renderer falls through Source
Sans 3, Inter, IBM Plex Sans, Fira Sans, Noto Sans and DejaVu Sans, then Helvetica with
a warning on stderr. Install one, or drop `.ttf` files into `assets/fonts/`; see
`skills/pdf-builder/assets/fonts/README.md`.

Only `.ttf` files can be embedded. A `.otf` with PostScript outlines fails with
`postscript outlines are not supported`.

Body text is left-aligned, never justified, at roughly 70–85 characters per line.
Headings use the same family in bold: plain titles, no display faces, no letter-spaced
caps.

### Diagrams

A figure belongs when it shows a relationship — flow, hierarchy, sequence, before and
after — that prose would describe badly. Generate it with Graphviz, Mermaid rendered to
PNG, or matplotlib; do not draw it with characters, because ASCII art wraps
unpredictably on a page. Ship PNG at roughly 1600 px wide, keep the palette to the
accent plus neutrals, and always caption it: the caption carries the takeaway.

## What it produces

A PDF at the given path, plus a one-line report of path and size. The Markdown remains
the source of truth — re-render after edits instead of patching the PDF.

## Files

| File | Purpose |
| --- | --- |
| `skills/pdf-builder/SKILL.md` | Workflow, typography and writing guidance |
| `skills/pdf-builder/scripts/make_pdf.py` | The renderer (no system dependencies) |
| `skills/pdf-builder/scripts/requirements.txt` | `reportlab` |
| `skills/pdf-builder/assets/fonts/README.md` | Font install and licensing notes |

## Limitations

- **Footnotes, nested tables, and HTML are not supported.** The skill says so rather
  than silently dropping content.
- **One level of list nesting.** Deeper structure needs a table or a sub-document.
- **No table of contents or PDF bookmarks.** For a long document, add a manual contents
  page.
- **No `.otf`/CFF fonts.** TrueType only; variable fonts embed at their default
  instance.
- **Images are centred full-width.** No float, wrap, or two-column layout.
- **Styling is fixed.** Accent colour, margins and scale live in the script; fork it
  for a house style.
- **It does not judge the document.** It guarantees a valid, well-spaced PDF, not a
  good one.

## Checking the output

Table cells and figures are the usual casualties of a fixed content width. Open the
result and look at the widest table and the busiest page before sending it anywhere.
