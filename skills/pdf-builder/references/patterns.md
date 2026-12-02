# Patterns: the print device catalogue

A vocabulary, not a checklist. Each entry says what the device is, when it earns
its place, when it does not, and how to build it with the design system. If a
device is only described here and not in `base.css`, build it locally in the
document — that is what the tokens and components are for.

Sources are cited at the end of each group. Grades follow the research notes:
**A** primary (designer, publisher, standards body), **B** reputable secondary,
**C** practitioner or vendor.

---

## 1. Openers and navigation

| Device | Use when | Avoid when |
| --- | --- | --- |
| **Typographic opener** | Short documents, reports, briefs; no image budget | The subject needs a photograph to be legible at thumbnail size |
| **Image opener** | One strong commissioned image; feature or annual report | The image is illustrative rather than evidential |
| **Split opener** | One dominant image plus a type page; deliberate asymmetry | Text-only stories — the empty half reads as a mistake |
| **Section divider** | 4+ parts, non-linear reading, a change of mode | Under ~24 pages, where it spends a leaf to say little |
| **Numeral divider** | Numbered or chronological structure (01–07, decades) | Sections are unnumbered or the numbering is arbitrary |
| **Half-title** | Any bound document; page 3 should belong to the cover | One-pagers and memos |
| **Contents with leaders** | Books, reports, anything over ~8 pages | Entries wrap to a second line — leaders collapse |
| **Index** | Reference documents that promise lookup | Narrative reports |
| **Colophon / imprint** | Anything that may be printed or cited | Under ~8 pages |

- **Typographic opener.** Build with `.masthead` + `.kicker` + `h1` + `.lead`.
  One strong title, one rule, paper. This is the house default.
- **Section divider.** `.divider` + `.divider-numeral` + `.divider-title` on a
  named page (`page: divider`). The divider is a *ground change*: one flat field,
  the section number, the section name, nothing else. It signals a new reading
  mode, so it must be rare.
- **Numeral divider.** The number is the composition: 180–260 pt, tabular
  figures, often cropped by the trim. Do not add a second decorative element.
- **Half-title.** `.halftitle`, the cover's grid at 0.5–0.6 scale: title, one
  line of subtitle, no colour. It makes a PDF feel bound rather than stapled.
- **Contents.** `.toc` uses `leader()` + `target-counter()`, both native in
  Vivliostyle. For a segmented contents page, group entries and repeat the
  pattern per block; do not alphabetise a linear argument.
- **Index.** Three columns, `text-indent: -1em; padding-left: 1em`, letter
  groups with `break-inside: avoid`. Not a numbered list.
- **Colophon / imprint.** `.imprint` (two columns, 6.8 pt, hairline column rule)
  and `.colophon` (named page, break before). Record typefaces, paper intent,
  production notes, rights and contact. It is the cheapest signal of care and
  the strongest "this is a series" device, because it is identical every time.
- **End mark.** `.end` appends a small square on the last line. Same mark in
  every document; a random dingbat is not a device.
- **Byline / dateline.** `.byline`: name in small caps or tracked caps, place
  and date as separate spans so they can be dropped without rewriting a sentence.

Sources: Jandos Rothstein, *Anatomy of a Magazine Layout* (B),
https://tigerweb.towson.edu/tlieb/mcom458/magazine_layout.pdf · Pentagram,
MIT Technology Review (A), https://www.pentagram.com/work/mit-technology-review ·
magCulture, Monocle redesign (B),
https://magculture.com/blogs/journal/monocle-redesigned · W3C GCPM
`string-set`/`leader()`/`target-counter()` (A),
https://www.w3.org/TR/css-gcpm-3/ · Vivliostyle support matrix (A),
https://docs.vivliostyle.org/en/reference/supported-css-features/

---

## 2. Grid, rhythm and page fill

- **Twelve-column master with admissible spans.** On A4 at 18 mm margins the
  live width is 174 mm; eleven 4 mm gutters leave 10.8 mm columns. Body text
  spans 3–4 columns (≈55–65 characters), never one. Use the same grid for prose
  and tables so the front and back of the document read as one object.
