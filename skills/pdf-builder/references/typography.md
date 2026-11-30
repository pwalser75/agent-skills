# Typography

The goal is not a fashionable typeface. It is a page that disappears while the
reader is reading. Everything here serves that.

## The Frutiger temperament

Adrian Frutiger's sans-serifs — Univers, Frutiger, Avenir — share a set of
properties that make them unusually good for documents:

- **Open apertures.** The gaps in `a`, `c`, `e`, `s` stay open at small sizes.
- **A large x-height.** Lowercase letters occupy more of the line, so 10–11 pt
  feels larger without looking inflated.
- **Humanist proportions.** The letters are based on handwriting, not geometry;
  the rhythm is calmer than Helvetica and warmer than Futura.
- **Quiet details.** The `t` has a slanted top, the `y` has a straight tail, the
  numerals are unambiguous. Nothing calls attention to itself.
- **A wide weight range.** Regular for reading, semibold for headings, bold for
  emphasis; no display cut is needed.

## Free alternatives, ranked

All are open-licensed and available from Google Fonts or Adobe Fonts.

| Family | Why it works | Watch out for |
| --- | --- | --- |
| **Fira Sans** | Bundled with the skill: humanist skeleton, large x-height, real italics, 400–700 plus matching italics. Slightly wider and darker than the average report face. | Set the measure to 60–70 characters; it runs wide. No true small caps. |
| **Hind** | Very close in temperament; a signage-friendly humanist with a large x-height. Excellent at small sizes. | Fewer weights; check the italic. |
| **Source Sans 3** | Open apertures, real italics, 200–900 weights; designed by Paul Hunt for screen legibility. | Narrower than Fira; set the measure a little wider. |
| **PT Sans** | Warm, open, very legible; a good choice for Russian/Cyrillic. | Narrower; avoid long measures. |
| **Istok Web** | A quieter humanist with a compact footprint. | Limited weights; use for body only. |
| **Lato** | Warm and polished, with a large family. | More geometric and slightly tighter than Frutiger. |
| **Open Sans** | Ubiquitous, neutral, very legible. | Can feel generic; not the best choice for a distinctive document. |

**Do not** use a display face for body text. **Do not** mix two sans-serifs "for
contrast"; use weight and size. One family, three weights, is enough for a report.

The skill downloads **Fira Sans** (400, 500, 600, 700, each with an italic) and
**Fira Mono** (400, 700) on first use, verifies their SHA-256 against
`scripts/fonts.mjs`, and caches them in `~/.cache/pdf-builder/fonts`. They are
embedded in every PDF, so the document looks the same everywhere. Fira has no true
small caps: uppercase with tracking instead. Use `--font-dir` for another family;
a modern humanist sans is the only real requirement.

## Sizes for print

| Role | Size | Leading | Notes |
| --- | --- | --- | --- |
| Body | 10–12 pt | 1.4–1.65 | 11 pt / 1.62 is the default; 12 pt for older readers |
| Lead | 12–13 pt | 1.45–1.55 | First paragraph after a chapter title |
| H1 | 24–30 pt | 1.05–1.15 | One per chapter; starts a new page in reports |
| H2 | 15–18 pt | 1.15–1.3 | The main section signal; accent colour |
| H3 | 12–14 pt | 1.25–1.4 | Ink, not accent |
| Caption | 8–9 pt | 1.2–1.3 | Muted; sits under the figure |
| Table | 8.5–9.5 pt | 1.2–1.3 | Smaller than body; never below 8 pt |
| Footnote | 8–9 pt | 1.25 | Avoid if the renderer cannot place them |

A 1.25 modular scale anchored at 11 pt gives 8.6, 11, 13.6, 17.3, 26.6, 40.7.
Use the smallest number of steps that makes the hierarchy obvious.

## Measure and leading

- **Measure:** 45–75 characters per line is the classic readable range; about 66 is
  the ideal for a single column. In practice, 70–85 works at 11 pt on A4 with
  30 mm margins. Fewer than 45 creates too many breaks; more than 90 makes the eye
  lose the next line.
