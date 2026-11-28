# `presentation-builder`

**Type:** skill · **Requires:** Python 3.9+, `python-pptx` · **Bundles:** `scripts/make_pptx.py`

## What it is

Builds a real 16:9 PowerPoint file from a Markdown outline — editable text boxes, a
title slide, speaker notes, and images — with a small visual system applied: humanist
sans type, 1.3 line spacing, one accent colour, generous margins, plain titles.

The editorial rules are bundled with the generator because they matter more than the
formatting: one claim per slide, titles that assert rather than label, six bullets and
twelve words as the ceiling, and the conclusion on slide three because that is where
executives stop reading.

## When it triggers

- "Make me slides."
- "Turn this into a deck / presentation / talk."
- "I have 15 minutes with the risk committee."
- "This report is too long — one claim per slide."
- "Prepare speaker notes for this."

Adjacent tasks it should **not** take: PDFs (use `pdf-builder`), editing an existing
`.pptx`, animations, embedded charts, or design-heavy brand templates. It generates
text-forward decks from Markdown; anything visual is out of scope beyond placing images.

## How to use it

```bash
python3 -m venv .venv
.venv/bin/pip install -r skills/presentation-builder/scripts/requirements.txt

.venv/bin/python skills/presentation-builder/scripts/make_pptx.py deck.md -o deck.pptx
```

| Flag | Effect |
| --- | --- |
| `-` as input | Read from stdin |
| `-o PATH` | Output path (default: input with `.pptx`) |
| `--theme light\|dark` | Colour scheme |
| `--font NAME` | Font family stored in the file (default: `Source Sans 3`) |
| `--author NAME` | Override frontmatter |

### Typography

The file stores a font *name*, not a font — PowerPoint cannot embed fonts from this
toolchain. Source Sans 3 is the default: humanist, open, close to Frutiger in
temperament, and free. It looks best when installed on the machine that presents; when
it is not, PowerPoint substitutes a similar sans and the layout still holds. Pass
`--font "Segoe UI"` if the deck must look right on a stock Windows machine, or
`--font "Helvetica Neue"` for Mac-only delivery.

Titles are plain and bold in the same family, at 34 pt (46 pt on the title slide), with
a thin accent rule beneath. Body text starts at 26 pt and shrinks as a slide fills up —
a fallback, not a licence to crowd.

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

A `.pptx` plus a report of slide count and size. The Markdown stays the source of
truth, so the deck can be regenerated after any edit.

## Files

| File | Purpose |
| --- | --- |
| `skills/presentation-builder/SKILL.md` | Workflow, typography and deck-writing guidance |
| `skills/presentation-builder/scripts/make_pptx.py` | The generator |
| `skills/presentation-builder/scripts/requirements.txt` | `python-pptx` |

## Limitations

- **No real tables.** Pipe-table rows render as monospace lines; tabular material
  belongs in a PDF or an image.
- **No charts or diagrams built in.** Images are placed, not generated.
- **One layout.** Title slide plus content slides; no section dividers or two-column
  layouts.
- **Auto-shrink is not layout.** A long unbroken string still overflows its box.
- **No brand template.** Colours live in `THEMES`; a corporate master needs
  post-processing in PowerPoint.
- **Speaker notes are plain text.** No formatting, no timing.
- **Font substitution is the viewer's job.** The file carries a name; the machine
  supplies the glyphs.

## After rendering

Check the busiest slide for overflow, and read the titles in order — they should tell
the whole story on their own. If they do not, the deck needs restructuring, not
reformatting.