- **Baseline grid from leading.** Body 10 pt / 1.55 = 15.5 pt increments.
  Every block-level vertical measure (paragraph space, heading space, caption
  leading) should be a multiple or a simple fraction of that increment. Set
  `--baseline` and use `calc(var(--baseline) * n)`. Do not force display type
  onto the grid: align the first line only.
- **Marginalia as live area.** The outer margin is a third channel, not leftover
  space. `.chapter-body` gives prose + 38 mm column. Below 22 mm side margins the
  note measure becomes unreadable; below 35 mm the column is too narrow for a
  heading and a sentence.
- **Full-measure plate.** One figure per section escapes the grid: `.plate` on
  `page: plate`, image at 100% of the page, caption in the foot margin. If
  everything bleeds, nothing does.
- **Declared density ladder.** A dense page is only readable because a calm page
  follows it. Decide the ladder on the flatplan: `.chapter` (reading), `.one-idea`
  (a single number or sentence), `.divider` (mode change), `.plate` (image).
  Monocle's 2017 redesign is the case: after a decade of maximal density, the
  team moved elements off-grid and was briefed to "be braver about showing less".
- **One-idea page.** `.one-idea`: one figure at 120 pt, one sentence, 60% of the
  live area empty. Once per section; never as a place to park short copy.
- **Page fill is declared, not accidental.** A page either hangs from the top
  (normal), bottom-anchors (end matter), or centres (one-idea). `.page-fill`
  derives its height from `--content-h`; never hard-code 247 mm.
- **Rule weights are a system.** Hairline 0.25 pt, line 0.5 pt, heavy 2 pt.
  Three weights, no more, and rules run the full measure rather than stopping
  mid-column. 0.25 pt is the raster floor at 300 dpi; below it the rule breaks up.
- **Offset double grid.** Two grids on one page, each flush to a different edge
  with a known millimetre offset (bilingual editions, text vs apparatus). Offset
  in mm, never percent, so both grids share a baseline.

Sources: Pentagram MIT TR 12-column grid (A) ·
Keith Tam, baseline grids (B),
https://keithtam.net/wp-content/uploads/2019/12/tam-baseline-grid-2019-12.pdf ·
Momentum Press, *Baseline Grids* (A),
https://momentumpress.com/Resources/Type_2/Baseline%20Grids.pdf · Monocle
redesign, density (B) · Irma Boom, "anything I do is about one idea" (B),
https://aperture.org/article/2022/3/3/irma-boom-books-for-the-future

---

## 3. Typographic devices

- **Ratio ladder, not a golden-ratio spree.** Text steps at 1.2 (10 → 12 → 14.4
  → 17.3 pt); display steps at 1.333 (42 → 56 → 75 → 96 pt). Use φ only for a
  poster, never to derive body, caption and footnote together. Tokens
  `--step-1…6` and `--display-1…4` ship for anyone who wants the ladder; the
  components use named roles.
- **One display voice, justified by register.** A second family earns its place
  when it marks a different register: cover, part titles, pull quotes. Pair by
  structural contrast (serif vs sans) and match x-height and colour. Serif text
  with sans apparatus is the conventional long-form pairing; sans text with serif
  display is the editorial variant this skill ships.
- **Measure.** 45–90 characters; 66 for single-column long text; ≤60 for
  multi-column. `ch` is font-dependent, so check a printed ruler.
- **Optical size.** Static Fira and Spectral do not respond to `opsz`; do not
  assume `font-optical-sizing` does anything. If a variable family is passed via
  `--font-dir`, expect a Type 3 PDF, not a better cut.
- **Standfirst / deck.** `.lead`, 1.2–1.4× body, lighter colour, 46–60 ch. It
  carries the argument, it does not repeat the headline.
- **Kicker / eyebrow.** `.kicker`: 7–8 pt, tracked caps, one line, names the
  content type. Never a second headline.
- **Drop cap.** `.drop` uses `initial-letter: 3` in Vivliostyle/Chromium. One per
  chapter, only at the first paragraph, and only when the measure is ≥45 ch.
