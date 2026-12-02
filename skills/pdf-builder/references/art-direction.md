# Art direction

Art direction is the decision that makes this document look like *this subject*
rather than any document. It is made from the brief, not from a house style. The
design system supplies the grammar; the direction chooses the voice.

## The print constraint

The default reader prints on an office laser or inkjet: white A4, no borderless
printing, limited ink. Design for that first.

- White paper, 20 mm margins, content inside the printable area.
- No full-page or half-page colour fields; no tinted panels; no full-bleed.
- Accent for text, rules and small marks; target under 20% ink per sheet.
- Band, split, full-field covers and full-bleed plates are **press-only**.
- A press job may use them, but say so and record it in the colophon.

The direction cards below assume office print unless marked press-only.

## Read the brief first

Five signals decide more than any trend:

| Signal | Question | What it changes |
| --- | --- | --- |
| **Reader** | Who acts on this, and how expert are they? | Density, labels, explanation, chart type |
| **Job** | Decide, learn, reference, be persuaded, keep? | Structure, cover, pace, length |
| **Lifespan** | Read once, or kept and cited? | Cover investment, colophon, bookmarks |
| **Medium** | Screen, print, both? | Paper tint, ink, bleed, size |
| **Tone** | Sober, warm, urgent, cultural, official? | Theme, type, colour, imagery |
| **Brand** | Is there a colour, typeface or mark that must survive? | Palette and type choice |

If the brief does not answer these, decide and state the assumption in the
colophon. "Professional" is not a direction.

## Direction cards

Use one card as the starting point, then make one deliberate departure. The house
default is `ink` (ink navy): use it unless the brief asks for another colour or voice.

### 1 · Decision / corporate

- **Theme:** `ink`. **Type:** Lato, one voice, bold display.
- **Colour:** ink navy, or a brand blue; white paper; one accent.
- **Cover:** typographic white, or a band if the document needs a stronger
  opener. **Density:** medium. **Signature:** one clean data page.
- **Avoid:** decorative imagery, more than one accent, a serif display unless the
  brand already uses one.

### 2 · Editorial / cultural

- **Theme:** `editorial-serif` or `editorial`. **Type:** Lato text, Spectral
  display; italic accent inside headings.
- **Colour:** white paper, navy heading ink, rust accent. **Cover:** typographic
  or numeral; band/split are press-only. **Density:** alternate dense and calm;
  drop caps, pull quotes, margin notes.
- **Signature:** a display opener, a full-measure plate, or one colour divider.
- **Avoid:** the same density on every page; a second decorative motif.

### 3 · Technical / reference

- **Theme:** `technical`. **Type:** Fira Sans + Fira Mono; labels and code.
- **Colour:** teal or neutral; white paper; one accent for links and states.
- **Cover:** typographic or a plain masthead. **Density:** high; tables, code,
  procedures, numbered steps.
- **Signature:** one well-set reference table or a numbered pipeline.
- **Avoid:** display serif, large white-space gestures, cover art that promises
  a story the document does not tell.

### 4 · Evidence / research

- **Theme:** `swiss` or `editorial-serif`. **Type:** Lato text; serif display only
  if the document is long-form.
- **Colour:** neutral, grey-first charts, one accent marking the reading.
- **Cover:** typographic, with the finding as the subtitle. **Density:** charts
  and tables dominate; prose is annotation.
- **Signature:** one annotated chart that states the finding in its title.
- **Avoid:** a grid of equal charts; a legend when direct labels fit.

### 5 · Campaign / launch

- **Theme:** an expressive variant of `editorial-serif` or `swiss`; profile
  `expressive`. **Type:** display at 70–120 pt, one accent italic.
- **Colour:** a full field or a band **only for a press job**; duotone if there
  is photography. Office print uses the accent in type and rules.
- **Cover:** typographic or numeral for office; full field, split or cropped
  type for press. **Density:** low; one idea per page.
- **Signature:** one oversized gesture — a field, a numeral, a crop, a single
  sentence.
- **Avoid:** three gestures. Campaign work fails by addition more than restraint.

### 6 · Office print

- **Theme:** any of the six. **Type:** Lato or Fira, one display voice.
- **Colour:** white paper, dark ink, one accent in type and rules. No tints
  larger than a small mark.
- **Cover:** typographic, numeral or a masthead. **Density:** normal; the
  constraint is ink, not content.
