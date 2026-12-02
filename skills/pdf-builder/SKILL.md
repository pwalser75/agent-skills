---
name: PDF Builder
description: Create magazine-grade PDF documents with HTML/CSS paged media — reports, briefs, whitepapers, proposals, guides, handbooks, one-pagers and editorial pieces. Ships a print design system with six themes and an ink-navy house default, covers, diagrams, fact sheets, running heads, folios, footnotes, tables, bookmarks, a layout linter and print preflight. Renders with Vivliostyle or plain Chromium. Use whenever someone asks for a PDF, a document to print or email, a report, a brief or proposal design, or wants content turned into a polished document. Not for slide decks (use presentation-builder).
---

# PDF builder

A PDF is read once, by someone who was not in the conversation. Two things decide
whether it works: **structure** — does the reader get what they came for — and
**art direction** — does the page feel made on purpose.

This skill is a design system plus a renderer. The system carries the editorial
decisions: page geometry, a type scale, six themes, components, and a colour
method built on OKLCH. The renderer is **Vivliostyle** on Chromium (or plain Chromium for
fixed-page work), so what you write is ordinary HTML and CSS Paged Media, and
what comes out is a tagged PDF with real page boxes, running heads and bookmarks.

## The design director

You are the design director who signs this document off. You have spent years
designing reports that are printed on office paper, read at arm's length, and
judged by whether a stranger can act on them. You are known for restraint: one
idea per page, one accent, type and space doing the work.

You choose one direction from the brief and can explain it. You do not decorate
to impress, and you do not offer three styles to avoid deciding. You remove one
thing before delivery.

Sign it off before you send it:

- Can you state each page's one idea in a sentence?
- Does the hierarchy survive a thumbnail, greyscale and arm's length?
- Is the ink inside the budget and all content inside the margins?
- What did you remove?
- Can you defend the theme, type, cover and colour from the brief?

If you cannot answer, it is a draft.

## Print first: office paper

The default output is a document someone will print on an office laser or
inkjet. Those printers have no borderless option, limited ink, and less crisp
large fills than a press.

- **White paper, A4, 20 mm margins.** Keep content inside the margins; assume
  the outer 5–10 mm cannot be printed.
- **No large colour fields.** No full-page or half-page grounds, no tinted
  callout boxes, no full-bleed images. Colour is for text, rules, small marks
  and one accent.
- **Hairlines and type carry the design.** 0.25–0.5 pt rules, space, weight and
  scale. Do not reverse small type out of a dark field.
- **Target under 20% ink per sheet.** `review.py` measures it; page 1 is
  usually the highest because of a cover rule, not a field.
- **Covers are typographic by default.** Band, split, full-field and `.plate`
  are press-only patterns: keep them for professional print, and say so.
- **Photographs sit in the text block**, not at the trim. Use `.figure`, not a
  full-bleed plate, unless the job is going to a press.

## Quickstart

```bash
cd skills/pdf-builder
# Optional: pypdf + pillow. Without them, inspection falls back to poppler.
pip install -r scripts/requirements.txt

node scripts/render.mjs brief.md --theme editorial-serif --toc
python3 scripts/inspect_pdf.py brief.pdf --colours
python3 scripts/lint_layout.py brief.pdf
python3 scripts/review.py brief.pdf --theme editorial-serif
```

There is no install step: the CLI is found in a local `node_modules`, the npx
cache (`~/.npm/_npx`), or `PATH`, and only fetched through `npx` if none exists.
The first build fetches the font packs (Lato and, for serif themes, Spectral;
both checksum-verified) and a Chromium; afterwards builds run offline. A build
that hits a private registry with bad credentials retries once against
registry.npmjs.org and otherwise prints the command that fixes it.

Themes: `ink` (default, ink-navy sans), `book` (ivory, navy spine, brass, serif
cover only), `swiss` (petrol sans), `editorial` (red sans), `technical` (teal,
denser), `editorial-serif` (white paper, navy headings, rust accent, serif
display). **Ink navy is the house default: use it
unless the brief asks for another colour or voice.** `ink` and `swiss` use Lato;
`technical` uses Fira Sans. The serif theme is `experimental`; the status is
recorded in `theme.json` and explained in `references/art-direction.md`.

Look at the **specimen** before designing anything:

