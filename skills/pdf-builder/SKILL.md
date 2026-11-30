---
name: PDF Builder
description: Create magazine-grade PDF documents with HTML/CSS paged media and WeasyPrint — reports, whitepapers, proposals, guides, handbooks, one-pagers and editorial pieces. Covers art direction, 12-column grids, typography, covers, cover images, running heads, folios, tables, images, PDF bookmarks and print preflight, with five complete design directions to start from. Use whenever someone asks for a PDF, a document to print or email, a report or proposal design, or wants content turned into a polished document. Not for slide decks (use presentation-builder).
---

# PDF builder

A PDF is read once, by someone who was not in the conversation. Two things decide
whether it works: **structure** — does the reader get what they came for — and
**art direction** — does the page feel made on purpose. This skill handles both
with HTML/CSS paged media and WeasyPrint.

The old low-level canvas approach is still here for quick drafts
(`scripts/make_pdf_reportlab.py`), but it is not the main path. Real editorial
layout needs a page model, not a flowable list.

## Quickstart

```bash
python3 -m venv .venv
.venv/bin/pip install -r scripts/requirements.txt

# A designed document from Markdown
.venv/bin/python scripts/make_pdf.py report.md -o report.pdf --style editorial

# A different art direction, same Markdown
.venv/bin/python scripts/make_pdf.py report.md -o report-swiss.pdf --style swiss

# Build the five example documents
.venv/bin/python examples/build.py
```

`--style` chooses one of four art directions: `swiss`, `editorial`, `book`,
`poster`. Frontmatter can set `style`, `accent`, `toc`, `cover-image`,
`cover-text` and the usual title/author fields. A cover is **opt-in**: use
`--cover`, `cover: true`, or a supplied `cover-image`; otherwise the document
starts with a masthead and page 1 like the short examples.

Start with an **example**, not a blank page. The five PDFs in `examples/` are
five different documents — a report, a feature, an A5 monograph, a landscape
manifesto and a technical whitepaper. Open them before designing anything new.

## Why HTML/CSS

The tooling was chosen by asking what each engine is actually good at.

| Engine | Strength | Weakness for editorial work |
| --- | --- | --- |
| **WeasyPrint** | CSS paged media: page boxes, margin boxes, running heads, `string-set`, `target-counter`, named pages, bookmarks, columns, grids, footnotes, embedded fonts | No JavaScript; some advanced CSS is partial; multi-column edge cases |
| Chromium print-to-pdf | Best CSS support (grid, flex, filters, fonts), fast | No page margin boxes, running heads, `string-set`, `target-counter`, or bookmarks; needs manual pagination |
| PrinceXML | The most complete paged-media engine; tagged PDF, PDF/UA, PDF/A | Commercial licence |
| Paged.js | Paged-media polyfill in the browser | More moving parts; browser + JS + print pipeline |
| LaTeX | Unmatched long-form typography, footnotes, references | Magazine layouts become TikZ and manual boxes; slower art direction |
| ReportLab | Precise low-level drawing; easy Python API | You draw every page; no real text flow or editorial grid |
| InDesign / Scribus | Best visual control | Manual, not agent-automatable |

**WeasyPrint is the primary engine.** Chromium is useful as a visual preview and
for CSS features WeasyPrint lacks. Keep the PDF pipeline deterministic: HTML +
CSS + fonts, no browser JavaScript.

## The five directions

`examples/` contains five different documents. They are not colour swaps; each has
its own subject, format, grid, page count and printing decision.

| File | Document | Format | Pages | The move |
| --- | --- | --- | --- | --- |
| `01-long-view` | Annual report | A4 | 6 | Charcoal/copper cover; 12-column grid; margin stats |
| `02-concrete-spring` | Architecture monograph | A5 | 8 | Duotone cover; inset plates; side notes; colophon |
| `03-night-shift` | Magazine feature | A4 | 4 | No cover; masthead; two-column justified essay |
| `04-surface` | Product report | A4 landscape | 4 | No cover; masthead; three-column pages; data |
| `05-salt-smoke` | Recipe book | 210 mm square | 6 | Warm cover; two-column essay; recipe grids |

