# Cover design

The cover is the one page that has to work before the reader has agreed to read
anything. It is also optional. A short document can start with a masthead and a
content page; that is often the more professional choice. Use a separate cover
when the document is long or formal, or when a cover image has been supplied.

## Office print first

Unless the job is going to a professional press, the cover is **white paper,
type, rules and one small mark**. An office laser or inkjet has no borderless
printing, so a field at the trim is clipped; a full-page tint also drinks ink
and looks grey. Keep the title inside the 20 mm margin and target under 5% ink.

## Four patterns, in order of ink

| Pattern | Class | Ink | Office print | When |
| --- | --- | --- | --- | --- |
| **Typographic white** | `.cover` | none | yes | The default. Type, one rule, paper. |
| **Numeral** | `.cover--numeral` | low | yes | Anniversaries, editions, counts, years; outline or type only. |
| **Split** | `.cover--split` | ~35% | no | One flat side field; press only. |
| **Band** | `.cover--band` | ~50% | no | A stronger opener; press only. |

### Typographic white

Huge title, small label, one rule, paper. It is not the timid option: it needs no
bleed, has no total-area-coverage ceiling, cannot scuff, and is identical in
Vivliostyle and Chromium. The title takes the accent or the heading ink; the
subtitle and meta are quiet.

### Band (press only)

A flat field across 45–55% of the page, title reversed out at the bottom. It
opens strongly and spends roughly half the ink of a full field, but it is not an
office-print pattern. `--band-bg`, `--band-ink`, `--band-muted`, `--band-accent`
come from the theme. Use a flat fill, never a gradient.

### Split (press only)

One field down the side (`--split-field`, 35–40% by default), title inside it,
subtitle and meta on paper. A series keeps the field width constant. For office
print, use the typographic cover with a strong left axis instead.

### Numeral

One figure at 280–320 pt, tabular and lining, with the title small beneath it.
Two proven variants: the numeral as the whole composition, or the numeral as a
container for an image. Use it for anniversaries, rankings, counts and years; do
not add a second decorative element.

## Image and colour covers

- **Image with scrim (press only).** One photograph bled to trim; a flat scrim
  behind the type. Office print uses an image inside the text block, not at the
  trim.
- **Full colour field (press only).** One accent field, light type, the whole
  page. Maximum impact and the most ink.
- **Duotone.** Bake it into the asset (greyscale + one spot). CSS blends are a
  screen approximation and will not separate.
- **Cropped type.** Letterforms cut by the trim. Anything crossing the trim must
  either stop 5 mm inside it or run fully into the 3 mm bleed; a letterform
  straddling the trim reads as a printing error.

## Series: one variable

A report family is a system, not a set of one-offs. Fix the frame, grid,
typefaces, nameplate position and imprint. Let exactly one thing change per
document:

- the image,
- the accent or field colour,
- or one quoted line.

Two variables and the family dissolves. One recurring motif — a rule, a numeral,
an angle — can carry across covers, dividers, charts and end matter; give it one
token (`--motif-angle`, `--split-field`) so it cannot drift.

The imprint block is the strongest family signal because it is identical every
time. Put it on the back cover or the colophon, not in the middle of the book.

## Ink and paper

- **Office print:** under 20% ink per sheet, and under 5% for a cover. If the
  document will be printed on an office device, the white cover is the only
  responsible default.
- **A dark cover is one page of ink.** Keep large dark builds at 240% total area
  coverage. Uncoated ceilings are around 260%, coated around 300–310%; above the
  ceiling ink cannot dry (bronzing, set-off, scuffing) and laminate can "pop" on
  dark covers.
- **Rich black** is C60 M40 Y40 K100 for fields; K100 for type and rules.
- **A cream "paper" tint in a PDF is printed ink**, not paper. If the stock is
  the point, say so in the colophon and keep the tint out of the press build.
- **Bleed:** 3 mm if anything reaches the trim. Vivliostyle writes crop marks;
  Chromium does not.
- **Check in greyscale and at thumbnail size.** If the title disappears, the crop
  or the contrast is wrong.

## Image analysis

If a cover image is supplied, decide from the image, not by taste:

1. `python3 scripts/cover_probe.py image.jpg --page a4` writes a 3×3 luminance
   proof. Choose the crop that keeps the subject and leaves a quiet area for type.
