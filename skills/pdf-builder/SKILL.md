---
name: PDF Builder
description: Create magazine-grade PDF documents with HTML/CSS paged media and Vivliostyle — reports, whitepapers, proposals, guides, handbooks, one-pagers and editorial pieces. Ships a Fira-based design system with three themes, a specimen, running heads, folios, footnotes, tables, callouts, covers, PDF bookmarks and print preflight. Use whenever someone asks for a PDF, a document to print or email, a report or proposal design, or wants content turned into a polished document. Not for slide decks (use presentation-builder).
---

# PDF builder

A PDF is read once, by someone who was not in the conversation. Two things decide
whether it works: **structure** — does the reader get what they came for — and
**art direction** — does the page feel made on purpose.

This skill is a design system plus a renderer. The system carries the editorial
decisions: page geometry, a type scale, three themes, components, and one colour
palette. The renderer is **Vivliostyle** on Chromium, so what you write is
ordinary HTML and CSS Paged Media, and what comes out is a tagged PDF with real
page boxes, running heads and bookmarks.

## Quickstart

```bash
cd skills/pdf-builder
pip install -r scripts/requirements.txt  # pypdf + pillow, for inspection only
# No install step: the CLI comes through npx on first build, pinned to 11.6.0.

node scripts/render.mjs report.md --theme editorial --toc
python3 scripts/inspect_pdf.py report.pdf --palette
python3 scripts/preview.py report.pdf --grey      # page PNGs + contact sheet
```

The first build fetches the Fira pack (about 3.7 MB, checksum-verified) and a
Chromium; both are cached afterwards. There is no install step and no lockfile:
the CLI comes through `npx`, pinned to 11.6.0. Behind a private registry set
`NPM_CONFIG_REGISTRY=https://registry.npmjs.org/`; for offline work install it
once with `npm i -g @vivliostyle/cli@11.6.0`. `--offline` then refuses to
download anything.

Themes: `swiss` (default, petrol), `editorial` (red, warm margins), `technical`
(teal, denser). The first build downloads a Chromium; afterwards it runs offline.
`--browser /path/to/chrome` reuses a system browser instead.

Look at the **specimen** before designing anything:

```bash
node scripts/specimen.mjs            # every theme → out/pdf-builder/
node scripts/specimen.mjs --themes swiss
```

For a report, start from the template rather than a blank page:

```bash
node scripts/build-html.mjs templates/report/template.html --theme editorial
```

Four templates ship: `report` (cover, contents, summary, evidence,
recommendation), `guide` (numbered steps, checklists, margin notes),
`cheatsheet` (one dense page, six key blocks in three columns) and
`documentation` (flowing sections, code blocks, API tables). Copy the closest
one, cut what you do not need, and change the words.

The specimen is the only finished document in the repository; build it first to
see what the system produces.

## Why HTML/CSS, and why Vivliostyle

| Engine | Strength | Weakness for editorial work |
| --- | --- | --- |
| **Vivliostyle** | Chromium's CSS plus real paged media: page boxes, margin boxes, `string-set`, `target-counter`, named pages, `float: footnote`, `initial-letter`, page floats, crop marks, CSS bookmarks, tagged PDF | Node + a managed Chromium; `<thead>` is not repeated across a broken table; text inside inline SVG embeds as Type 3 |
| Chromium print-to-pdf | Best CSS support, fast | No page margin boxes, running heads, `target-counter` or bookmarks |
| PrinceXML | The most complete paged-media engine, PDF/UA, PDF/A | Commercial licence |
| Paged.js | Paged-media polyfill in the browser | More moving parts; slower |
| LaTeX / Typst | Unmatched long-form typography | Magazine layouts become manual boxes |
| ReportLab | Precise low-level drawing | You draw every page; no text flow |

Vivliostyle gives the browser's layout and the paged-media vocabulary in one
pipeline. Keep it deterministic: HTML + CSS + resolved fonts, no JavaScript.

## The design system

```
design-system/
├── base.css                  page model, type, layout, components, tokens
├── specimen.html             every component once — the visual contract
└── themes/<name>/
    ├── theme.css             token overrides only
    └── theme.json            name, version, status, paper, fonts
```

- **Tokens, not rules.** Themes change `--accent`, `--body`, `--leading`,
  `--mx`, `--my`, `--cover-*`. Structure stays in `base.css`.
- **One palette.** Every colour comes from `references/color-palette.css`
  (16 ramps, 50–900). The build prepends it and **fails** on any hex outside it,
  including a `--accent` override. Never invent a colour; ask first.
