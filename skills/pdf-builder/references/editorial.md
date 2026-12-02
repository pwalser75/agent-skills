# Editorial direction

What separates a professional document from a well-typeset report is not more
decoration. It is **art direction**: a deliberate grid, a clear hierarchy, one
dominant element per page, a rhythm between busy and calm pages, and details that
are almost invisible.

This note distils the patterns behind Monocle, Kinfolk, MIT Technology Review,
Wired and high-end coffee-table books, and translates them to HTML/CSS paged
media.

> This reference describes magazine and press work, including full-bleed images
> and colour fields. The skill's default is office print: read the print
> constraint in `art-direction.md` first, and treat full-bleed and fields as
> press-only.

## What the best magazines do

### 1. A visible grid, used asymmetrically

Monocle is built on a rigid multi-column grid; the density is the point. MIT
Technology Review uses a flexible 12-column grid so a spread can hold a sidebar,
an infographic, a pull quote and a full-width image without changing its
underlying order. Kinfolk uses a modular grid with very large areas of white.

The lesson is not "use 12 columns". It is: **commit to a grid, then let one or two
elements break it**. A page where every block spans the same width reads as a
template. A page where the body spans seven columns and a note sits in the margin
reads as edited.

### 2. One dominant element per page

A cover has one image or one title. A feature opener has one photograph or one
huge headline. A data page has one number or one chart. Everything else is
secondary.

If a page has two centres, it has none. Choose the element the reader should see
first, give it the space, and make the rest quiet.

### 3. Rhythm: busy opener, calm reading page

Magazines alternate. A feature opener is dense with image, headline, standfirst,
byline and caption. The next spread is calm: a single column, generous leading, a
pull quote. Then a full-bleed image resets the eye.

A report that is equally dense on every page has no pacing. Plan the sequence:

```
cover → busy opener → calm argument → data page → full-bleed reset → calm close
```

### 4. Typography with a clear job for each level

- **Display:** 40–130 pt, tight leading, negative tracking. One per page.
- **Standfirst:** 12–16 pt, soft colour, one or two lines.
- **Body:** 9–11 pt, 1.45–1.65 leading, 45–75 characters.
- **Furniture:** 6.5–8 pt, uppercase, tracked; folios, section labels, captions.
- **Pull quote:** 18–30 pt, used sparingly; it should reward a second reading.
- **Caption:** 7–8 pt, close to the image, carrying the takeaway.

The hierarchy should survive a greyscale print and a 20% thumbnail.

### 5. Small-caps furniture and hairlines

High-end print uses quiet details: small-caps running heads, folios in the same
place on every page, 0.4–0.7 pt rules, captions set smaller than body, a colophon
at the back. None of these is noticed individually. Together they make the page
feel set rather than assembled.

### 6. Paper and colour

Warm white paper, black ink, one accent. Monocle uses warm amber; Kinfolk uses a
muted, almost monochrome palette; MIT Technology Review uses colour as a signal,
not a surface. A second accent almost always looks like a mistake.

Coffee-table books often use duotone or black-and-white photography to unify
mixed sources. The same trick works in a PDF: one image treatment, one palette.

### 7. Cover lines and the cover as an object

A magazine cover is a composition, not a title page. Monocle celebrates cover
lines; Kinfolk uses almost none. Both work because the cover has one idea.

For a professional document, choose one of:

- **Typographic:** huge title, small label, one rule or colour block.
- **Photographic:** one full-bleed image, text in a quiet area, contrast checked.
- **Graphic:** ink or accent field, one line of type, no decoration.

Do not combine a photo, a pattern, a logo, three cover lines and a gradient.

### 8. Images are the reading layer

In a coffee-table book the images carry the argument and the captions carry the
reading. A caption is not "Figure 1"; it is the sentence the reader would say if
they were looking at the image with you.

Use full-bleed images to reset the eye, not to fill a hole. One strong image beats
four decorative ones.

## Translating this to HTML/CSS

| Magazine move | CSS / Vivliostyle |
| --- | --- |
| 12-column asymmetric grid | `display:grid; grid-template-columns: repeat(12,1fr); gap:3mm` |
| Body spans 7 columns | `.prose { grid-column: 1 / 8; }` |
| Margin note | `.margin { grid-column: 9 / 13; }` |
| Two-column feature | `.prose { columns:2; column-gap:10mm; column-fill:auto; }` |
| Full-bleed page | named page: `@page bleed { margin:0; }`, `.chapter { page:bleed; }` |
| Running head | `@page { @top-left { content:string(doctitle); } @top-right { content:string(section); } }` |
| Section string | `h1 { string-set:section content(); }` |
| Folio | `@bottom-right { content:counter(page); }` |
| Contents page numbers | `.toc a::after { content:target-counter(attr(href),page); }` |
| Bookmarks | `h1 { bookmark-level:1; bookmark-label:content(); }` |
| Drop cap | `p::first-letter { initial-letter: 3; }` — native, and it wraps correctly inside a column |
| Cover image | `position:absolute; inset:0; object-fit:cover;` |
| Auto cover text | sample the image luminance in Python; add `.on-dark` or `.on-light` |