Read `examples/README.md` for the design rationale and printing notes.

## Workflow

### 1. Intake

Ask, or decide explicitly:

- Who reads it, and what must they be able to do afterwards?
- Printed, on screen, or both? A4 or Letter?
- Is it a decision document, a reference, a story, or a sales piece?
- What is the page budget? A 5-page study is not a 30-page handbook.
- Is there a cover image, a brand accent, a required typeface?
- Does it need a contents page, bookmarks, a confidentiality line, a colophon?

If the answer is "make it look professional", the rest of this file is the brief.

### 2. Choose an archetype

| Archetype | Length | Front matter | Page rhythm |
| --- | --- | --- | --- |
| One-pager | 1 | Compact title block | One argument, no breaks |
| Brief / memo | 2–4 | Compact title block | Sections flow |
| Report / whitepaper | 5–20 | Cover, contents, summary | Section per page; running heads |
| Proposal | 6–20 | Cover, contents, executive summary | Problem → solution → evidence → plan |
| Handbook / guide | 20+ | Cover, contents, bookmarks | Chapters, numbered sections, appendix |
| Editorial / essay | 4–12 | Cover, no contents | Fewer headings, more white |
| Policy / procedure | 5–30 | Cover, contents, version block | Numbered clauses, revision history |

### 3. Write the outline

Write the headings only. A good outline answers: What is the first sentence the
reader needs? Which three to five sections carry the argument? Where does the
evidence go? What is the last thing they should read?

Three heading levels are enough. If the outline needs more, it is probably two
documents. Restructure before rendering; restructuring an outline is free.

### 4. Write the content

Use the supported Markdown subset. One idea per paragraph, one claim per heading,
conclusion before evidence. Put the interesting sentence first.

### 5. Art-direct the page

Choose one direction and make one decisive move:

- A huge title and a lot of white (Swiss).
- A two-column spread with a full-width quote (Editorial).
- A narrow column with marginal notes (Book).
- One cover image or accent field, used once.

Do not combine all five. A document needs one signature, not a sample book.

### 6. Render and inspect

```bash
.venv/bin/python scripts/make_pdf.py report.md -o report.pdf --style editorial
pdftoppm -png -r 80 report.pdf page
.venv/bin/python scripts/inspect_pdf.py report.pdf
```

Look at every page. Check the first page, the widest table, the busiest figure,
the last page, and any page where a heading falls near the bottom. A PDF that has
not been looked at is a draft.

### 7. Deliver the source and the PDF

Send the HTML/CSS or Markdown source with the PDF. The source is the editable
original; the PDF is the reading copy. Name the file after the document.

## Two modes: exploration and production

Be creative while learning. Be concise when producing.

- **Exploration:** several directions, unusual formats, duotone images, bold
  covers. Keep it in `examples/` or a separate study. Timebox it. Compare, then
  choose.
- **Production:** one direction, one accent, one typeface. Remove the experiment
  that did not earn its place. Interior pages stay white; only the cover may carry
  an image background. No full-colour interiors. No decorative geometry that is
  not doing a job.

The five examples are exploration artifacts, not a house style. Use them to make a
decision, then reduce the chosen direction to the smallest version that still
feels designed. Three of the five use a separate title page; two start with a
masthead and a content page. That is the intended ratio: a cover is an exception,
not a default.

## The Zen of print

Print design is subtraction. The page is finite; every element competes with every
other element. The professional move is almost always to remove something.

1. **One idea per page.** If a page has two centres, it has none.
2. **White space is a material.** When a page feels cramped, add space before
   adding a rule, a box or a colour.
3. **One accent, under five percent.** The accent is a signal, not a surface.
4. **One typeface, three weights.** Hierarchy comes from size, weight and space.
5. **One dominant element.** A title, an image, a number, a quote. Everything else
   supports it.
