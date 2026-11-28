---
name: PDF Builder
description: Render a Markdown document to a clean, modern, printable PDF — tutorials, guidelines, handouts, one-pagers, reports, or anything the user will read offline, print, or send to someone. Use whenever someone asks for a PDF, a printable guide, a handout, a document to email, or wants research turned into something readable. Handles typography, images and diagrams, and bundles its own renderer, so no LaTeX, LibreOffice, or headless browser is needed.
---

# PDF builder

A PDF is read once, by someone who was not in the conversation. Two things decide
whether it works: the structure (does the reader get what they came for) and the
typography (does it look like it was made on purpose). This skill handles both, and
the bundled renderer applies the typography so the result is consistent.

## Quickstart

```bash
python3 -m venv .venv
.venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/make_pdf.py guide.md -o guide.pdf --title "Doing the Thing"
```

`-` reads stdin, `--font inter` picks a different family, `--ttf /path/font.ttf` embeds
a specific file. Everything else comes from the Markdown, including a `---`
frontmatter block with `title:` and `author:`.

## Typography defaults

These are the renderer's defaults; keep them unless there is a reason not to.

| Setting | Default | Why |
| --- | --- | --- |
| Family | Lato, else Source Sans 3 / Inter / IBM Plex Sans / Fira Sans / Noto Sans / DejaVu Sans | Humanist sans in the spirit of Frutiger: open apertures, calm, legible at 10–11pt |
| Body size | 11 pt | One step above the usual 10pt; reads better on screen |
| Line spacing | 1.62 | Generous leading is most of what makes a document feel modern |
| Margins | 22 mm | White space, not rules, does the grouping |
| Titles | Same family, bold, plain | No display faces, no letter-spaced caps, no shadows |
| Colour | Ink `#1a1a1a` on white, one accent `#1f4e79` | One accent for headings and table headers; everything else neutral |
| Alignment | Left, ragged right | Justified text creates rivers at this measure |

Override with `--font`, `--font-size`, `--line-spacing`, `--margin`.

### Choosing the font

The renderer searches `assets/fonts/`, then the user font directories, for a family
matching one of: `lato`, `source-sans`, `inter`, `plex`, `fira`, `noto`, `dejavu`. With
no `--font`, it tries them in that order. If nothing matches, it warns and falls back
to Helvetica — which works, but loses most of the modern feel.

Read `assets/fonts/README.md` for install options. Prefer Lato: it is open (OFL),
humanist, has real italics, and is close to Frutiger in temperament. Source Sans 3 is
the next best choice. Do **not** use a display face for body text, and do not mix
families within a document.

## Visual rules

1. **Whitespace is the design.** When something looks cramped, add space; do not add a
   rule, a box, or a colour.
2. **One accent colour.** Use it for section headings and table headers only. A second
   accent always looks like a mistake.
3. **At most two weights per level.** Regular for body, bold for headings. Skip light
   and semibold; they read as inconsistent at this size.
4. **No decoration.** No drop shadows, gradients, underlines, or icons in headings.
5. **Keep the measure readable.** Around 70–85 characters per line; the default
   margins produce this. Never let text run edge to edge.
6. **Tables are horizontal only.** The renderer draws no vertical rules: a header band
   and light row separators are enough. Split a wide table rather than shrinking the
   type.
7. **Number your sections** if the document is longer than about six pages; it makes
   the structure visible without a table of contents.

## Diagrams and illustrations

A diagram earns its place only when it shows a **relationship** — flow, containment,
sequence, before/after — that a paragraph would have to spell out badly. A picture
that restates the text is noise.

When a diagram is warranted:

- **Generate it, don't draw it in characters.** ASCII art renders badly, wraps
  unpredictably, and is unreadable in a PDF. Use Graphviz, Mermaid (rendered to PNG),
  matplotlib, or a short script that emits an image.
- **Ship PNG, not SVG.** The renderer embeds raster images; SVG needs an extra
  dependency and font handling that will bite.
- **Design for the page width**, around 1600 px wide at 1x, so it stays sharp at
  100% and on print.
- **One idea per figure.** Split a busy diagram into two, or move detail into the
  caption.
- **Always caption it.** A figure without a caption is a mystery; the caption is where
  the takeaway goes: "Figure 2 — the retry sits outside the transaction, so a timeout
  cannot double-charge."
- **Keep the palette to the accent plus neutrals** so the figure belongs to the
  document.

In Markdown:

```markdown
![Figure 2 — the retry sits outside the transaction](assets/retry-flow.png)
```

Paths resolve relative to the Markdown file. The renderer scales the image to the
content width, caps the height, and prints the alt text as a caption.

## Input format

| Markdown | Renders as |
| --- | --- |
| `# / ## / ###` | Title, section, subsection |
| `- item`, `  - item` | Bullets, one level of nesting |
| `1. item` | Numbered step, number preserved |
| `**bold**`, `*italic*`, `` `code` `` | Inline styles |
| ` ```lang ` | Monospaced block with a label |
| `> quote` | Indented, muted block |
| `\| a \| b \|` | Table with a header band |
| `![alt](path)` | Image plus caption |
| `---` | Horizontal rule |

Not supported: footnotes, nested tables, footers per section, HTML. If a document needs
one of these, say so rather than silently dropping it.

## Writing a guide that survives being read

1. **Open with who it is for and what they will be able to do.** Not with history.
2. **State prerequisites as a checklist**, including access, versions, and time.
3. **One action per numbered step, and a way to tell it worked.** "Run X. You should
   see Y." The verification line is what turns a list of commands into a guide.
4. **Put the explanation after the step.** Readers scan for the action; they read the
   rationale only when puzzled.
5. **Handle the two or three most likely failures** in a troubleshooting section,
   phrased as the error message the reader will actually see.
6. **End with what to do next**, not with a summary of what they just read.

## Before and after rendering

- Show the outline (headings only) and get a nod. Restructuring after rendering is
  expensive; restructuring an outline is free.
- Check that every link, filename, and image path exists.
- Put the audience and the date on the title page. Undated guides are read as current
  when they are not.
- Open the result: check the first page, the widest table, and any figure for overflow.
- Report the path and the page count.

## Troubleshooting

| Symptom | Cause |
| --- | --- |
| `ModuleNotFoundError: reportlab` | Ran with system Python instead of `.venv/bin/python` |
| Text looks like Helvetica | No matching font installed; see `assets/fonts/README.md` |
| Boxes or `?` instead of characters | Font lacks the glyphs; pass `--ttf` with a Unicode font |
| `postscript outlines are not supported` | A `.otf` with CFF outlines; use a `.ttf` |
| Image missing from the PDF | Path is relative to the Markdown file, not the working directory |
| Table runs off the page | Too many columns; split it or shorten cell text |