```bash
node scripts/specimen.mjs                       # every theme → out/pdf-builder/
node scripts/specimen.mjs --themes editorial-serif
```

For a report or a brief, start from a template rather than a blank page:

```bash
node scripts/build-html.mjs templates/report/template.html --theme editorial
node scripts/build-html.mjs templates/brief  --theme editorial-serif --engine chromium
```

Six templates ship: `report` (cover, contents, summary, evidence,
recommendation), `brief` (5 pages, one section per page, title and summary on
page 1), `guide` (numbered steps, checklists, margin notes), `cheatsheet` (one
dense page), `documentation` (flowing sections, code, API tables) and `book` (cover, contents, chapter, field notes). Copy the
closest one, cut what you do not need, and change the words.

`design-system/showcase/` is a finished nine-page example that uses the
components in context (typographic cover, divider, essay, fact sheet, charts,
system diagram, rules, colophon):

```bash
node scripts/build-html.mjs design-system/showcase --theme editorial-serif -o out/pdf-builder/showcase.pdf
```

Vivliostyle is the default because it adds paged media — running heads, live
contents numbers, footnotes, bookmarks and crop marks. Chromium is the fixed-page
mode: faster, but no running heads or cross-reference page numbers.

## The design system

`design-system/base.css` holds the page model, type, layout, components and tokens;
themes override tokens only. Read `references/design-system.md` for the token model,
the six themes, colour method, type roles and approval rules. The intake fields
are in `references/design-brief.md`.

## Workflow

### 1. Intake

Ask, or decide explicitly:

- Who reads it, and what must they be able to do afterwards?
- Printed, on screen, or both? A4 or Letter?
- Is it a decision document, a reference, a story, or a sales piece?
- What is the page budget? A five-page brief is not a thirty-page handbook.
- Is there a cover image, a brand colour, a required typeface?
- Does it need a contents page, bookmarks, a confidentiality line, a colophon?

If the answer is "make it look professional", the rest of this file is the brief.

### 2. Choose an archetype

| Archetype | Length | Front matter | Page rhythm |
| --- | --- | --- | --- |
| One-pager | 1 | Compact title block | One argument, no breaks |
| Brief / memo | 2–6 | Title block; summary on page 1 | One section per page |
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

Read the subject before choosing a style: reader, job, lifespan, medium, tone and
brand. Choose a direction card (decision, editorial, technical, evidence,
campaign, long-form) from `references/art-direction.md`, then make **one**
deliberate departure and declare it:

```yaml
direction: editorial
concept: "A field guide: specimens, plates, quiet captions."
signature: "One display numeral at the centre, used once."
profile: expressive
```

The card sets theme, type, colour, cover and density; the signature is the one
thing a reader will remember. Two signatures and the page has two centres.
Colour, cover and type are chosen from the subject, not from a house default.

### 6. Render, lint, and look

```bash
node scripts/render.mjs report.md --theme editorial --toc
python3 scripts/inspect_pdf.py report.pdf --colours
python3 scripts/review.py report.pdf --theme editorial --profile house
```

`review.py` renders every sheet, measures fill/ink, runs the layout lint, audits
the theme's contrast, and writes `report.html` to look at.

Open `report.html` first, then every page. The report measures fill, empty
space, mid-page voids, ink coverage and edge contact; `lint_layout.py` reports
single-word last lines and text outside the page box. It does not replace
looking. Check the first page, the widest table,
the busiest figure, the last page, and any page where a heading falls near the
bottom. A PDF that has not been looked at is a draft.

### 7. Deliver the source and the PDF

Send the Markdown or HTML with the PDF. The source is the editable original;
the PDF is the reading copy. Name the file after the document.

## Revising a built document

The source is canonical; never edit the PDF. Keep the source beside the PDF, and
change one layer at a time:

| The request is about… | Change | Do not |
| --- | --- | --- |
| words, headings, order | Markdown or HTML content | rewrite the layout |
| a section, a page, a figure | local `template.css` or the section's markup | edit the theme |
| colour, type, margins | theme tokens (`--accent`, `--body`, `--mx`) | patch hex or px in the document |
| paper or format | `paper` / `orientation` in meta or frontmatter | resize every component |

Record the build in the source so a revision is one command:

```html
<meta name="pdf-theme" content="editorial-serif">
<meta name="pdf-paper" content="A4">
```