6. **Rhythm, not uniformity.** Alternate a busy opener with a calm reading page.
   A report that is equally dense on every page has no pacing.
7. **Hairlines, not boxes.** A 0.4 pt rule does the work of a border without
   closing the page.
8. **Small caps, folios, captions.** The quiet details are what make a page feel
   professionally set. They should be almost invisible until you look for them.
9. **No decoration without a job.** No drop shadows, gradients, glows, icons in
   headings, or a second accent.
10. **Respect the reader's time.** The first page should say what this is, who it
    is for, and where to begin.

## Typography

| Setting | Default | Why |
| --- | --- | --- |
| Family | Source Sans 3 | Humanist sans in the spirit of Frutiger; open apertures, large x-height, real italics, OFL |
| Body | 9.4–10.3 pt / 1.5–1.68 | Magazine body is slightly smaller and denser than a report; leading keeps it readable |
| Measure | 45–75 characters | 66 is the classic ideal; 70–85 is acceptable on A4 |
| Display | 30–126 pt, tight leading, negative tracking | One strong title; no display face needed |
| Captions / folios | 6.8–8 pt, uppercase, tracked | Quiet furniture, not a second headline |
| Alignment | Left, ragged right | Justified text creates rivers at this measure |
| Weights | Regular, semibold, bold | No light weights at body size |

The type scale lives in the CSS variables in each direction. Source Sans 3 is
bundled; `examples/base.css` loads it with `@font-face`.

For Frutiger alternatives and detail rules, read `references/typography.md`.

## Grid and layout

- **12 columns, asymmetric use.** A common editorial grid is 12 columns with a
  3–4 mm gutter. Body copy spans 7–8 columns; notes, stats or a pull quote take
  3–4. Do not centre every block.
- **Margins:** 20–24 mm for magazine pages, 30–34 mm for books. Wider margins read
  as more considered, not less content.
- **One axis.** Headings, body, tables and captions share a left edge. Centred
  elements are the exception.
- **Vertical rhythm.** Body leading is the base unit. Paragraph space is about
  0.5–0.7 line; section heads 2–3 lines; a new chapter gets a page.
- **Interior pages are white.** Only the title page may carry an image or colour
  background. Inside, images are inset on white and colour stays in small signals.
  This is a print-cost decision, not a taste decision.
- **Tables:** horizontal rules only, numeric columns right-aligned, header aligned
  with its data, explicit widths. Never equal-width all columns.
- **Images:** 300 dpi at final size; inset within the text block, never full-bleed
  on an interior page. Caption the takeaway.

Read `references/layout.md` and `references/editorial.md`.

## Covers

A cover is a promise, not a poster. **Do not add one by default.** A short
document starts with a masthead and its first content page. Use a separate cover
when the document is long or formal, or when a cover image/background has been
supplied or requested. Three of the five examples have covers; two do not.

If a cover image is supplied, analyse it before designing:

1. **Crop.** Run `scripts/cover_probe.py image.jpg --page a4 --focus bottom-left`.
   It writes a 3x3 luminance proof. Choose the crop that keeps the subject and
   leaves a quiet area for type.
2. **Place the text in the quiet zone.** Prefer a flat field (paper, accent,
   shadowed sheet) over busy detail.
3. **Choose the type colour from luminance, not taste.** Light type on a dark
   zone, dark type on a light zone. If the zone is mid-tone, add a flat panel or
   a quiet scrim; do not use colour as a fix.
4. **Use colour sparingly.** The image supplies the colour; the type is usually
   white or ink, with one accent for the label or rule.
5. **Check in greyscale and at thumbnail size.** If the title disappears, the
   crop or the contrast is wrong.

The cover pattern language — duotone images in angled containers, layered sheets,
dark grey plus one accent, 30/45/60° angles — is in `references/covers.md`.