- **Run-in head.** `.runin`: a bold phrase at paragraph start. Buys a heading
  level without vertical space; keep it to 2–5 words.
- **Sidehead.** `.sidehead`: a small caps heading in the margin, aligned to the
  paragraph it heads. A table of contents in situ.
- **Pull quote.** `.pullquote`: 1.6–2.2× body, hanging opening quote
  (`text-indent: -.42em`), one per spread. It must not repeat the deck.
- **Hanging punctuation.** `.hang` nudges a display line by −0.35 em. Chromium
  does not implement `hanging-punctuation`; do not rely on it.
- **Real small caps.** Fira has no true small caps; uppercase with 0.08–0.14 em
  tracking is correct. Spectral's `smcp` coverage must be checked before use.
  Never let the browser synthesise a smaller capital at 8 pt.
- **Figures by role.** Oldstyle proportional in prose, lining tabular in tables.
  `font-variant-numeric: oldstyle-nums proportional-nums` for body in a serif
  theme; `tabular-nums lining-nums` for every numeric column.
- **Caption system.** Label in tracked caps, then the reading at 7.5–8.5 pt /
  1.3, 45–60 ch. Caption below figures, above tables. Three lines maximum.

Sources: Matthew Butterick, *Practical Typography* (A),
https://practicaltypography.com/summary-of-key-rules.html ·
https://practicaltypography.com/headings.html · USWDS typography (A),
https://designsystem.digital.gov/components/typography/ · BBC GEL (A),
https://www.bbc.co.uk/gel/guidelines/typography · Klim Type Foundry on optical
cuts (A), https://klim.co.nz/blog/die-grotesk-design-information · MDN
`hanging-punctuation`, `initial-letter` (A)

---

## 4. Quantitative charts

The house rules: zero-based bars, grey context with one accent, direct labels,
title states the finding, source and base line under every chart, and no
colour-only encoding. Build every chart from boxes, rules and live text.

| Device | Use for | Build |
| --- | --- | --- |
| **Bar / column** | Magnitude, ranking | `.chart-bars` + `.chart-track` + `.chart-bar`; value at the end; zero line is the track's left border |
| **Dot / range** | Comparison when bars look alike; before/after | `.chart-dots`, `.chart-dot` at `--v`, `.chart-range` from/to; position encodes value, so no zero base is implied |
| **Slope pair** | Rank change across two points | Two columns and a connector; only when the series reduces to 2–3 points |
| **Small multiples** | Shape across categories | One shared `--max`; never autoscale facets; one scale statement in the caption |
| **Sparkline** | Trend beside a number | 12–20 micro-columns in a table cell; endpoint labelled |
| **Bullet** | A measure against a target and ranges | `.bullet`; one hue, three intensities, target tick, darker = worse |
| **Waterfall** | Budget or variance bridge | Absolutely positioned columns + dotted connectors at the running total |
| **Heatmap** | Pattern across two dimensions | `.heatmap`, five rule weights rather than fills, number in every cell |
| **Annotated scatter** | Relationship and one named outlier | Grey points, one accent point, elbow leader; never label every point |
| **Diverging bars** | Surplus/deficit, deviation | Centre zero rule, left/right bars, accent only the sign that matters |
| **100% stack** | Part-to-whole, ≤4 segments | `.stack`; gaps instead of borders; labels inside only if ≥15% wide |
| **Comparison matrix** | Fit against criteria | `table.matrix` + `.mark` (filled / half / hollow) + a literal label |
| **In-cell bar** | Long numeric tables | A ≤12% tint behind the number; one common left edge |
| **Status marks** | State columns | Mark plus the word ("Met", "Partial", "Missed") |
| **Numeric rail** | Every numeric column | Tabular figures, fixed decimals, unit in the header, true minus |
| **Table notes** | Definitions, bases, flags | Letter keys and a 7 pt note block clamped with a hairline |

Chart-selection map, after the FT Visual Vocabulary: magnitude → bar; ranking →
sorted bar or slope; change over time → column or slope; part-to-whole → 100%
strip (pie only if ≤4 slices); deviation → diverging bar or bullet; distribution →
dot strip or small multiples; correlation → annotated scatter or heatmap; flow →
waterfall; spatial → tile plan (rates, never totals).

