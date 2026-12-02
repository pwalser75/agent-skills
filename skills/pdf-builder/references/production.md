# Production

A PDF that looks right on your screen can still fail in print, in an archive, or on
a colleague's machine. This is the short list that prevents that.

## Fonts

- **Embed every font.** A PDF that relies on a font being installed will look
  different on the next machine. The renderer embeds Fira Sans, Fira Mono and,
  for serif themes, Spectral.
- **Bundle TrueType.** Chromium embeds OpenType/CFF fonts as Type 3 subsets, which
  prepress tools flag; a TTF keeps real glyph outlines. `inspect_pdf.py` treats
  Type 3 as a warning. Variable fonts are also embedded as Type 3 instances —
  use static faces (the serif pack does).
- **Check with `pdffonts`.** Every font used for visible text should say `yes` in
  the `emb` column. A base-14 Helvetica resource may still appear from the PDF
  library's default state; check that no visible text uses it.
- **Licence matters.** OFL fonts can be embedded and redistributed with the
  document. Commercial fonts may require a licence; check before sending.
- **Subsetting is fine** for normal documents. Full embedding is safer for
  variable data or documents that will be edited later.

## Images

- **300 dpi at final size** for photographs and screenshots. 150 dpi is acceptable
  for screen-only documents; below 150 dpi will look soft in print.
- **PNG for diagrams and screenshots**, JPEG for photographs. Avoid GIF.
- **Do not upscale.** A 600 px screenshot stretched to 150 mm will be blurry no
  matter what the PDF says.
- **Keep the palette to the document.** Accent plus neutrals; no default chart
  colours, no gradients that will band in print.
- **Caption every figure** with the takeaway, and keep the caption with the image.
- **Crop with intent.** A screenshot should show the interface, not the desktop
  around it.

## Colour

- **CMYK or RGB?** For office and screen, sRGB is fine. For commercial print, ask
  the printer for a CMYK profile and convert at export.
- **Total area coverage.** Keep large dark builds at **240%**; that is safe for
  print-on-demand and under every common offset ceiling (uncoated 260%, coated
  300–310%). Above it, ink cannot dry: bronzing, set-off, scuffing, and laminate
  "popping" on dark covers.
- **Rich black** (`C60 M40 Y40 K100`) for large fields; 100% K for type, rules
  and small text. Rich black on small type causes fringing and cracks on folds.
- **Paper tint is ink.** A cream page in a PDF is a full-page tint, not paper.
  If the stock is the point, say so in the colophon and keep the tint out of a
  press build. White paper is the cheaper, sharper default.
- **Duotone, spot colour, overprint.** They can be approximated on screen, not
  produced by CSS. Bake a real duotone into the image; specify spot inks and
  overprint in the colophon; never rely on `mix-blend-mode` for separation.
- **Contrast:** 4.5:1 for normal text, 3:1 for large text. Check the accent against
  the page; a pretty accent can be unreadable at 8 pt.
- **Greyscale test:** print one page in greyscale. If the hierarchy collapses,
  colour is doing too much work.
- **No colour-only meaning.** Add a label, a weight, or a shape.

## Metadata

Set at least:

- Title (the document title, not the file name).
- Author or organisation.
- Subject / description.
- Keywords.
- Creation date.
- Language (`en-GB`, `de-CH`, …) where the tool allows it.

The renderer sets title, author, subject, keywords and creator. Metadata is what
makes the file findable and citable; it takes seconds.

## Bookmarks and links

- **Bookmarks** (PDF outline) for anything over about ten pages. Headings should map
  to the outline; the renderer adds H1/H2 entries automatically.
- **Links** should be clickable and coloured, not underlined. Check that external
  URLs resolve and that internal links point to the right page.
- **Do not** rely on a link colour alone to signal a link in a printed document; add
  the URL in a note if the reader may print it.

## Accessibility

A professional PDF is readable by people, not only by screens.

- **Tagged PDF** carries the logical structure (headings, lists, tables, reading
  order, alt text). Vivliostyle on Chromium writes a tagged PDF; confirm it with
  `inspect_pdf.py`, which reports `tagged yes` or `no`.
- **Alt text** for every meaningful image. Decorative images should be marked as
  artifacts.
- **Reading order** must match the visual order. Multi-column layouts and floating
  sidebars are the usual failures.
- **Language** must be set in the document catalog.
- **Contrast and text size** follow WCAG: 4.5:1, 10–11 pt body recommended.
- **PDF/UA** is the accessibility profile; **PDF/A** is the long-term preservation
  profile. They are different goals and can be combined (PDF/A-2a + PDF/UA).
- **Do not encrypt** a document that needs to be read by assistive technology, or
  allow accessibility access explicitly.