- **Leading:** body 1.4–1.65× the size. Longer lines need more leading; larger type
  needs less. Headings 1.0–1.25; captions 1.2–1.3.
- **Paragraph space:** about 0.6–0.8 of a line. Do not use blank lines or double
  returns; they collapse unpredictably at page breaks.
- **First line indent:** not needed when paragraphs are spaced. Never combine a
  visible indent with a full blank line.

If a page looks dense, increase leading before reducing type size. If it looks
loose, increase the measure or reduce paragraph spacing before shrinking leading.

## Alignment and rag

- **Left-align body text.** Ragged right gives even word spacing and a stable
  starting point for each line. Justified text at this measure produces rivers and
  awkward hyphenation.
- **Do not hyphenate** unless the renderer supports a real hyphenation dictionary.
  Manual hyphens are worse than a loose rag.
- **Avoid centred body text.** Centre titles, statements, and short labels only.
- **Keep a strong left axis.** Headings, body, tables, captions and figures share
  the same left edge. Centred elements are the exception.

## Emphasis

- **Bold** marks a decision, a warning, or the one term the reader should carry
  away. In running text, bold is a highlighter; use it once or twice per page.
- *Italic* marks a title, a quotation, a foreign word, or a word used as a word.
- `Monospace` marks code, file names, and commands.
- **Never underline.** It belongs to links, and it obscures descenders. If links
  need to be visible in print, colour them and add the URL in a note.
- **Avoid all-caps** for more than a short label. If you must, add a little
  tracking; the renderer does not letterspace automatically.
- **Avoid light weights** at body size. They disappear in print and on cheap
  screens.

## Numerals and small details

- Use **lining figures** in tables so columns align. Fira Sans uses lining
  figures by default.
- Right-align numeric columns; left-align text columns. Never centre a column of
  numbers.
- Use a true en dash for ranges (2019–2026), an em dash for an aside — like this —
  and a non-breaking space between a number and its unit (80 mm).
- Use curly quotes and apostrophes (“ ” ‘ ’), not straight ones.
- Use a single space after a full stop.
- Keep widows and orphans under control: no single line at the top or bottom of a
  page. The renderer sets `allowWidows=0` and `allowOrphans=0` on body styles.
- Do not start a page with a heading that has no following text. Use
  `keepWithNext` on headings.
- A caption belongs to its figure: keep them together, and put the takeaway in the
  caption, not "Figure 1".

## Tables and captions

- Set tables in the body family at 8.5–9.5 pt, one step below body.
- Use a header rule and light row separators; no vertical rules, no heavy grid.
- Put the header in semibold; the accent colour is optional.
- Right-align numbers, left-align text, and keep units in the header ("mm",
  "Share") rather than repeating them in every cell.
- Caption above or below consistently. A table caption usually goes above; a
  figure caption below. The caption carries the reading, not just the label.

## Accessibility

- Body text at least 11 pt, captions at least 8 pt. Avoid long passages in light
  grey.
- Contrast: 4.5:1 for normal text, 3:1 for large text (WCAG AA). The renderer
  warns when the accent is too light.
- Do not use colour alone to carry meaning. Add a label, a weight, or a rule.
- Keep the reading order logical. In tagged PDF, headings, lists and tables must be
  tagged in order; the renderer does not produce tags (see `production.md`).
- Test with a greyscale print. If the hierarchy survives, the colour is supporting
  the structure rather than replacing it.

## Sources

- Robert Bringhurst, *The Elements of Typographic Style* — the 45–75 character
  range and the 66-character ideal.
- Butterick's *Practical Typography* — line length, emphasis, small caps.
- Google Fonts Knowledge, “Understanding measure/line length”.
- USWDS typography guidance — 45–90 characters, 1.5+ line height for long text.
- Fontpair and FontAlternatives — Frutiger alternatives, checked against the
  actual letterforms and licences.
