# Cover design

The cover is the one page that has to work before the reader has agreed to read
anything. It is also optional. A short document can start with a masthead and a
content page; that is often the more professional choice. Use a separate cover
when the document is long or formal, or when a cover image/background has been
supplied or requested. The pattern language below is a vocabulary, not a
template to copy wholesale.

## The pattern language

The reference set uses a small number of moves, repeated with discipline:

1. **Dark grey plus one colour.** Charcoal, graphite or near-black as the anchor;
   one accent (teal, red, orange, pink, green) for the title field, a rule, or a
   small block. Secondary text is light grey.
2. **Subdivision.** The page is divided into two or three fields by a diagonal,
   a vertical, or an overlapping rectangle. The division is the composition.
3. **Angles.** Roughly 30°, 45° or 60°. A diagonal edge makes a photograph feel
   placed rather than dropped in. Keep one dominant angle; two competing angles
   read as noise.
4. **Layered sheets.** A white or tinted panel sits under the image with a soft
   shadow, like a sheet of paper lifting. The shadow is subtle: a few millimetres
   of blur, low opacity. It is a print gesture, not a web drop shadow.
5. **Title colour decision.** Either white type on the accent/dark field, or the
   accent/dark type on white. Do not put the title on a busy image without a
   flat field or a scrim.
6. **Desaturated, tinted images.** Photographs are greyscale or duotone, then
   placed inside the geometric container. The image supplies texture and
   subject; the container supplies structure.
7. **Secondary text recedes.** Subtitle, date and author are small, light grey or
   a tint of the accent. They are not competing headlines.

## What to keep from the references

- The **title field** is a flat colour with a clear edge. The title sits in it
  with generous space.
- The **image** is cropped by the geometry, not just placed on top. A diagonal
  edge or a layered sheet is enough.
- The **accent** appears in one or two places: the title field and a thin rule.
- The **metadata** is quiet: label top left, date top right, author/date at the
  foot.
- The **shadow** belongs to the paper layer, not to the type.

## What to leave out

- More than one accent.
- More than one angle.
- A gradient, glow, bevel or 3D effect.
- A logo, a stock icon set, or a pattern that has no job.
- A photograph that is left in full colour while the rest of the page is
  restrained; tint it or leave it out.
- A title that has to fight the image. Move the title to the flat field.

## Printability

- A dark cover is one page of ink. It is acceptable for a report or a book cover;
  a full dark **interior** is not. Keep dark fields to the cover.
- Duotone images print as two inks and look intentional. Full-colour photographs
  are fine for a cover, but check the proof.
- Bleed: add 3 mm if the image or colour field reaches the trim.
- Keep the title at least 5 mm inside the trim.
- Check the cover in greyscale: the hierarchy must survive without the accent.

## Implementing it in this skill

A cover is an HTML section, not a painting. The theme supplies the field and the
ink; the composition supplies the geometry.

```html
<section class="cover">
  <p class="cover-kicker">Annual report · 2026</p>
  <div class="cover-block">
    <h1 class="cover-title">The long view</h1>
    <p class="cover-sub">Ten years of reading, measured honestly</p>
  </div>
  <p class="cover-meta">The Reading Room · February 2026</p>
</section>
```

- `--cover-bg`, `--cover-ink`, `--cover-muted`, `--cover-title` come from the
  theme. Never hard-code a cover colour; the palette audit will reject it.
- Text stays live and searchable. Set it in the quiet zone of the image, and use
  a flat panel or a scrim when the zone is mid-tone.
- An image cover is one `<img>` with `object-fit: cover`, plus a scrim
  (`background` on the section, `opacity` on the image) — not a CSS filter
  stack. Chromium renders what the PDF shows.
- For a duotone, convert the image once with Pillow and place the bitmap
  (`ImageOps.grayscale` then `ImageOps.colorize`). Blend modes print as
  transparency and prepress tools may flatten them differently.
- Size the field in millimetres and check it against the trim: the cover is
  `210 × 297` for A4, `148 × 210` for A5, and the section height must change with
  the paper.

`scripts/cover_probe.py image.jpg --page a4` writes a 3×3 luminance proof, so the
title colour and the crop are decided from the image rather than by taste.

## Cover checklist

- One idea, one image, one accent, one dominant angle.
- The title is the largest thing on the page.
- The title sits on a flat field, not on a busy part of the image.
- The subtitle is a sentence, not a second title.
- The date and author are present and quiet.
- The cover works at thumbnail size and in greyscale.
- There is 3 mm bleed if anything reaches the edge.
- The image is at least 300 dpi at the placed size.
- The back of the cover (page 2) does not repeat the cover.
- No decorative element is there "because covers have it".

## Case notes from the examples

| Document | Cover |
| --- | --- |
| `examples/01-long-view` | Typographic cover: dark field, 76 pt white title, subtitle in the muted cover tone, meta at the foot. No image. |
| `examples/03-field-notes` | Same idea at A5: a colour field, one word as the title, a sentence beneath it. |
| `examples/02-night-shift` | No cover: a masthead and a 44 pt feature opener. The right default under ten pages. |

## Sources

- Geometric brochure and annual-report covers: dark grey plus one colour,
  30/45/60° angles, subdivision, layered sheets.
- Monocle, Kinfolk, MIT Technology Review and coffee-table book covers for the
  restrained end of the same language.
