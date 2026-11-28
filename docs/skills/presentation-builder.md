# `presentation-builder`

**Type:** skill · **Requires:** Python 3.9+, `python-pptx` (PPTX) / `reportlab` (PDF) · **Bundles:** `scripts/make_deck.py`

## What it is

Builds a 16:9 deck from one Markdown outline, in either of two formats:

- **`.pptx`** — editable slides with speaker notes attached.
- **`.pdf`** — the same slides as a fixed document, for sending, printing, or a
  handout. Speaker notes are not included; they belong to whoever presents.

Both share the same parser and the same visual system: humanist sans type, 1.3 line
spacing, one accent colour, generous margins, plain titles, images placed without
decoration. The editorial rules are bundled with the generator because they matter
more than the formatting: one claim per slide, titles that assert rather than label,
six bullets and twelve words as the ceiling.

## When it triggers

- "Make me slides." / "Turn this into a deck."
- "I have 15 minutes with the risk committee."
- "This report is too long — one claim per slide."
- "Send me the slides as a PDF."
- "Prepare speaker notes for this."

Adjacent tasks it should **not** take: long-form documents (use `pdf-builder`), editing
an existing `.pptx`, animations, embedded charts, or brand-template work. It generates
text-forward decks; anything visual beyond placing an image is out of scope.

## How to use it

```bash
python3 -m venv .venv
.venv/bin/pip install -r skills/presentation-builder/scripts/requirements.txt

.venv/bin/python skills/presentation-builder/scripts/make_deck.py deck.md -o deck.pptx
.venv/bin/python skills/presentation-builder/scripts/make_deck.py deck.md -o deck.pdf
```

| Flag | Effect |
| --- | --- |
| `-` as input | Read from stdin |
| `-o PATH` | Output path; extension decides the format |
| `--format pptx\|pdf\|auto` | Force a format (default: infer from `-o`) |
| `--theme light\|dark` | Colour scheme |
| `--font FAMILY` | Family name; default Lato |
| `--author NAME` | Override frontmatter |

### Choosing an output

| | `.pptx` | `.pdf` |
| --- | --- | --- |
| Editable | Yes | No |
| Speaker notes | Yes | No |
| Fonts | Referenced by name | Embedded |
| Best for | Presenting, review | Sending, printing, archiving |

Pick one. Producing both invites drift the moment either is edited.

### Typography

Lato is the default: humanist, open, free, and close to Frutiger in temperament.

- **PDF output embeds it**, so it must be installed on the machine that renders the
  deck, or dropped into `assets/fonts/`. If it is missing the renderer falls through
  Source Sans 3 → Inter → IBM Plex Sans → Fira Sans → Noto Sans → DejaVu Sans, then
  Helvetica with a warning.
- **PPTX output stores the name only.** The presenting machine needs Lato for it to look
  as intended; otherwise PowerPoint substitutes a similar sans and the layout holds.
  Pass `--font "Segoe UI"` when the deck must be right on stock Windows.

Titles are plain and bold in the same family — 34 pt, or 46 pt on the title slide —
with a thin accent rule beneath. Body text starts at 26 pt and shrinks as a slide
fills: a fallback, not a licence to crowd.

### Diagrams

Give a figure its own slide and let the title be its caption:

```markdown
# The retry sits outside the transaction

![Figure 2 — a timeout cannot double-charge](assets/retry-flow.png)
```

Generate diagrams (Graphviz, Mermaid → PNG, matplotlib) rather than drawing them in
characters; ASCII art wraps and looks broken when projected. Ship PNG at about 2000 px
wide, keep the palette to the accent plus neutrals, and label the parts so the figure
works without narration.

If a slide has both bullets and an image, the generator puts the text above and the
image below. That is a compromise; prefer one or the other.

## What it produces

A `.pptx` or `.pdf` at the given path, plus a report of format, slide/page count and
size. The Markdown stays the source of truth, so the deck can be regenerated after any
edit.

## Files

| File | Purpose |
| --- | --- |
| `skills/presentation-builder/SKILL.md` | Workflow, typography and deck-writing guidance |
| `skills/presentation-builder/scripts/make_deck.py` | Parser + both renderers |
| `skills/presentation-builder/scripts/requirements.txt` | `reportlab`, `python-pptx` |
| `skills/presentation-builder/assets/fonts/README.md` | Font notes for PDF output |

## Limitations

- **No real tables.** Pipe-table rows render as monospace lines; tabular material
  belongs in a PDF or an image.
- **No charts or diagrams built in.** Images are placed, not generated.
- **One layout.** Title slide plus content slides; no section dividers or two-column
  layouts.
- **Overflow is warned, not solved.** The PDF prints `slide overflows, text clipped`
  and drops the remainder; PPTX shrinks the type. Either way the slide is too full.
- **No brand template.** Colours live in `THEMES`; a corporate master needs
  post-processing in PowerPoint.
- **Speaker notes are PPTX-only**, plain text, no formatting or timing.
- **PDF text is not selectable as a document structure**, it is drawn line by line —
  fine for reading, poor for accessibility tooling.

## After rendering

Check the busiest slide for overflow, and read the titles in order — they should tell
the whole story on their own. If they do not, the deck needs restructuring, not
reformatting.
