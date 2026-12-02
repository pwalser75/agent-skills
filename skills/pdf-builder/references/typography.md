# Typography

The goal is not a fashionable typeface. It is a page that disappears while the
reader is reading. Everything here serves that.

## Two voices, one hierarchy

A document can have two typefaces when each has a job:

- **Body voice.** Lato is the default: a Frutiger-style humanist sans with open
  apertures, a large x-height and real italics. Fira Sans is the technical
  alternative when code, tables or a cooler register dominate.
- **Display voice.** Spectral: a serif for titles, part openers, pull quotes and
  figures when the document wants an editorial register. The serif is a display
  cut in practice; it is not used for captions or tables.

The conventional long-form pairing is serif text with sans apparatus (labels,
captions, tables). The `editorial-serif` theme inverts it — sans text, serif
display — which reads as a magazine rather than a book. Both are valid; pick one
and keep it for the whole document. Do not add a third family "for contrast".

A second voice earns its place only when it marks a different register. It does
not earn it by being prettier, and it never replaces space as the primary signal.

## Fonts the skill resolves

No font file ships in the repository. Packs are pinned, checksummed and cached in
`~/.cache/pdf-builder/fonts`; a checksum mismatch fails the build.

| Pack | Families | Faces | Role |
| --- | --- | --- | --- |
| `lato` | Lato, Fira Mono | 300/400/700/900 + italics; mono 400/700 | Default body, labels, furniture, code |
| `fira` | Fira Sans, Fira Mono | 400/500/600/700 + italics; mono 400/700 | Technical body, code |
| `serif` | Spectral | 300/400/500/600 + italics | Display; optional long-form body |

A theme opts into extra packs with `"font_packs": ["lato", "serif"]` in
`theme.json`, or `--font-pack lato,serif`. Themes that do not ask for it never
download it. `--font-dir DIR` uses a local family; name files `*-Serif.ttf` or
`*-Mono.ttf` to set the role.

Static faces are deliberate: Chromium embeds variable-font instances as Type 3,
which preflight rejects. If you pass a variable font with `--font-dir`, check
`inspect_pdf.py` before delivery.

## The scale

Pick a base and two ratios, not one ratio for everything:

- **Text steps:** 1.2 (10 → 12 → 14.4 → 17.3 pt).
- **Display steps:** 1.333 (42 → 56 → 75 → 96 pt).
- **φ (1.618)** for a poster or a cover only; never to derive body, caption and
  footnote together.

| Role | Working range | Notes |
| --- | --- | --- |
| Body | 9–11.5 pt / 1.4–1.6 | 9 for dense reference; 10–11 for long reading |
| Lead / standfirst | 12–14 pt / 1.35–1.5 | 46–60 characters, not the body measure |
| H1 | 28–44 pt / 1.0–1.15 | One per chapter; serif display allowed |
| H2 | 15–20 pt / 1.15–1.3 | Section signal |
| H3 | 12–15 pt / 1.25–1.4 | Ink, not accent |
| Display / cover | 40–96 pt / 0.9–1.05 | A cover is a poster; an inner h1 is not |
| Caption | 7.5–8.5 pt / 1.25–1.35 | Muted; no hyphenation |
| Footnote | 7.5–8.5 pt / 1.2–1.3 | Hanging indent |
| Table | 8.5–9.5 pt / 1.2–1.3 | Never below 8 pt |
| Labels / folios | 6.8–8.5 pt | Uppercase, tracked 0.08–0.14 em |

The named tokens (`--body`, `--h1`, `--lead`, `--note-size`) are the defaults;
`--step-1…6` and `--display-1…4` are there if a document wants a ladder. What
must hold is the ratio between steps, not a particular point size.

## Measure, leading and baseline

- **Measure:** 45–90 characters. 66 is the single-column target; 45–55 for a
  multi-column body; no column below 40 characters. `ch` depends on the font, so
  check a printed ruler.
- **Leading:** body 1.4–1.6× the size. Longer lines need more; display needs less.
  The default 10/1.55 is at the editorial end of the range; 10/1.45 is the tighter
  document setting.
- **Baseline:** `--baseline` is `--body × --leading` (15.5 pt by default). Space
  before and after a heading should sum to one increment; captions can re-sync
  every few lines. Do not force display type onto the body grid.
- **Paragraph space:** 0.5–0.7 line. Never combine a visible indent with a full
  blank line.
- **First line indent:** not needed when paragraphs are spaced.