- **Approval.** A theme is `"status": "review"` until a human has looked at its
  specimen, then `"approved"`. Production documents use approved themes; new
  visual work happens in a new theme, not inline in a document.
- **Fonts.** No font files ship with the skill. The first build downloads Fira
  Sans and Fira Mono from a pinned, checksummed source into
  `~/.cache/pdf-builder/fonts`, then embeds subsets. `--font fira` selects a
  pack, `--font-dir DIR` uses a local family; a missing weight is synthesised,
  which can surface as a Type 3 font. Never rely on installed fonts.

## Workflow

### 1. Intake

Ask, or decide explicitly:

- Who reads it, and what must they be able to do afterwards?
- Printed, on screen, or both? A4 or Letter?
- Is it a decision document, a reference, a story, or a sales piece?
- What is the page budget? A five-page study is not a thirty-page handbook.
- Is there a cover image, a brand colour, a required typeface?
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

Headings only. A good outline answers: what is the first sentence the reader
needs, which three to five sections carry the argument, where the evidence goes,
what they read last. Three heading levels are enough; if it needs more, it is
probably two documents.

### 4. Write the content

One idea per paragraph, one claim per heading, conclusion before evidence. Put
the interesting sentence first. Markdown is fine; the renderer expands the
directives below and VFM handles tables, figures, footnotes and cross-references.

### 5. Art-direct the page

Choose a theme, then make one decisive move:

- A huge title and a lot of white (Swiss).
- A two-column opening with a drop cap (Editorial).
- A dense reference page with small caps and hairlines (Technical).
- One cover image or accent field, used once.

Do not combine all three. A document needs one signature, not a sample book.

### 6. Render and inspect

```bash
node scripts/render.mjs report.md --theme editorial --toc
python3 scripts/inspect_pdf.py report.pdf --palette
python3 scripts/preview.py report.pdf --grey
```

Open the contact sheet first, then every page. Check the first page, the widest
table, the busiest figure, the last page, and any page where a heading falls
near the bottom. A PDF that has not been looked at is a draft.

### 7. Deliver the source and the PDF

Send the Markdown or HTML with the PDF. The source is the editable original;
the PDF is the reading copy. Name the file after the document.

## Two modes: exploration and production

- **Exploration:** a new theme, unusual formats, bold covers, a specimen before
  any real document. Keep it in `design-system/themes/` and timebox it.
- **Production:** one approved theme, one accent, one typeface. Remove the
  experiment that did not earn its place.

Interior pages stay white; only the cover may carry an image or a colour field.
No decorative geometry that is not doing a job.

## The Zen of print

Print design is subtraction. The page is finite; every element competes with
every other element. The professional move is almost always to remove something.

1. **One idea per page.** If a page has two centres, it has none.
2. **White space is a material.** When a page feels cramped, add space before
   adding a rule, a box or a colour.
3. **One accent, under five percent.** The accent is a signal, not a surface.
4. **One typeface, four weights.** Hierarchy comes from size, weight and space.
5. **One dominant element.** A title, an image, a number, a quote.
6. **Rhythm, not uniformity.** Alternate a busy opener with a calm reading page.
7. **Hairlines, not boxes.** A 0.4 pt rule does the work of a border.
8. **Small caps, folios, captions.** The quiet details make a page feel set.
9. **No decoration without a job.** No shadows, gradients, glows or second accents.
10. **Respect the reader's time.** The first page says what this is, who it is
    for, and where to begin.

## Typography

| Setting | Default | Why |
| --- | --- | --- |
| Family | Fira Sans | Humanist sans, large x-height, real italics, OFL; wider than the usual report face |
| Body | 9.6–10 pt / 1.48–1.55 | Magazine body is slightly smaller and denser than a report |
| Measure | 60–70 characters | Fira runs wide; 66 is the working target |
| Display | 28–34 pt, tight leading, negative tracking | One strong title; no display face needed |
| Headings | weight 500, h1 in `accent-800`, h2/h3 in `accent-700` | Colour carries hierarchy without a heavier cut |
| Labels / folios | 6.8–8 pt, uppercase, tracked | Quiet furniture, not a second headline |
| Alignment | Left, ragged right | Justified text creates rivers at this measure |

Fira Sans has no true small caps: use uppercase with 0.08–0.14 em tracking, never
`font-variant-caps`, which synthesises a smaller capital and looks wrong at 8 pt.
For detail rules read `references/typography.md`.