## Case notes

**Monocle.** Rigid Swiss grid; dense multi-column pages; serif display and
sans-serif furniture; warm paper; cover lines treated as typography. The lesson:
density can be luxurious if the grid is uncompromising.

**Kinfolk.** Modular grid; enormous white space; hairline rules; small-caps
captions and folios; muted palette; photographs given room. The lesson: restraint
is a style, not an absence of style.

**MIT Technology Review (Pentagram).** Flexible 12-column grid; a mix of sidebars,
infographics, pull quotes and full-width images; "vivid, varied and striking"
openers followed by calmer reading pages. The lesson: one grid can support many
page types.

**Wired.** Condensed display type; colour blocks; serif body; strong section
openers; a refusal to be quiet on the opener. The lesson: contrast between display
and body is a magazine's engine.

**Coffee-table books.** Large images, small text, generous margins, captions as
the reading layer. The lesson: the image is the argument; the page is a frame.

## What to avoid

- Equal-width columns and equal-width tables.
- A cover with a decorative vector pattern that has no meaning.
- A different accent on every page.
- Headlines that are only slightly larger than body.
- Pull quotes used to fill space.
- Three typefaces, four weights, five colours.
- A page that is full just because there is room.
- A template applied without a decision.

## A compact brief for a new document

1. Choose one direction: Swiss, Editorial, Book, Poster or Dark.
2. Choose one dominant element for the cover and for each section opener.
3. Choose one accent and one image treatment.
4. Set the body measure and leading before adding any furniture.
5. Add only the details the page needs: a rule, a folio, a caption, a note.
6. Remove one element from every page before delivery.

## Sources

- Monocle redesign, Magculture; Monocle brand teardown, Visual Journal Craft;
  Ken Leung interview, Grain Edit (Swiss/Brockmann grid).
- Kinfolk design notes, The End; Kinfolk layout analysis, NusArty; design-system
  study, Medium.
- MIT Technology Review redesign, Pentagram/Michael Bierut (Design Week,
  Fast Company, It's Nice That); 12-column grid analysis.
- Wired editorial design notes (condensed display, colour blocks, serif body).
- Coffee-table book guidance, WhiteWall, Hadley House, Nancy Starkman.
- Vivliostyle documentation: paged media, margin boxes, `string-set`,
  `target-counter`, running elements, bookmarks.

## Failures a fresh reviewer will see first

These were the recurring problems in a fresh-eyes review of the first example set.
Check them before delivery.

- **Dead foot.** If 35–50 % of a page is empty at the foot, the page is not
  "airy"; it is unfinished. Fill to roughly 78–82 %, or compose the emptiness
  with an anchored folio, an inset image, or a deliberate full-width statement.
- **A running head that repeats the headline.** If the top-right says the same
  words as the H1 four millimetres below, remove it. A running head should carry
  the document title or a different section name.
- **Drop caps that split a word.** `T he first thing` is a bug. Either use a
  proper raised cap with a negative first-line indent, or skip the drop cap.
- **Two-letter hyphen fragments.** `win-dow`, `lem-on`, `gar-lic` are not
  typesetting. Set a minimum fragment (6/3/3) or turn hyphenation off below about
  50 characters.
- **Interior pages with no images when the subject promises them.** A report
  about land, a night city, or materials needs at least one interior photograph
  or diagram, not only a cover.
- **A cover scaffold repeated five times.** Kicker top-left, year top-right,
  author bottom-left is a template. Change the composition, not just the art.
- **Same typeface and same page architecture across every document.** Vary the
  scale, measure, leading and density. A second family is allowed when it has a
  job (a display face, a serif body); it is not allowed as decoration.
- **No continuation.** If no paragraph ever crosses a page turn, the document is
  a stack of openers, not a reading experience. Let at least one section run on.
- **Low-contrast cover type.** Cream on a mid-grey photograph disappears on
  uncoated stock. Check the cover in greyscale and at 100 %.
- **Ink-heavy interiors.** Full-bleed images and full-colour pages are expensive
  on office printers. The cover may carry an image; interiors stay white with
  inset figures.

## Narrative prose

A guide should read like a lecture from someone who knows the subject, not a
slide deck in sentences.

- **Connect the sentences.** Use because, which means, in practice, the trade-off
  is. Two short sentences in a row are fine; six are a list pretending to be
  prose.
- **One idea per paragraph.** Start with the claim, then the reason, then the
  example or consequence. A paragraph that only sets the stage is an empty phrase.
- **No empty stage-setting.** Cut "It is important to note", "In today's world",
  "Let's dive in", and any sentence that could open any document.
- **Vary the length.** A short sentence after two long ones lands. A page of
  medium sentences does not.
- **Read it aloud.** If you run out of breath, the sentence is too long; if you
  sound like a press release, it is too smooth.
- **Keep the register.** Dry, precise, senior. No hype, no marketing adjectives,
  no rhetorical questions unless the answer is the next paragraph.
