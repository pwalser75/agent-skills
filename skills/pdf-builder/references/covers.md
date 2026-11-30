# Cover design

The cover is the one page that has to work before the reader has agreed to read
anything. It is also optional. A short document can start with a masthead and a
content page; that is often the more professional choice. Use a separate cover
when the document is long or formal, or when a cover image/background has been
supplied or requested. The references in `Cover Page Design/` are a useful vocabulary, not a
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

The covers are **paintings** composed by `examples/make_covers.py`, then overlaid
with live HTML text. That split matters:

- Text stays editable, searchable and accessible.
- The image/geometry is a 300 dpi raster (`cover-art.jpg`), so it prints
  predictably and does not depend on browser `clip-path` or `filter` support.
- The geometry is described in millimetres in Python, so it can be reproduced
  and changed.

The pattern in `make_covers.py`:

```python
poly = [(98, 0), (210, 0), (210, 174), (112, 188)]   # image container, mm
shadow(base, poly, offset=(2.5, 3), blur=5)           # layered sheet
polygon(base, poly, None, duotone(image, dark, light))
polygon(base, [(0, 188), (210, 184), (210, 297), (0, 297)], accent)
```

Then CSS positions the live title in the flat field:

```css
.cover-title { top: 198mm; left: 24mm; right: 44mm; }
.cover h1 { color: #ffffff; font-size: 62pt; }
```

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

| Cover | Move |
| --- | --- |
| `01-long-view` | Charcoal/copper annual report; duotone coast in an angled container; white title in the copper foot. |
| `02-concrete-spring` | A5 monograph; full-bleed duotone architecture; white title field at the foot. |
| `03-night-shift` | No cover: masthead and feature opener; the circuit image is an interior inset. |
| `04-surface` | No cover: masthead and three-column opener; no cover image. |
| `05-salt-smoke` | Square recipe book; warm cream/orange; mushroom duotone; white title in the orange foot. |

## Sources

- The 26 cover references in `Cover Page Design/`, especially the geometric
  brochure and annual-report covers.
- `_patterns.txt`: geometric shapes, dark grey + one colour, 30/45/60° angles,
  subdivision, layered sheets, title colour rules, desaturated images.
- Monocle, Kinfolk, MIT Technology Review and coffee-table book covers for the
  restrained end of the same language.