Integrity rules: bars always start at zero; gridlines on one axis only, ≤0.4 pt
and ≥70% lighter than the data; no 3D, shadows or gradients; no red/amber/green
for a qualitative range — use intensities of one hue; annotate 3–4 points at
most; test every chart in greyscale and photocopy.

Sources: Financial Times *Visual Vocabulary* (A),
https://github.com/Financial-Times/chart-doctor/blob/main/visual-vocabulary/README.md ·
Datawrapper Academy on zero baselines, dot/range plots and grey-first colour (B),
https://www.datawrapper.de/docs/why-our-column-and-bar-charts-start-at-zero ·
Stephen Few, *Bullet Graph Design Specification* (A),
https://www.perceptualedge.com/images/Bullet_Graph_Specification.pdf · IBM Design
Language, data visualization (A),
https://www.ibm.com/design/language/data-visualization/design/basics/ · Eurostat
*Graphical Style Guide* (A) · BBC Visual and Data Journalism cookbook (A),
https://bbc.github.io/rcookbook/ · Royal Statistical Society data guide (A/B),
https://royal-statistical-society.github.io/datavisguide/docs/styling.html

---

## 5. Diagrams

- **Context boundary.** A ruled frame marks scope; the subject sits inside, two
  rails of actors outside, every connector labelled with a verb and a direction.
  `.diagram-context` is the implementation; add a `.diagram-label` to name the
  boundary. Never nest two boundaries.
- **Pipeline.** Equal stage columns on one rule, hanging numerals, an artefact
  under each stage, handoff labels between stages. `.stages` / `.stage-row`.
  Avoid chevrons: they consume width and encode nothing.
- **Layer stack.** Horizontal strata with a label rail and an examples column,
  depth by tint only. `.layers`. Six layers maximum; no shadows, no 3D.
- **Quadrant.** A square with cross rules, axis names outside, 2–6 placed items.
  `.quadrant` with `--x`/`--y`. If items have no real coordinates, use a 2×2
  matrix of text instead of a scatter.
- **Swimlane.** Lanes per actor, columns per phase, chips for steps, handoffs
  marked where a step changes lane. Four to six lanes on A4 portrait.
- **Sequence.** Actor headers, dashed lifelines, numbered messages with arrows,
  activation bars. Ten messages maximum; split beyond that.
- **Decision tree.** Nested lists, labelled yes/no edges, tinted leaves. Four
  levels maximum; put the rule on the node, not the edge.
- **Overlap (Venn).** Schematic only. Never encode area as magnitude; never put
  quantities in the lobes.
- **Annotated figure.** 3–5 numbered callouts, one elbow leader each, a `.key-list`
  below. Never use circled-digit glyphs; draw the numeral in a bordered box.
- **Org tree.** Nested lists with elbow connectors to three levels; beyond that,
  an indented table. Long job titles force a landscape page.
- **Tile-grid plan.** Equal squares for regions or rooms, a code and one value
  per tile, white gaps for walls. Use rates, never totals, and mark "not to
  scale".

Every diagram needs a title, a key (if it uses colour or marks) and unidirectional
labelled edges. Test it on a black-and-white printer.

Sources: C4 model, notation and system-context diagrams (A),
https://c4model.com/diagrams/notation · IBM Design Language infographics (A) ·
FT Visual Vocabulary on Venn and spatial charts (A) · RSS data guide on
annotations (A/B)

---

## 6. Covers and series

| Pattern | Ink | Office print | Use |
| --- | --- | --- | --- |
| **Typographic white** | none | yes | Default; type, rule, paper |
| **Oversized numeral** | low | yes | Anniversaries, editions, counts, years |
| **Masthead / nameplate** | low | yes | Anything published more than once |
| **Band / half-field** | ~50% | no | Press only; series colour code |
| **Split field** | ~35% | no | Press only; one flat side field |
| **Image with scrim** | image | no | Press only; documentary cover |
| **Full colour field** | 100% | no | Press only |