- **Signature:** a strong type scale or one rule, not a field.
- **Check:** `review.py --printer office`; no sheet over 20% ink, no edge contact.

### 7 · Long-form / book

- **Theme:** `editorial-serif` with `--font-body: "Document Serif"` if a book
  serif is wanted. **Type:** Spectral text and display, sans labels.
- **Colour:** paper tint, one ink, one accent. **Cover:** typographic or split;
  half-title and colophon. **Density:** generous margins; footnotes; running
  heads.
- **Signature:** the half-title and colophon pair, or a plate section.
- **Avoid:** magazine furniture (pull quotes, stat rows) in a text meant to be
  read continuously.

## The signature budget

A document earns **one** departure from its card. Pick one:

- a full-bleed plate or image cover (press only),
- a colour field used once (press only),
- a duotone image,
- a second accent used once,
- oversized type (a numeral, a one-word page),
- an asymmetric or broken grid,
- a coloured section divider.

Declare it in the frontmatter:

```yaml
direction: editorial
concept: "The report is a field guide: specimens, plates, quiet captions."
signature: "One full-bleed plate at the centre."
profile: expressive
```

Two departures and the page has two centres. If the second one matters more,
remove the first.

## Colour method: OKLCH

Colour is chosen from the subject, then built as a ramp. The model is OKLCH
because it lets you move lightness and chroma without the hue drifting.

1. **Pick a hue** that belongs to the subject or brand (a petrol blue for
   infrastructure, a rust for culture, a green for sustainability).
2. **Build five steps**: a paper tint (50–100), a rule/tint (200), a mid accent
   (500–600), a text-safe accent (700–800), and an ink (900).
3. **Set `--accent-50…900` and `--on-accent`** in the theme. Do not scatter hex
   values through components.
4. **Audit the pairs**: `node scripts/colors.mjs --audit design-system/base.css
   design-system/themes/<name>/theme.css`. Aim for 4.5:1 for text, 3:1 for large
   display and rules.
5. **Check the paper**: a warm tint costs a full-page ink build. If the stock is
   the point, say so in the colophon; otherwise use white.
6. **Check greyscale**: the accent must differ in lightness, not only in hue.

Rules of thumb: one accent in use, neutrals carry structure, the darkest step is
for text, the lightest for grounds. A second accent is a signature, not a system.

## Type method

- **Default:** Lato (Frutiger-style humanist sans) for text, labels and display.
- **Technical:** Fira Sans + Fira Mono when code, tables or a cooler register
  dominate.
- **Editorial:** Spectral on display over Lato text. For long-form, Spectral can
  also carry the body; then labels stay sans.
- **Sizes:** body 9–11.5 pt, display 34–96 pt, labels 6.8–8.5 pt. Pick a ratio
  ladder (1.2 text, 1.333 display) and keep it for the document.
- **Pairing rule:** one text voice, one display voice at most. The second voice
  must mark a register, not decorate a heading.

## Profiles

The profile sets how much the guardrails intervene, not the style:

| Profile | Use | Behaviour |
| --- | --- | --- |
| `house` (default) | Production documents | Standard lint, warnings advisory |
| `expressive` | Campaigns, cultural pieces, experiments | Wider empty/gap thresholds; departures expected |
| `strict` | Delivery / regulated work | Headings and widows checked; warnings fail |

`profile` is recorded in frontmatter and passed to `lint_layout.py --profile`.

## Art-direction checklist

- The first page says what this is, who it is for, and where to begin.
- The theme, type and colour are defensible from the brief, not from habit.
- One signature, declared; no second competing gesture.
- The hierarchy survives a thumbnail and a greyscale print.
- The accent has a job and passes contrast.
- The cover pattern matches the lifespan: a one-off memo does not need a field.
- The density alternates; no two consecutive loud pages.
- Every figure has a reading, not just a label.

### 8 · Book / lecture

- **Theme:** `book`. **Type:** Spectral cover, Lato text, Fira Mono code.
- **Colour:** ivory cover, navy spine, brass rules; white interior. One accent.
- **Cover:** navy cloth spine, serif title, sans deck, one brass rule. No image.
- **Density:** generous margins, 66–72 character measure, chapter openers and an
  interlude for practitioner evidence.
- **Signature:** the spine, used once; interior pages stay white.
- **Avoid:** serif body text, small serif labels, rounded boxes, shadows, table frames
  and tiny icons.