- **Typographic cover:** huge title, small label, one rule or colour block. White
  paper. This is the default for professional reports.
- **Image cover:** one strong duotone image in an angled container, title in a
  flat field; white or black type chosen by contrast. Use the pattern language in
  `references/covers.md`.
- **Colour cover:** one accent field, white type, layered paper shadow. A cover
  may carry ink; the interior may not.
- **No decorative vector art.** A contour pattern, a gradient mesh or a stock
  icon set reads as a template. Use a photograph, a colour field, or type.

The five example covers show the range: copper annual report, duotone architecture
monograph, magenta feature, blue landscape report, warm square recipe book. Read
`references/covers.md` for the geometry, duotone and title-colour rules.

## Tables and data

- Header aligned with the data; numeric columns right-aligned, text left.
- **Bold the identifying column** — the names, labels or categories a reader
  scans down. Numbers and prose stay regular.
- **Never give every column an equal width.** Size columns from their content,
  give each one at least the room its longest word needs so it does not break,
  and hand whatever is left to the prose column (usually the widest text, often
  the last). `colgroup` with explicit widths beats `width: 100%` on one cell,
  which squeezes the rest to their minimum.
- A header rule and light row rules; no vertical lines.
- Numbers in a tight column, close to their labels. If a right-aligned number
  leaves a gap after a left-aligned label, narrow the numeric column or make it
  the last column.
- Caption above the table, with the takeaway.
- Keep a table on one page while it fits. If it must break, the header has to
  repeat; Vivliostyle does not repeat `<thead>` itself, so a broken table loses
  its labels — set `break-inside: avoid` and let it move.
- Do not shrink below 8 pt. Split a wide table.

## Images

- 300 dpi at the placed size; PNG for diagrams, JPEG for photographs.
- Full-bleed images: 210 × 297 mm, crop with intent, keep text out of busy areas.
- Caption with the reading, not the label.
- One image per idea. If a page needs two, one is probably decoration.
- Keep the palette to the accent plus neutrals; duotone or black-and-white unifies
  mixed photography.

## Markdown input

| Markdown | Renders as |
| --- | --- |
| `#`–`###` | Chapter, section, subsection |
| Paragraphs | Body text; first after H1 is a drop cap in editorial |
| `- item`, `1. item` | Lists |
| `**bold**`, `*italic*`, `` `code` `` | Inline styles |
| `[text](url)` | Accent link |
| ` ```lang ` | Code block |
| `> quote` | Pull quote |
| `\| a \| b \|` | Table; `---:` right-aligns a column |
| `![alt](path)` | Figure plus caption |
| `---` | Not supported as a rule; use a directive |

### Directives

```markdown
::: stats
66 | characters per line
1.6 | body leading
1 | accent per page
:::

::: note
**A note on tables.** Keep numbers close to their labels.
:::

::: statement
A page earns attention by making the next thing obvious.
:::

::: specimen
Aa
Source Sans 3
One family, three weights, and a measure that stops before it becomes tiring.
:::

::: swatches
#6B2F3A | Burgundy | Primary
#FBF8F2 | Paper | Surface
:::

::: bars
Soil organic matter | 78 | +0.9 pts
Water retained | 64 | +21%
:::
```

Directives are for emphasis and evidence. One or two per document is usually
enough.

## Working with the reference templates

`examples/build.py` renders each folder's `document.html` + `style.css` with the
shared `examples/base.css`. The markup is deliberately semantic:

```html
<section class="cover">…</section>
<section class="chapter">
  <header class="chapter-head"><p class="kicker">…</p><h1>…</h1></header>
  <div class="chapter-body">
    <div class="prose">…</div>
    <aside class="margin">…</aside>
  </div>