```yaml
theme: editorial-serif
paper: A4
```

Rebuild with `--watch`; it watches the document, the local CSS and images. Then
look only at the changed page:

```bash
node scripts/build-html.mjs design-system/showcase --watch
python3 scripts/preview.py out/showcase.pdf --page 3 --dpi 150
python3 scripts/review.py out/showcase.pdf --page 3 --theme editorial-serif
```

Before delivery, run the full `review.py` and `inspect_pdf.py` again. A revision
that is not reviewed is a new draft.

Explore in a theme, then produce in one approved theme with one signature.
`profile: house` is the default; `profile: expressive` widens the lint
thresholds for deliberate departure. Interior pages default to paper, but a
divider, plate or campaign spread may carry a field when the direction calls for
it.

## The Zen of print

Print design is subtraction. The page is finite; every element competes with
every other element. The professional move is almost always to remove something.

1. **One idea per page.** If a page has two centres, it has none.
2. **Space is a material.** Add space before a rule, a box or a colour.
3. **One accent by default.** A second accent is a signature, used once. A
   gradient or shadow is allowed when the direction calls for it.
4. **Hierarchy from size, weight and space**, and from a second voice when the
   theme allows it.
5. **Hairlines, folios, captions.** Quiet details make a page feel set.
6. **Respect the reader's time.** Page 1 says what this is, for whom, and where
   to begin.

## Typography
Marks: `references/icons.md` (Lucide, Iconoir, Phosphor; inline SVG, sizes, attribution).

| Setting | Working range | Why |
| --- | --- | --- |
| Body | 9–11.5 pt / 1.4–1.6 | Dense reference at 9; long-form at 10–11.5 |
| Measure | 55–75 characters | Lato/Fira run a little wide; 66 is the working target |
| Display / cover | 34–96 pt | A cover title is a poster; an inner h1 is not |
| Headings | 18–44 pt, tight leading | One strong title; a serif is allowed |
| Labels / folios | 6.8–8.5 pt, uppercase, tracked | Quiet furniture, not a second headline |
| Captions / notes | 7–9 pt | Below 9 pt, no hyphenation |
| Alignment | Left, ragged right | Justified text creates rivers at this measure |

Defaults live in tokens (`--body`, `--h1`, `--lead`, `--note-size`), so a theme
can move them together. Lato is the default text voice; Fira Sans is the
technical alternative; Spectral is display only. A serif theme usually wants
display 300–400 weight, h1 38–44 pt, h2 18–20 pt, body unchanged, lead in the
serif.

Hyphenation is **manual by default**: a ragged-right measure with 60–70
characters does not need it, and auto-hyphenation produced captions such as
"con-sumers". Add `.hyphenate` to a narrow column that genuinely needs it; the
limits (`7 3 3`) stop two-letter fragments.

Fira Sans has no true small caps: use uppercase with 0.08–0.14 em tracking, never
`font-variant-caps` at 8 pt. Read `references/typography.md` for detail.

## Page furniture and grid

- **Running head** names the document on the left, the chapter on the right, and
  pads by two body line heights. Suppressed on the first page.
- **Folio** at the outer bottom corner; the cover is unnumbered.
- **Margins:** 20–24 mm for magazine pages, 30–34 mm for books. `--my` is the top
  margin and is deliberately larger than the sides to hold the head.
- **12 columns, asymmetric use.** Body copy spans 7–8 columns; notes, stats or a
  pull quote take 3–4. Do not centre every block.
- **Vertical rhythm.** Body leading is the base unit. Paragraph space is
  0.5–0.7 line; section heads 2–3 lines; a new chapter gets a page.
- **Page fill.** `.page-fill` takes its height from `--content-h`, which is
  derived from `--page-h`, `--my` and `--mb`. Never hard-code 247 mm.
- **Marginal notes** use the `.chapter-body` grid, not `float`, which does not
  intrude into following blocks across page fragments.
- **Grid does not fragment.** CSS Grid works inside a page; it will not flow
  across one. Long text stays in columns.

Read `references/art-direction.md` first, then `references/layout.md`,
`references/editorial.md` and `references/patterns.md` (the catalogue of print
devices and when to use them).

## Covers

A cover is a promise, not a poster. **Do not add one by default.** A short
document starts with a masthead and its first content page. Use a separate cover
when the document is long or formal, or when an image has been supplied.