If a page looks dense, increase leading before reducing type size. If it looks
loose, increase the measure or reduce paragraph spacing before shrinking leading.

## Alignment, rag and hyphenation

- **Left-align body text.** Ragged right gives even word spacing and a stable
  starting point. Justified text at this measure produces rivers.
- **Hyphenation is manual by default.** A ragged-right measure of 60–70
  characters does not need it, and automatic hyphenation produced captions such
  as "con-sumers" and "re-lease". Add `.hyphenate` only to a narrow column that
  genuinely needs it; the limits (`7 3 3`) stop two-letter fragments.
- If you justify, hyphenation is mandatory: `hyphens: auto` plus
  `hyphenate-limit-chars: 6 3 3`.
- **Avoid centred body text.** Centre titles, statements and short labels only.
- **Keep a strong left axis.** Headings, body, tables, captions and figures share
  the same left edge. Centred elements are the exception.
- **Hanging punctuation** is not implemented in Chromium. `.hang` nudges a
  display line by −0.35 em; do not claim optical margin alignment you cannot see.

## Emphasis and case

- **Bold** marks a decision, a warning, or the one term to carry away. Once or
  twice per page, not as a highlighting habit.
- *Italic* marks a title, a quotation, a foreign word, or a word used as a word.
- `Monospace` marks code, file names and commands.
- **Never underline.** It belongs to links.
- **Small caps:** use real `smcp`/`c2sc` only when the font has them. Lato and Fira Sans
  do not; use uppercase with 0.08–0.14 em tracking and never let the browser
  synthesise a smaller capital at 8 pt. Check Spectral's coverage before using it.
- **Light weights** below 300 disappear in print. Keep body at 400; use 300 only
  at display sizes (≥24 pt), where the letterforms have room.

## Figures, dashes and details

- Use **lining tabular** figures in tables and numeric rails; **oldstyle
  proportional** in serif prose if the face has them.
- Right-align numeric columns; left-align text. Never centre a column of numbers.
- True minus (U+2212), not a hyphen; en dash for ranges (2019–2026); em dash for
  an aside — like this; a non-breaking space between number and unit (80 mm).
- Curly quotes and apostrophes (“ ” ‘ ’), not straight ones. One space after a
  full stop.
- Real fractions via `frac`; do not fake them with superscripts.
- Ligatures: common and contextual on, discretionary off in body.

## Accessibility in print

- Body at least 9 pt for reference, 10 pt for reading; captions at least 7.5 pt.
- Contrast 4.5:1 for normal text, 3:1 for large text (WCAG AA). Aim higher on
  uncoated stock, where ink spread and paper reflectance eat contrast.
- Do not use colour alone to carry meaning: add a label, a weight or a rule.
- Avoid long uppercase or italic runs; they slow reading.
- Keep the reading order logical. Tagged PDF depends on document structure, not
  on visual position.
- Print one page in greyscale. If hierarchy survives, colour is supporting the
  structure rather than replacing it.

## Sources

- Robert Bringhurst, *The Elements of Typographic Style* — measure, rhythm.
- Matthew Butterick, *Practical Typography* — body/leading/measure bands, small
  caps, figures, heading restraint. https://practicaltypography.com/summary-of-key-rules.html
- USWDS and BBC GEL — measure, line-height, serif/sans roles.
- Klim Type Foundry — optical cuts and display vs text faces.
- Google Fonts Knowledge — scale and optical-size vocabulary.
- MDN — `hanging-punctuation`, `initial-letter`, `font-variant-numeric`.

## Book and lecture sizes

A book page and a report page are not the same object. For a book or lecture
edition:

- **Serif is display only.** Use it for the cover title, chapter titles and, if
  the theme allows, a large pull quote. Never for body, labels, captions, tables
  or diagram annotations below the display size.
- **Set a floor.** Body at least 9.4 pt; tables at least 8.4 pt; annotations at
  least 7 pt. If the text does not fit, cut words; do not shrink below the floor.
- **Use weight, not a second family.** Black for display, bold for section heads
  and labels, regular for body, light for decks. One family can carry the whole
  hierarchy.
- **Balance short blocks.** `text-wrap: balance` on leads, pull quotes, callouts,
  captions and field notes. Body keeps a natural rag and `text-wrap: pretty`.
- **Measure.** 66–72 characters for a single column. Wider is a report, not a
  book; narrower needs more pages.
- **Leading.** 1.40–1.50 for a book sans; never below 1.35 to win a page.
