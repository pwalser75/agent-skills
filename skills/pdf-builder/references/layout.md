# Layout

Good layout is mostly the decision about what goes where, made once and then kept.
The reader should never have to work out which elements belong together.

## Page geometry

A4 is 210 × 297 mm. The system's default margins are 20–24 mm sides, 22–26 mm
top, 20 mm bottom. At 22 mm the live width is 166 mm; at 10 pt that is roughly
60–70 characters, which is the working range. A report at 26 mm gives 158 mm and
a calmer measure.

| Document | Side margins | Live width | Feel |
| --- | --- | --- | --- |
| One-pager | 20–22 mm | 166–170 mm | Poster-like, scannable |
| Brief / memo | 22–26 mm | 158–166 mm | Efficient, still airy |
| Report | 22–24 mm | 162–166 mm | The default |
| Editorial / essay | 24–30 mm | 150–162 mm | Calm, book-like |
| Handbook | 24–28 mm | 154–162 mm | Room for running heads |

Top margin is larger than the sides because it holds the running head. Bottom
margin holds the folio. If the document will be bound, add 5 mm to the inner
margin; single-sided PDFs use symmetrical margins.

### Page canons

The Van de Graaf canon divides the page into ninths and places the text block
slightly high and inboard. A 22–30 mm margin on A4 is close to that proportion
and easier to reason about. You do not need a canon for a report; you need
consistent margins and a text block that does not fill the page.

### One column or two?

Use one column for reports, briefs, guides and anything read linearly. A single
column gives a stable left edge and room for full-measure tables and figures.
Use two columns for notes, indexes, sidebars, and very long reference documents
where the reader scans. Multi-column body needs 45–55 characters per column,
more leading, and `column-span: all` for wide exhibits. Do not set three or more
columns of body text on A4.

The `.chapter-body` grid is the exception: prose stays single-column and a 38 mm
margin column carries notes, so the measure is untouched.

## Baseline and vertical rhythm

Set the body leading first: 10 pt × 1.55 = 15.5 pt. That is `--baseline`. Then
make every block-level vertical measure a multiple or a simple fraction of it:

| Interval | Value | Use |
| --- | --- | --- |
| 1 line | 15.5 pt | Body line |
| 0.55 line | ~8.5 pt | Paragraph space |
| 1.5–2 lines | 23–31 pt | H2 space before |
| 2–3 lines | 31–46 pt | H1 space before |
| 3–5 lines | 46–78 pt | Section opener, figure |

Subhead space-before plus space-after should sum to one increment so the
following paragraph re-locks to the grid. Align display type to the first
baseline only; do not force 40 pt headings onto a 15.5 pt grid.

Exact values matter less than consistency. If every section uses the same
intervals, unrelated pages feel like one document.

## White space and density

White space is not the leftover. It is the material that groups, separates and
paces the page.

- **Margins** frame the page and give the eye a rest.
- **Paragraph space** separates ideas without a rule.
- **Section space** is noticeably larger than paragraph space.
- **Figure space** isolates an image so it can be read as evidence.
- **Bottom space** is allowed. A page does not have to be full.

A dense page is only readable because a calm page follows it. Decide the density
ladder before laying out pages:

| Page type | Class | What it does |
| --- | --- | --- |
| Reading page | `.chapter` | Full measure, normal furniture |
| Plate | `.plate` | One image owns the page |
| Divider | `.divider` | A ground change and a number |
| One-idea | `.one-idea` | One figure or sentence, 60% air |
| End matter | `.colophon` | Small type, two columns |

Sections may switch margin width and furniture through named pages, but the
switch must be structural, not cosmetic. `.page-fill` derives its height from
`--content-h`; never hard-code 247 mm.

When a page feels wrong, add space before adding an element. A rule, a box or a
tint is usually a way of avoiding the harder decision about hierarchy.

## Hierarchy

Four principles, after Robin Williams:

- **Contrast.** If two elements are not the same, make them clearly different.
  10 pt body with 11 pt heading looks like a mistake; 10 pt with 18 pt does not.
- **Repetition.** Same heading styles, margins, captions and furniture everywhere.
- **Alignment.** Every element shares an edge with something else; the left text
  edge is the strongest axis.
- **Proximity.** Related things sit close; unrelated things are separated by space.

Hierarchy should survive a thumbnail and a greyscale print. If it collapses,
colour or weight is doing the work that size and space should do.

## Covers

A cover has one job: tell the reader what this is and make them want to open it.
It is not a summary and not a poster. The system ships four patterns:

| Pattern | Class | Ink | Use |
| --- | --- | --- | --- |
| Typographic white | `.cover` | none | Default; title, rule, paper |
| Numeral | `.cover--numeral` | low | One figure carries the page |
| Split | `.cover--split` | ~35% | Press only |
| Band | `.cover--band` | ~50% | Press only |

- **Title:** 40–96 pt depending on the pattern; two lines is fine, four is a
  warning. A serif display is allowed; weight 300–400 is enough at that size.
- **Subtitle:** one sentence, 13–16 pt, softer colour. It says what the title
  does not.
- **Label:** 7–8 pt, accent, uppercase, tracked. Names the series or document type.
- **Author / date:** anchored at the foot. An undated document is read as current
  when it is not.
