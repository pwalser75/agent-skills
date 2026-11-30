# Layout

Good layout is mostly the decision about what goes where, made once and then kept.
The reader should never have to work out which elements belong together.

## Page geometry

A4 is 210 × 297 mm. At 30 mm margins the text block is 150 × 237 mm; at 11 pt that
is roughly 80 characters per line. This is a generous, modern proportion: wide
enough for tables, narrow enough to read.

| Document | Margins | Text width | Feel |
| --- | --- | --- | --- |
| One-pager | 22–24 mm | 162–166 mm | Poster-like, scannable |
| Brief / memo | 28–30 mm | 150–154 mm | Efficient, still airy |
| Report | 30 mm | 150 mm | The default |
| Editorial / essay | 32–36 mm | 138–146 mm | Calm, book-like |
| Handbook | 30–34 mm | 142–150 mm | Room for running heads |

Top and bottom margins can be slightly larger than the sides. If the document will
be bound, add 5 mm to the inner margin. For single-sided PDFs, symmetrical margins
are fine.

### Page canons

The Van de Graaf canon divides the page into ninths: margins of 1/9 and 2/9 of the
page, with the text block occupying the remaining 2/3. It produces a text block
that sits slightly high and inboard, which feels classical rather than mechanical.
A 30 mm margin on A4 is close to the 1/9 proportion and is easier to reason about.
You do not need a canon for a report; you need consistent margins and a text block
that does not fill the page.

### One column or two?

Use one column for reports, guides, proposals and anything read linearly. A single
column gives the reader a stable left edge and room for tables and figures that span
the measure. Use two columns only for newsletters, indexes, or very long reference
documents where the reader scans rather than reads. Multi-column text needs a
shorter measure (40–50 characters), more leading, and a layout engine that can keep
figures from breaking the flow. The renderer is single-column by design.

## White space

White space is not the leftover. It is the material that groups, separates and
paces the page.

- **Margins** frame the page and give the eye a rest.
- **Paragraph space** separates ideas without a rule.
- **Section space** is noticeably larger than paragraph space; it is how the reader
  sees a new argument begin.
- **Figure space** isolates an image from the text so it can be read as evidence.
- **Bottom space** is allowed. A page does not have to be full. A short last page is
  a cadence, not a failure.

When a page feels wrong, add space before adding an element. A rule, a box or a tint
is usually a way of avoiding the harder decision about hierarchy.

## Vertical rhythm

Set the body leading first (11 pt × 1.62 = 17.8 pt). Then make the other intervals
multiples or simple fractions of it:

| Interval | Value | Use |
| --- | --- | --- |
| 1 line | 17.8 pt | Body line |
| 0.7 line | ~12 pt | Paragraph space |
| 1.25 lines | ~22 pt | H2 space before |
| 2 lines | ~36 pt | H1 space before |
| 3–4 lines | 54–72 pt | Section opener, figure |

Exact values matter less than consistency. If every section uses the same intervals,
unrelated pages feel like one document.

## Hierarchy

Four principles, borrowed from Robin Williams' *The Non-Designer's Design Book*:

- **Contrast.** If two elements are not the same, make them clearly different. 11 pt
  body with a 12 pt heading looks like a mistake; 11 pt with 17 pt does not.
- **Repetition.** Use the same heading styles, margins, caption style and page
  furniture everywhere. Consistency is what makes a document feel designed.
- **Alignment.** Every element shares an edge with something else. The left text
  edge is the strongest axis; use it.
- **Proximity.** Related things sit close together; unrelated things are separated
  by space. A heading is closer to its text than to the previous section.

Hierarchy should be visible in a thumbnail. If you shrink the page to 20%, you
should still see the title, the sections, and the groups of content.

## The cover

A cover has one job: tell the reader what this is and make them want to open it.
It is not a summary and not a poster.

- **Title:** the largest element, usually 32–44 pt. Two lines is fine; four is a
  warning. Use the same family as the body, semibold.
- **Subtitle:** one sentence, 14–16 pt, softer colour. It says what the title does
  not.
- **Label:** a small eyebrow (8–9 pt, accent, uppercase) naming the series or
  document type.
- **Author / organisation / date:** anchored at the foot. The date matters; an
  undated document is read as current when it is not.
- **Art:** optional. A single generative motif, a photograph, or a colour field. If
  the art competes with the title, remove it.
- **One idea.** Do not put a logo, a photograph, a quote, a subtitle, three colours
  and a pattern on the same cover.

