---
name: Presentation Builder
description: Build a modern 16:9 PowerPoint deck from a Markdown outline, with speaker notes and images. Use whenever someone asks for slides, a deck, a presentation, a talk, or to turn research or a report into something to present. Applies a restrained visual system — humanist sans type, generous spacing, one accent colour, one claim per slide — so the result looks designed rather than exported.
---

# Presentation builder

A deck is an argument delivered at speaking speed. Each slide carries one claim; the
speaker carries the evidence. If a slide has to be *read*, it is a document that
should have been a PDF.

The generator applies a small visual system so every deck is consistent. Keep it, and
spend your effort on the argument rather than on formatting.

## Quickstart

```bash
python3 -m venv .venv
.venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/make_pptx.py deck.md -o deck.pptx
```

`--theme dark` for a dark room, `--font inter` to change the family, `-` to read
stdin. A title slide is generated from the frontmatter; every `# ` heading after it
starts a new slide.

## Typography and layout defaults

| Setting | Default | Why |
| --- | --- | --- |
| Family | Source Sans 3 (`--font`) | Humanist sans in the spirit of Frutiger: calm, open, not corporate-neutral |
| Titles | Same family, bold, plain | No display faces, no letter-spaced caps, no shadows |
| Title size | 34 pt (46 pt on the title slide) | Large enough to read from the back of a room |
| Body size | 26 pt, shrinking to 16 pt as a slide fills | A fallback, not a licence to crowd |
| Line spacing | 1.3 | Air between lines is what makes text look modern at projection size |
| Accent | One colour, a 1.5-inch rule under each title | Structure without boxes, bars, or gradients |
| Margins | ~0.95 in | White space frames the content; nothing touches an edge |
| Colour | Ink `#111111` on white, muted grey for meta | Neutral, so the accent means something |

The font *name* is stored in the file, not the font itself: the viewer's machine must
have it. Source Sans 3 is free; if it is missing PowerPoint will substitute something
similar and the layout will still hold. Pass `--font "Segoe UI"` when the deck must
look right on a stock Windows machine.

## Visual rules

1. **One idea per slide.** If you need "and", you need two slides.
2. **Title the claim, not the topic.** "Costs grew 3× faster than volume" beats
   "Costs". A reader who only reads titles should get the whole argument.
3. **Six bullets maximum, twelve words maximum.** Beyond that the audience reads
   instead of listening.
4. **Whitespace is the design.** When a slide feels empty, leave it empty. Resist the
   urge to add a second column, a border, or an icon.
5. **No decoration.** No drop shadows, gradients, 3-D effects, clip art, or stock
   photos of handshakes.
6. **One accent colour, used once per slide.** In this generator it is the rule under
   the title; do not add a second coloured element on the same slide.
7. **Left-align everything.** Centred body text is hard to scan at projection size.
8. **Numbers carry a source and a date on the slide**, in small text — not only in the
   speaker notes, because the deck outlives the talk.

## Diagrams and illustrations

A diagram is worth a slide when it shows a **relationship** — a flow, a hierarchy, a
before/after, a bottleneck — that bullets would flatten into a list. A picture that
restates the text is noise.

- **Give the diagram its own slide.** Put `# The claim` on top, the image below, and
  the claim doubles as the caption.
- **Generate it, don't draw it in characters.** Use Graphviz, Mermaid (rendered to
  PNG), matplotlib, or a short script. ASCII art wraps and looks broken when projected.
- **Ship PNG.** wide (about 2000 px), on a transparent or white background, with the
  accent colour from the deck.
- **One idea per figure.** Split a busy diagram, or cut it down; projection reduces
  detail further than you expect.
- **Label the parts** so the diagram works without narration, and keep the labels
  short enough to read at the back.

In Markdown:

```markdown
# The retry sits outside the transaction

![Figure 2 — a timeout cannot double-charge](assets/retry-flow.png)
```

If a slide has both text and an image, the generator puts the text above and the image
below. That is a compromise; prefer one or the other.

## Input format

```markdown
---
title: Where We Are With X
subtitle: Risk committee, March 2026
author: P. Walser
---

# The claim this slide makes

- evidence for it
  - a detail under that evidence
- the number that matters: 38% (of 412 respondents, 2025)

![Optional diagram](assets/figure.png)

> Speaker note: what I say out loud here, not what is on the slide.

# Next claim

A plain line becomes body text without a bullet.
```

| Element | Becomes |
| --- | --- |
| `# ` heading | New slide + its title |
| `## ` | Sub-heading inside the slide (not a new slide) |
| `- ` / `  - ` | Bullet / sub-bullet |
| `1. ` | Numbered item |
| `**bold**`, `*italic*`, `` `code` `` | Inline styles |
| `![alt](path)` | Image, scaled to fit |
| ` ``` ` fence | Monospace block |
| `\| a \| b \|` | Monospace row — real tables are out of scope |
| plain line | Body paragraph |
| `> ` | Speaker note (not shown on the slide) |

## Writing slides that work

1. **Open with the conclusion.** Executives leave after slide three; put the answer
   there and the reasoning after.
2. **Use the notes for the argument, the slide for the evidence.** Notes are also what
   makes the deck reusable by a colleague who did not write it.
3. **Roughly one slide per minute**, minus five for questions.
4. **Structure that usually works:** title → the answer → three supporting claims →
   what it means → what we are asking for.

## Before and after rendering

- Show the slide titles as a list — that is the story — and get agreement.
- Check the deck length against the slot.
- Re-render from Markdown; never hand-edit the `.pptx`, or source and file diverge
  within a week.
- Open the result and check the busiest slide for overflow and the titles for
  consistency.
- Report the path and slide count.

## Troubleshooting

| Symptom | Cause |
| --- | --- |
| `ModuleNotFoundError: pptx` | Ran with system Python instead of `.venv/bin/python` |
| `no slides found` | Slides start with `# `; `##` does not create one |
| Everything on one slide | Missing blank line, or headings written as `**bold**` |
| Notes missing | Note lines must start with `> ` inside the slide they belong to |
| Font looks wrong | The family is not installed on the viewing machine; try `--font "Segoe UI"` |
| Image missing | Path is relative to the Markdown file, not the working directory |