- **Art:** optional. If it competes with the title, remove it.

Do not put a logo, a photograph, a quote, a subtitle, three colours and a pattern
on the same cover. One idea. For office print, the cover is white; band, split,
full-field and image covers are press-only (see `covers.md`).

## Section openers and dividers

An H1 page is a pause. Give it room:

- Start on a new page in reports and handbooks.
- Put 30–40 mm above the title, not 5 mm.
- Use a short accent rule or a large number, not both.
- Keep the first paragraph as a lead: larger, softer, one idea.
- Do not fill the rest of the page with a table just because there is space.

A `.divider` goes further: full-page ground, a 180–260 pt numeral, a short title.
Use one per part, never per chapter, and never in a document under ~24 pages.

If every section starts on a new page, the document gains rhythm. Under six
pages, let sections flow and use H2s instead.

## Marginalia

The outer margin is a live channel, not leftover space. `.chapter-body` sets a
38 mm note column with a 7 mm gutter; `.margin` carries 8.2 pt text. Notes must
stay short and sit beside the paragraph they qualify. Below 22 mm side margins
the note measure is unreadable; use footnotes instead.

## Tables

- Place the table close to the text that introduces it, with a caption above.
- Use the full text width unless the table is small.
- No vertical rules. A header rule, a light rule under each row, generous padding.
- Right-align numbers; left-align text. Detect numeric columns, do not guess per
  cell. Use tabular figures, a true minus, and the unit in the header.
- Bold the identifying column: the eye scans it, and weight does what a second
  colour would.
- Size columns from content. Each needs its longest word; the leftover goes to
  the prose column. `colgroup` beats `width: 100%` on one cell.
- Keep a table on one page. Vivliostyle does not repeat `<thead>` on its own, so
  `break-inside: avoid` and let it move.
- Do not shrink below 8 pt. Split the table or shorten the cells.

## Figures

A figure is an argument, not decoration. It earns its place when it shows a
relationship that prose would describe badly.

- **One idea per figure.** If it needs a paragraph to explain, it is two figures.
- **Label directly** where possible; avoid a legend that makes the reader look
  back and forth. Grey the context, accent the reading.
- **State the finding in the caption.** "The retry sits outside the transaction,
  so a timeout cannot double-charge", not "Retry flow".
- **Place it near the argument**, not in a gallery at the end.
- **Full-measure plate (press only):** one per section, `.plate` on
  `page: plate`, caption in the foot margin. Office print keeps the image inside
  the text block with `.figure`.
- **Charts:** zero-based bars, one axis of gridlines, no 3D or shadows. See
  `patterns.md` for the chart-selection map.
- **Do not use ASCII art.** It wraps unpredictably and looks broken in print.

## Page furniture

- **Running head:** document title left, current section right, 7 pt uppercase,
  muted, two baselines above the text. Suppressed on the opener.
- **Page number:** outer bottom corner, alternating on verso and recto, 8 pt
  muted. Number content pages, not the cover.
- **Footer:** optional confidentiality line or document ID, 7–8 pt.
- **No header or folio on the cover.** No running head on a divider or plate.
- **No rule unless it does a job.** Three rule weights: 0.25, 0.5, 2 pt.

## Breaks and widows

- Keep a heading with at least two lines of the following paragraph.
- Do not leave a single line of a paragraph at the top or bottom of a page.
- Do not break a table immediately after its header row.
- Do not start a page with a caption or a figure that belongs to the previous page.
- If a section ends with one line on a new page, tighten the preceding page or add
  a sentence; do not leave a near-empty page.
- Use `text-wrap: balance` on headings and short display lines, `text-wrap: pretty`
  on body paragraphs.
- `lint_layout.py` catches single-word last lines, mid-page voids and underfull
  pages. It is a net, not a substitute for looking.

## Office print

- White paper, 20 mm margins, content inside the printable area; office printers
  cannot print the outer 5–10 mm.
- No full-page or half-page colour fields, tinted callouts or full-bleed images.
- One accent in text, rules and small marks; target under 20% ink per sheet.
- Hairlines 0.25–0.5 pt; no reversed type below 10 pt.
- `review.py --printer office` reports ink coverage and edge contact per sheet.

## Print and screen

- **Print:** A4 or Letter, 300 dpi images, embedded fonts, 3 mm bleed only if the
  document has full-bleed elements. Hairlines at 0.25 pt minimum; 0.4 pt if the
  stock is uncoated.
- **Screen:** the same PDF works; keep body text at 10 pt or larger, links in ink,
  and bookmarks for anything over ten pages.
- **Both:** test at 100% and fit-to-width. Check the first page, the widest table,
  the busiest figure, and the last page.

## Sources

- Jan Tschichold and the Van de Graaf canon — page proportions and margins.
- Pentagram, MIT Technology Review — flexible 12-column grid, sidebars, plates.
- Keith Tam and Momentum Press — baseline grids and subhead arithmetic.
- Monocle redesign (magCulture) and Irma Boom — density ladder, one-idea pages.
- Robin Williams, *The Non-Designer's Design Book* — contrast, repetition,
  alignment, proximity.
- Butterick's *Practical Typography*, USWDS and BBC GEL — measure and leading.