## Page furniture and grid

- **Running head** names the document on the left, the chapter on the right, and
  pads by two body line heights so the head never crowds the text. It is
  suppressed on the first page, where the masthead or cover speaks.
- **Folio** at the outer bottom corner; the cover is unnumbered.
- **Margins:** 20–24 mm for magazine pages, 30–34 mm for books. `--my` is the top
  margin and is deliberately larger than the sides to hold the head.
- **12 columns, asymmetric use.** Body copy spans 7–8 columns; notes, stats or a
  pull quote take 3–4. Do not centre every block.
- **Vertical rhythm.** Body leading is the base unit. Paragraph space is
  0.5–0.7 line; section heads 2–3 lines; a new chapter gets a page.
- **Marginal notes** use the `.chapter-body` grid (prose + 38 mm column), not
  `float`, which does not intrude into following blocks across page fragments.
- **Interior pages are white.** Only the title page may carry an image or colour.
- **Grid does not fragment.** CSS Grid works inside a page; it will not flow
  across one. Long text stays in columns.

Read `references/layout.md` and `references/editorial.md`.

## Covers

A cover is a promise, not a poster. **Do not add one by default.** A short
document starts with a masthead and its first content page. Use a separate cover
when the document is long or formal, or when an image has been supplied.

If a cover image is supplied, analyse it before designing:

1. **Crop.** `python3 scripts/cover_probe.py image.jpg --page a4` writes a 3×3
   luminance proof. Choose the crop that keeps the subject and leaves a quiet
   area for type.
2. **Place the text in the quiet zone.** A flat field beats busy detail.
3. **Choose the type colour from luminance, not taste.** Light on dark, dark on
   light. If the zone is mid-tone, add a flat panel, not a colour fix.
4. **Use colour sparingly.** The image supplies the colour.
5. **Check in greyscale and at thumbnail size.** If the title disappears, the
   crop or the contrast is wrong.

- **Typographic cover:** huge title, small label, one rule. Default for reports.
- **Image cover:** one image, title in a flat field, a scrim if the image is busy.
- **Colour cover:** one accent field, white type.

The pattern language — duotone, angled containers, layered sheets — is in
`references/covers.md`.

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
- Numbers in a tight column, close to their labels. Narrow the numeric column
  rather than leaving a gap after a left-aligned label.
- Caption above the table, with the takeaway.
- Keep a table on one page while it fits. If it must break, the header has to
  repeat; Vivliostyle does not repeat `<thead>` itself, so a broken table loses
  its labels — set `break-inside: avoid` and let it move.
- Do not shrink below 8 pt. Split a wide table.

## Callouts

Four kinds, each one hue taken as two steps of its own palette ramp: the 600
shade for the rule and label, the 50 shade for the ground.

| Kind | Hue | Use for |
| --- | --- | --- |
| `note` | blue | Background that qualifies the argument |
| `tip` | green | A shortcut the reader can use now |
| `warning` | orange | Something that costs time or money |
| `takeaway` | warm gray | The one sentence to remember |

The label names the kind; rule weight (1.2 / 1.6 / 2.4 / 1.6 pt) carries urgency.
No icons, no second colour, no coloured box without a label. One or two callouts
per document is usually enough.

## Images

- 300 dpi at the placed size; PNG for diagrams, JPEG for photographs.
- Full-bleed images: 210 × 297 mm, crop with intent, keep text out of busy areas.
- Caption with the reading, not the label.
- One image per idea. If a page needs two, one is probably decoration.
- Charts with labels are built in **HTML**, not SVG: Chromium embeds text inside
  inline SVG as Type 3. SVG is for shapes without text.
- Keep the palette to the accent plus neutrals; duotone or black-and-white
  unifies mixed photography.

## Markdown input

`render.mjs` reads VFM (Vivliostyle Flavored Markdown): headings, lists, tables,
fenced code, footnotes, figure captions, cross-references, raw HTML and math.

| Frontmatter | Effect |
| --- | --- |
| `title`, `author`, `subtitle` / `kicker`, `date` | Masthead or cover text and PDF metadata |
| `theme` | `swiss`, `editorial`, `technical` (default `swiss`) |
| `accent` | A palette hex; anything else fails the build |
| `paper` | `A4`, `A5`, `Letter`, or `210mm,297mm` |
| `toc` | Contents page with live page numbers |
| `cover` | Separate cover page instead of a masthead |
| `bleed` | Crop marks and a 3 mm bleed |