2. Place the type in the quiet zone. A flat field beats busy detail.
3. Choose the type colour from luminance: light on dark, dark on light.
4. Use colour sparingly; the image supplies the colour.
5. Check at thumbnail size and in greyscale.

## Implementing it

```html
<!-- Typographic -->
<section class="cover">
  <p class="cover-kicker">Annual report · 2026</p>
  <h1 class="cover-title">The long view</h1>
  <p class="cover-meta">The Reading Room · February 2026</p>
</section>

<!-- Band -->
<section class="cover cover--band">
  <div class="band">
    <p class="cover-kicker">Product brief · v4</p>
    <h1 class="band-title">The <em>Ledger</em> Bridge</h1>
    <p class="band-sub">One stable contract between the ledger and every service.</p>
  </div>
  <div class="band-body">
    <div class="cover-summary">…</div>
    <div class="stats">…</div>
  </div>
</section>

<!-- Split -->
<section class="cover cover--split">
  <div class="split-field">
    <p class="cover-kicker">Series · 04</p>
    <h1 class="cover-title">The long view</h1>
  </div>
  <div class="split-body">
    <p class="cover-sub">Ten years of reading, measured honestly.</p>
    <p class="cover-meta">February 2026</p>
  </div>
</section>
```

- `--cover-bg`, `--cover-ink`, `--cover-muted`, `--cover-title`, `--band-*`,
  `--split-field` come from the theme. Prefer tokens and `oklch()` values; the
  contrast audit will tell you if the title does not clear its ground.
- Text stays live and searchable. An image cover is one `<img>` with
  `object-fit: cover`, plus a flat scrim — not a filter stack.
- Size the field in millimetres or in a percentage of `--page-h`, and check it
  against the trim: 210 × 297 for A4, 148 × 210 for A5.

## Cover checklist

- One idea, one dominant element, one accent.
- The title is the largest thing on the page and survives a thumbnail.
- The title sits on a flat field, not on a busy part of the image.
- The subtitle is a sentence, not a second title.
- The date and author are present and quiet.
- The cover works in greyscale.
- There is 3 mm bleed if anything reaches the edge.
- The image is at least 300 dpi at the placed size.
- Page 2 does not repeat the cover.
- No decorative element is there "because covers have it".

## Case notes from the templates

| Template | Cover |
| --- | --- |
| `templates/report` | Typographic cover: title, subtitle, meta. No image. |
| `templates/brief` | Masthead opener with title and summary on page 1; no separate cover. |
| `templates/cheatsheet` | No cover: a masthead and six blocks. The right default under ten pages. |

## Sources

- Eye on Design (AIGA), the "Big Book Look" and type-driven covers (B),
  https://eyeondesign.aiga.org/the-endless-life-cycle-of-book-cover-trends
- Penguin's three-band cover and Tschichold's redraw (B),
  https://www.theguardian.com/artanddesign/2008/dec/05/jan-tschichold-typography
- Pentagram: Poetry Foundation series, MIT Technology Review, ofi report (A),
  https://www.pentagram.com/work/poetry-identity ·
  https://www.pentagram.com/work/mit-technology-review ·
  https://www.pentagram.com/work/ofi-cocoa-compass-impact-report
- IngramSpark, total area coverage and dark-cover failures (A),
  https://help.ingramspark.com/hc/en-us/articles/5338592328333-Oversaturation-Titles-with-Heavy-Ink-Coverage
- Vivliostyle, bleed and crop marks (A),
  https://docs.vivliostyle.org/en/reference/supported-css-features/

## Book cover

A book cover is a promise of a reading experience, not a poster. The house
pattern for a book edition:

- **Ivory field**, not a full navy field; office printers handle it and it feels
  like paper, not a slide.
- **Navy cloth spine**, 22–26 mm, with the title set vertically in small caps.
- **Serif title**, 64–78 pt, two or three lines; one italic word in brass.
- **Sans deck**, 13–15 pt, two lines, in the reader's vocabulary.
- **One brass rule**, 40–50 mm; no second ornament.
- **Small meta block** at the foot: audience, format, date.
- **Colophon** on the last page: type, tool, source.

The spine is the signature. Do not repeat it on interior pages.