- **Band cover (press only).** `.cover--band`: a flat field across 45–55% of the
  page, title reversed out, summary below on paper.
- **Split cover (press only).** `.cover--split`: one flat field down one side
  (`--split-field`), title in the field, subtitle and meta on paper.
- **Numeral cover.** `.cover--numeral`: one tabular figure at 300 pt, title small.
  No second decorative element.
- **Series: one variable.** Fix the frame, grid, typefaces and nameplate position;
  let exactly one thing change per document (image, accent, one quoted line).
  Two variables and the family dissolves.
- **Recurring motif.** One geometric or typographic motif at every scale: covers,
  dividers, charts, end matter. Set one token (`--motif-angle`) so it cannot drift.
- **Imprint.** `.imprint`, identical in every document. This is what makes a
  series read as a system even when the covers differ.

Ink and paper, for the colophon and for the decision:

- Keep large dark builds at **240% total area coverage**; that is safe for POD
  and under every offset ceiling (uncoated 260%, coated 300–310%).
- Rich black for large fields: C60 M40 Y40 K100. K100 only for type and rules;
  rich black on type causes fringing and cracking on folds.
- A dark full-bleed cover is one page of ink and the most common source of
  scuffing, laminate "popping" and spine-fold cracking. A dark *band* avoids
  most of it.
- A cream "paper" tint in a PDF is printed ink, not paper. If the stock is the
  point, say so in the colophon and keep the tint out of the press build.
- Duotone, spot colour and overprint can only be approximated in an RGB PDF.
  Bake a true duotone into the image; never rely on CSS `mix-blend-mode` for
  separation.
- Bleed and crop marks are Vivliostyle features (`-m`, `--bleed`); Chromium has
  neither. Add 3 mm and keep type 5 mm inside trim.

Sources: IngramSpark, total area coverage (A),
https://help.ingramspark.com/hc/en-us/articles/5338592328333-Oversaturation-Titles-with-Heavy-Ink-Coverage ·
Cummings Printing, TAC by substrate (A) · Pentagram, Poetry Foundation series
and ofi report (A), https://www.pentagram.com/work/poetry-identity ·
https://www.pentagram.com/work/ofi-cocoa-compass-impact-report · Vivliostyle
bleed/crop marks (A), https://docs.vivliostyle.org/en/reference/supported-css-features/

---

## 7. Choosing a device

| The page needs to… | Reach for |
| --- | --- |
| State what the document is | Masthead or typographic cover, kicker, standfirst |
| Open strongly without flooding ink | Typographic cover, two-column summary, stats; band is press-only |
| Change reading mode | `.divider` with numeral |
| Explain a system | `.diagram-context`, `.stages`, `.layers` |
| Compare options | `table.matrix`, spec sheet, heatmap |
| Show one number | `.one-idea`, stats, oversized numeral |
| Show a trend or a gap | Bar, dot/range, slope, small multiples |
| End a text | End mark, colophon, imprint |
| Make a family | One variable, one motif, identical imprint |

Remove a device when it restates the paragraph, when it needs a second accent to
work, or when it is there because the reference had it. A page with two centres
has none.

## 8. Diagrams in a book

A diagram earns its place when it shows a relationship the prose cannot. Prefer a
**flow or a rail**: nodes on one line, or a short vertical sequence. These read at
a glance and keep the page calm.

- **Space.** Give every diagram 7–9 mm above and below. The white space is part
  of the figure, not waste.
- **Folio.** Keep the figure inside the text block. Check the outer bottom corner
  where the page number sits; shorten or inset the figure rather than move the
  folio.
- **Flow first.** Use a horizontal rail for stages, a vertical flow for a
  sequence, and a small matrix for a comparison. A Venn only when set
  intersection is the actual point; otherwise it is a decorative blob.
- **No proportional bars for non-proportions.** A three-part bar implies quantity.
  If the parts are levels or states, use a flow or a list.
- **Labels.** At least 7 pt; no diagram text below that. Keep labels horizontal.
- **One figure per idea.** If a page needs two diagrams, one is probably a table.