</section>
```

- Copy the example closest to the document, then replace the content.
- Keep the `.cover`, `.chapter`, `.prose`, `.margin` structure; the CSS depends on
  it.
- Change the tokens at the top of `style.css`: `--paper`, `--ink`, `--accent`,
  `--body`, `--leading`, `--h1`, `--mx`, `--my`.
- Change `@page { size: … }` and `.cover { width/height }` together when changing
  format (A5, landscape).
- Keep every interior page white. Only the cover may carry an image or accent field.

## Preflight

1. Read the outline; does the document answer the reader's question and end with
   a next step?
2. Open the PDF at 100%. Check page 1, the widest table, every figure, the last
   page.
3. Run `scripts/inspect_pdf.py`. Confirm embedded fonts, metadata, bookmarks, no
   blank pages.
4. Check cover text contrast on an image; test in greyscale.
5. Check the page count and folios. Cover unnumbered.
6. Check images at 300 dpi at placed size.
7. Print one page in greyscale. If hierarchy collapses, colour is doing too much.
8. Deliver source + PDF.

## Limitations

- **WeasyPrint is not a browser.** Some CSS is partial; test grid, columns and
  named pages. Multi-column blocks can loop with very short content; set
  `column-fill: auto`.
- **No JavaScript.** The pipeline is deterministic HTML/CSS.
- **No tagged PDF by default.** WeasyPrint can produce PDF/UA with the right
  variant and semantic HTML; verify with a checker. ReportLab output is untagged.
- **The Markdown renderer is a flow.** It applies the chosen direction, but for
a magazine spread with a bespoke grid, start from a reference template and
write page-level HTML.
- **No PDF/A by default.** Export a PDF/A copy from the source if the document is
  a record.
- **The renderer does not judge the document.** It guarantees a valid, well-spaced
  PDF, not a good one. Read it.

## Files

| File | Purpose |
| --- | --- |
| `scripts/make_pdf.py` | Markdown → HTML/CSS → PDF via WeasyPrint |
| `scripts/inspect_pdf.py` | Fonts, metadata, bookmarks, blank-page smoke test |
| `scripts/cover_probe.py` | Crop/luminance proof for a cover image |
| `scripts/check_palette.py` | Fail on any colour outside the palette |
| `scripts/make_pdf_reportlab.py` | Legacy ReportLab flow renderer for quick drafts |
| `examples/build.py` | Builds all five example documents |
| `examples/base.css` | Page model, running heads, folios, typography, tables |
| `examples/make_covers.py` | Duotone cover paintings from `assets/source/` |
| `assets/styles/` | Generic Markdown directions for `scripts/make_pdf.py` |
| `examples/01-long-view/` … `05-salt-smoke/` | HTML, CSS, PDF and contact sheet per example |
| `examples/README.md` | What each example demonstrates, and print notes |
| `assets/fonts/` | Source Sans 3 and Source Code Pro (OFL) |
| `references/editorial.md` | Magazine art direction: Monocle, Kinfolk, MIT Tech Review, Wired, coffee-table books |
| `references/covers.md` | Cover pattern language from the supplied cover references |
| `references/color-palette.css` | The only colour palette. Every document uses these tokens. |
| `references/structure.md` | Archetypes, page budgets, front matter, writing |
| `references/typography.md` | Frutiger alternatives, scale, measure, details |
| `references/layout.md` | Page geometry, grid, covers, tables, figures |
| `references/production.md` | Fonts, images, metadata, accessibility, preflight |

## Sources

- Monocle: rigid multi-column Swiss grid, dense information, warm paper, cover
  lines as part of the identity.
- Kinfolk: modular grid, extreme white space, hairline rules, small-caps furniture,
  limited palette.
- MIT Technology Review (Pentagram): 12-column flexible grid; sidebars,
  infographics and pull quotes; busy openers and calm reading pages.
- Wired: condensed display type, colour blocks, serif body, strong section
  openers.
- Coffee-table books: large images, minimal text, generous margins, captions as
  the reading layer.
- WeasyPrint documentation: paged media, margin boxes, `string-set`,
  `target-counter`, bookmarks; Prince documentation for the capabilities the
  commercial engine adds.