The renderer's cover styles are starting points: `bar` (accent bar), `minimal`
(more air), `art` (generative motif), `dark` (ink ground), `split` (accent panel).
Use `cover-band: true` when art runs under the author block and needs a paper band
for legibility.

## Section openers

An H1 page is a pause. Give it room:

- Start on a new page in reports and handbooks.
- Put 30–40 mm of space above the title, not 5 mm.
- Use a short accent rule or a large number, not both.
- Keep the first paragraph as a lead: larger, softer, one idea.
- Do not fill the rest of the page with a table just because there is space.

If every section starts on a new page, the document gains a clear rhythm. If the
document is under six pages, that rhythm may waste too much paper; let sections flow
and use H2s instead.

## Tables

- Place the table close to the text that introduces it, with a caption above.
- Use the full text width unless the table is small; a narrow table on a wide page
  looks tentative.
- No vertical rules. A header rule, a light rule under each row, and generous
  padding are enough.
- Right-align numbers; left-align text. Detect the numeric columns, do not guess
  per cell.
- Bold the identifying column: names, labels, categories. It is the column the
  eye scans; weight does the work a second colour would.
- Size columns from content, not evenly. Each column needs at least its longest
  word, or the cell breaks mid-word; the leftover goes to the prose column. In
  CSS, omit the width on the column that should absorb and use `table-layout:
  auto`, or set explicit `colgroup` widths and `table-layout: fixed`.
- Repeat the header row when a table breaks across pages. Vivliostyle does not
  repeat `<thead>` on its own, so prefer `break-inside: avoid` on the table.
- Do not shrink type below 8 pt to fit columns. Split the table or shorten the
  cells.
- If a table is longer than a page, move it to an appendix and summarise the point
  in the body.

## Figures

A figure is an argument, not decoration. It earns its place when it shows a
relationship that prose would describe badly: a flow, a hierarchy, a sequence, a
before/after, a distribution.

- **One idea per figure.** If it needs a paragraph to explain, it is two figures.
- **Design for the page width.** Around 1600 px at 1x; 300 dpi at print size.
- **Use the document palette.** Accent plus neutrals; no default chart colours.
- **Label directly** where possible; avoid a legend that makes the reader look back
  and forth.
- **Caption the takeaway.** "Figure 2 — the retry sits outside the transaction, so a
  timeout cannot double-charge." Not "Figure 2: retry flow".
- **Place it near the argument** it supports, not in a gallery at the end.
- **Do not use ASCII art.** It wraps unpredictably and looks broken in print.

## Page furniture

- **Running head:** document title on the left, current section on the right, 7–8 pt
  uppercase, muted, with a hairline. It is a wayfinding aid, not a second headline.
- **Page number:** foot, outer edge or right, 8–9 pt, muted. Number the content
  pages, not the cover.
- **Footer:** optional confidentiality line or document ID, 7–8 pt, muted. Keep it
  shorter than the header.
- **No header on the cover.** No page number on the cover.
- **No rule unless it does a job.** A hairline under the header is enough; rules
  between every section add noise.

## Breaks and widows

- Keep a heading with at least two lines of the following paragraph.
- Do not leave a single line of a paragraph at the top or bottom of a page.
- Do not break a table immediately after its header row.
- Do not start a page with a caption or a figure that belongs to the previous page.
- If a section ends with one line on a new page, tighten the preceding page or add a
  sentence; do not leave a near-empty page.
- A deliberate blank page before a major section is acceptable in a book; in a
  report it looks like a mistake.

## Print and screen

- **Print:** A4 or Letter, 300 dpi images, embedded fonts, 3 mm bleed only if the
  document has full-bleed elements. Avoid very light greys and hairline rules under
  0.4 pt.
- **Screen:** the same PDF works; keep body text at 11 pt or larger, links coloured,
  and the page count reasonable. Add bookmarks for anything over ten pages.
- **Both:** test at 100% and at fit-to-width. Check the first page, the widest table,
  the busiest figure, and the last page.

## Sources

- Jan Tschichold and the Van de Graaf canon — page proportions and margins.
- Monotype, *Designing reports and presentations* — 50–70 characters per line,
  single-column grids, hierarchy through size and space.
- Robin Williams, *The Non-Designer's Design Book* — contrast, repetition,
  alignment, proximity.
- Butterick's *Practical Typography* — measure, leading, emphasis.
- USWDS and Google Fonts Knowledge — measure and line-height ranges.