Directives (VFM has no containers, so `render.mjs` expands these):

```markdown
::: note
Background information.
:::

::: takeaway
The one sentence to remember.
:::

::: stats
66 | characters per line
1.55 | body leading
:::

::: bars
Body text | 82 | 10.0 pt
Captions | 68 | 8.2 pt
:::

::: swatches
#295073 | Accent | Signal
#ddeefa | Tint | Ground
:::
```

Also available: `tip`, `warning`, `danger`, `info`, `statement`, `specimen`.

## HTML when the flow is not enough

The Markdown path applies a theme to a flow. For a magazine spread with a
bespoke grid, write page-level HTML and link the design system directly — that
is what `design-system/specimen.html` does:

```html
<link rel="stylesheet" href="base.css">
<link rel="stylesheet" href="themes/editorial/theme.css">

<section class="cover">…</section>
<section class="chapter">
  <p class="kicker">01 — Type</p>
  <h1>…</h1>
  <div class="chapter-body">
    <div class="prose">…</div>
    <aside class="margin">…</aside>
  </div>
</section>
```

Then `node scripts/build-html.mjs page.html --theme editorial`, or copy
`templates/report/` and edit it. Change the composition, not the type scale.

## Preflight

1. Read the outline; does it answer the reader's question and end with a next step?
2. Open the contact sheet, then every page at 100%. Page 1, the widest table,
   every figure, the last page.
3. `inspect_pdf.py --palette` — fonts embedded, no Type 3, page size, tagging,
   bookmarks, blank pages, and every rendered colour in the palette.
4. Check cover text contrast on an image; test in greyscale.
5. Check the page count and folios. Cover unnumbered.
6. Check images at 300 dpi at placed size.
7. Print one page in greyscale. If hierarchy collapses, colour is doing too much.
8. Deliver source + PDF.

## Limitations

- **Node and a browser.** The CLI pins its own Chromium; the first build needs
  network. `--executable-browser` reuses a system browser.
- **No JavaScript** in the pipeline. Deterministic HTML/CSS only.
- **`<thead>` does not repeat** when Vivliostyle breaks a table. Keep tables
  whole; if one must break, the labels are lost.
- **Inline SVG text becomes Type 3** in the PDF. Use HTML for labelled charts,
  SVG for shapes.
- **No PDF/A or PDF/X by default.** Print-ready output needs an ICC workflow and
  a preflight the print provider specifies.
- **The renderer does not judge the document.** It guarantees a valid,
  well-spaced PDF, not a good one. Read it.

## Files

| File | Purpose |
| --- | --- |
| `design-system/base.css` | Page model, type scale, layout, components, tokens |
| `design-system/specimen.html` | Every component once; the visual contract |
| `design-system/themes/*` | Token overrides + `theme.json` per theme |
| `scripts/render.mjs` | Markdown → directives → Vivliostyle → PDF |
| `scripts/build-html.mjs` | Page-level HTML template → PDF |
| `templates/` | `report`, `guide`, `cheatsheet`, `documentation` |
| `scripts/specimen.mjs` | Builds the specimen for one or all themes |
| `scripts/inspect_pdf.py` | Fonts, boxes, tagging, bookmarks, colours (`--json`, `--palette`) |
| `scripts/preview.py` | Page PNGs + colour and greyscale contact sheets |
| `scripts/cover_probe.py` | Crop and luminance proof for a cover image |
| `scripts/check_palette.py` | Repo-wide palette audit |
| `scripts/palette.mjs` | Palette contract enforced at build time |
| `scripts/fonts.mjs` | Resolves, downloads and checksums the font pack |
| `references/color-palette.css` | The only source of colour |
| `references/editorial.md` | Magazine art direction |
| `references/layout.md` | Page geometry, grid, tables, figures |
| `references/covers.md` | Cover pattern language |
| `references/typography.md` | Fira in detail: scale, measure, details |
| `references/structure.md` | Archetypes, page budgets, front matter |
| `references/production.md` | Fonts, images, metadata, accessibility, preflight |

## Sources

- Monocle: rigid multi-column grid, dense information, cover lines.
- Kinfolk: modular grid, white space, hairlines, limited palette.
- MIT Technology Review (Pentagram): flexible grid, sidebars, pull quotes.
- Wired: condensed display type, colour blocks, strong openers.
- Coffee-table books: large images, captions as the reading layer.
- Vivliostyle documentation: paged media, running elements, footnotes,
  `target-counter`, bookmarks; VFM for the Markdown dialect.