If accessibility is a requirement, say so at intake. It changes the authoring tool,
not just the export settings.

## PDF/A and archival copies

PDF/A is for documents that must remain readable for decades:

- All fonts embedded.
- Device-independent colour.
- No encryption, audio, video, JavaScript, or external references.
- XMP metadata.
- Logical structure for PDF/A-1a, PDF/A-2a, PDF/A-3a (level B/U are visual only).

The renderer does not produce PDF/A. If the document is a record, export a PDF/A
copy from the source application and keep the editable source alongside it.

## Preflight checklist

Before the file leaves your hands:

1. **Page count and page size** match the brief.
2. **No blank pages**, no page with only a header.
3. **No overflow**: run `lint_layout.py` for text outside the page box, then check
   tables inside the text block and figures not cropped.
4. **No missing images**, no broken image icons, no placeholder rectangles.
5. **Fonts embedded** (`pdffonts`), no visible Helvetica fallback, no Type 3.
6. **Images at 300 dpi** at their placed size.
7. **Metadata** title, author, subject, date, language.
8. **Bookmarks** for long documents; links clickable.
9. **Page numbers** match the contents; cover unnumbered.
10. **First page, widest table, busiest figure, last page** inspected at 100%;
    `preview.py --page N --dpi 200` for detail.
11. **Greyscale print** of one page; hierarchy survives.
12. **File name** is descriptive and dated; no `final-final`.

## Inspecting with the bundled script

```bash
python3 scripts/inspect_pdf.py report.pdf --colours
python3 scripts/lint_layout.py report.pdf
python3 scripts/review.py report.pdf --theme editorial --printer office
```

`inspect_pdf.py` reports page count, page size, metadata, outline entries,
embedded fonts, image count, pages with little or no text, and the rendered
fills. It uses pypdf when installed and poppler otherwise; either way it does not
skip. Contrast is audited separately with `colors.mjs --audit`. `lint_layout.py`
reports underfull pages, mid-page voids, single-word last lines and text outside
the page box. `review.py` adds per-sheet ink coverage and edge contact. Use them
as a net, not a substitute for looking at the pages.

## Office print

The default delivery is an office laser or inkjet, not a press.

- Keep content at least 10 mm inside the trim; many office printers cannot print
  the outer 5–10 mm at all.
- No full-page or half-page colour fields, no tinted callouts, no full-bleed.
- One accent in text, rules and small marks. Target under 20% ink per sheet; a
  cover under 5%.
- `review.py --printer office` warns above the ink budget and on any content
  within 2 mm of the edge.
- Band, split and full-field covers, `.plate` and `.divider--field` are press-only.


## Printing

- **A4 vs Letter:** A4 is 210 × 297 mm; Letter is 216 × 279 mm. Do not mix them; a
  document designed for A4 will crop or rescale on Letter.
- **Bleed:** only for a professional press with full-bleed images or fields. Add
  3 mm and keep text at least 5 mm inside the trim. Vivliostyle writes crop marks
  (`-m`, `--bleed`); Chromium has no `marks`/`bleed`. Office print has no bleed.
- **Binding:** add 5 mm to the inner margin for perfect binding or coils.
- **Paper:** uncoated for reading, coated for image-heavy documents. A 100–120 gsm
  uncoated sheet is a good default for reports.
- **Spreads:** if the document will be printed as a spread, check the gutter and the
  inner margins on facing pages.

## Delivery

- Send the PDF and the Markdown source. The source is the editable original; the PDF
  is the reading copy.
- Name files after the document and date: `2026-11-common-ground.pdf`.
- If the document is confidential, put the classification in the footer and the file
  name, and check the metadata before sending.
- For a review copy, add "Draft" to the cover and the file name. Remove it for the
  final.
- Keep a rendered PDF in the repository only when it is an intentional example; do
  not commit generated output from real projects.

## Sources

- PDF Association, *PDF/A in a Nutshell* and *Accessibility: What PDF/A-1a Really
  Means* — embedded fonts, metadata, tags, reading order.
- Library of Congress, *PDF/A-1* — preservation constraints.
- Adobe, *Best Practice in creating PDF files* and *Prepress terms* — font
  embedding, subsetting, spot colour, overprint.
- IngramSpark, *Oversaturation: titles with heavy ink coverage* — 240% TAC and
  dark-cover failures,
  https://help.ingramspark.com/hc/en-us/articles/5338592328333-Oversaturation-Titles-with-Heavy-Ink-Coverage
- Vivliostyle, *Supported CSS features* — `marks`, `bleed`, margin boxes,
  `target-counter`; Chromium has none of the paged-media extras.
- WCAG 2.2 — contrast, text size, use of colour.