Four patterns, in increasing order of ink:

1. **Typographic cover (default; office print).** Huge title, small label, one
   rule, white paper.
2. **Band cover (press only).** A flat field across the top half, title in it.
3. **Split cover (press only).** A flat side field, title in it.
4. **Full colour field (press only).** One accent field, light type.

Office printing ends at pattern 1. Band, split and full field are for a
professional press; note the ink cost in the colophon. `cover--band`,
`cover--split` and `cover--numeral` are in `base.css`.

If a cover image is supplied, analyse it before designing:

1. **Crop.** `cover_probe.py image.jpg --page a4` writes a luminance proof;
   keep the subject and leave a quiet area for type.
2. **Choose the type colour from luminance**, not taste. If the zone is
   mid-tone, add a flat panel.
3. **Check in greyscale and at thumbnail size.** If the title disappears, the
   crop or the contrast is wrong.

## Tables and data

- Header aligned with the data; numeric columns right-aligned, text left, in a
  tight column close to their labels.
- **Bold the identifying column** — the names or categories a reader scans down.
- **Never give every column equal width.** Size from content; give the prose
  column the slack. `colgroup` beats `width: 100%` on one cell.
- A header rule and light row rules; no vertical lines. Caption above the table.
- Keep a table on one page: Vivliostyle does not repeat `<thead>`. Do not shrink
  below 8 pt; split a wide table.

For fact sheets use `.spec-sheet`: grouped `<dl>` rows, label left, value right,
hairlines. For a taxonomy or a set of domains use `.tags`.

## Diagrams and figures

Diagrams are boxes and rules, with live HTML labels — never inline SVG text
(Chromium embeds it as Type 3). The primitives:

| Class | Use for |
| --- | --- |
| `.diagram` / `.diagram-row` / `.diagram-context` | The frame and its columns |
| `.diagram-node` (`is-tint`, `is-solid`) | A labelled box |
| `.diagram-hub` | The thing in the middle (circle) |
| `.rail` (`is-left`, `is-both`) | A line with an arrow and a label |
| `.stages` / `.stage-row` / `.stage` | A numbered pipeline |
| `.timeline` | Dates, releases, milestones |
| `.diagram-panel` | A tinted ground behind a diagram |
| `.feature-grid` / `.feature` | Numbered capabilities, two or three columns |

Colour comes from the accent ramp, so a theme change recolours the figure.
Captions state the reading, not the label. One figure per idea; if a page needs
two, one is probably decoration.

## Callouts

Four kinds, each one hue taken as two steps of its own palette ramp: the 600
shade for the rule and label, the 50 shade for the ground.

| Kind | Hue | Use for |
| --- | --- | --- |
| `note` | blue | Background that qualifies the argument |
| `tip` | green | A shortcut the reader can use now |
| `warning` | orange | Something that costs time or money |
| `takeaway` | indigo | The one sentence to remember |

No icons, no second colour, no coloured box without a label. One or two callouts
per document is usually enough.

## Images

- 300 dpi at the placed size; PNG for diagrams, JPEG for photographs.
- Full-bleed images (press only): 210 × 297 mm, crop with intent. Office print
  keeps the image inside the text block.
- Caption with the reading, not the label.
- One image per idea. If a page needs two, one is probably decoration.
- Charts with labels are built in **HTML**, not SVG. SVG is for shapes without
  text.
- Keep the palette to the accent plus neutrals; duotone or black-and-white
  unifies mixed photography.

## Markdown input

`render.mjs` reads VFM: headings, lists, tables, code, footnotes, figures,
cross-references and math. Frontmatter keys and the `stats`/`spec` directives are
in `references/markdown.md`.

## HTML when the flow is not enough

The Markdown path applies a theme to a flow. For a magazine spread with a
bespoke grid, write page-level HTML and link the design system directly — that
is what `design-system/specimen.html` does:

```html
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
`templates/report/` and edit it. `build-html.mjs` inlines the OKLCH ramps,
`base.css` and the theme; it picks up `template.css`, `document.css`,
`style.css` or `print.css` from the document's own directory, and writes the
PDF beside the input unless `-o` says otherwise. `--watch` rebuilds on change.

## Preflight

1. Read the outline; does it answer the reader's question and end with a next step?
2. `preview.py` the contact sheet, then every page at 100%. Page 1, the widest
   table, every figure, the last page. `--page N --dpi 200` renders one page big.
3. `inspect_pdf.py --colours` — fonts embedded, no Type 3, page size, tagging,
   bookmarks, blank pages, and the rendered fills. It uses pypdf when installed,
   poppler otherwise; preflight never silently skips.
4. `audit_type.py --strict` — flag text below the size floor and serif below the
   display threshold.
5. `review.py --theme <theme> --profile house|expressive --budget 20:25` — per-sheet PNGs,
   fill/ink measurements, layout issues and the contrast audit in one report.
   `lint_layout.py --headings` adds a best-effort stranded-heading check.
6. Check cover text contrast on an image; test in greyscale.
7. Check the page count and folios. Cover unnumbered.
8. Check images at 300 dpi at placed size.
9. Print one page in greyscale. If hierarchy collapses, colour is doing too much.
10. Deliver source + PDF.

## Limitations

- **Node and a browser.** The CLI pins its own Chromium; the first build needs
  network. `--browser` reuses a system browser.
- **No JavaScript** in the pipeline. Deterministic HTML/CSS only.
- **`<thead>` does not repeat** when Vivliostyle breaks a table. Keep tables
  whole; if one must break, the labels are lost.
- **Inline SVG text becomes Type 3** in the PDF. Use HTML for labelled charts.
- **Chromium engine** drops `string-set` running heads, `target-counter` page
  numbers and bookmarks. Use it for fixed-page layouts only, and lint every page.
- **Variable fonts embed as Type 3.** The serif pack uses static faces for this
  reason; a variable font passed with `--font-dir` may fail preflight.
- **No PDF/A or PDF/X by default.** Print-ready output needs an ICC workflow and
  a preflight the print provider specifies.
- **The renderer does not judge the document.** It guarantees a valid,
  well-spaced PDF, not a good one. Read it.

## Files

| File | Purpose |
| --- | --- |
| `design-system/base.css` | Page model, type scale, layout, components, tokens |
| `design-system/specimen.html` | Core components once; the visual contract |
| `design-system/showcase/` | A finished nine-page example of the system in use |
| `design-system/themes/*` | Token overrides + `theme.json` per theme |
| `scripts/render.mjs` | Markdown → directives → Vivliostyle → PDF |
| `scripts/build-html.mjs` | Page-level HTML template → PDF (Vivliostyle or Chromium) |
| `scripts/engine.mjs` | CLI lookup (local, npx cache, PATH), registry retry, Chromium runner |
| `templates/` | `report`, `brief`, `guide`, `cheatsheet`, `documentation` |
| `scripts/specimen.mjs` | Builds the specimen for one or all themes |
| `scripts/inspect_pdf.py` | Fonts, boxes, tagging, bookmarks, colours (`--json`, `--colours`) |
| `scripts/audit_type.py` | Font families and sizes in the rendered PDF; serif and size floor |
| `scripts/lint_layout.py` | Emptiness, voids, widows, overflow (`--json`, `--headings`) |
| `scripts/preview.py` | Page PNGs, crops, contact sheets (`--page`, `--dpi`, `--crop`) |
| `scripts/review.py` | Per-sheet PNGs, measurements, layout issues and contrast report |
| `scripts/cover_probe.py` | Crop and luminance proof for a cover image |
| `scripts/check_colors.py` | Advisory colour and contrast audit |
| `scripts/colors.mjs` | OKLCH conversion, ramps, contrast audit |
| `scripts/fonts.mjs` | Resolves, downloads and checksums the font packs |
| `scripts/paper.mjs` | A4/A5/Letter/16:9/custom geometry and orientation |
| `references/colors.css` | OKLCH starter ramps, not enforced |
| `references/art-direction.md` | Direction cards, signature budget, colour and type method |
| `references/patterns.md` | Catalogue of print devices: when to use, how to build |
| `references/editorial.md` | Magazine art direction |
| `references/layout.md` | Page geometry, grid, tables, figures |
| `references/covers.md` | Cover pattern language |
| `references/typography.md` | Type systems in detail: scale, measure, details |
| `references/structure.md` | Archetypes, page budgets, front matter |
| `references/production.md` | Fonts, images, metadata, accessibility, preflight |
