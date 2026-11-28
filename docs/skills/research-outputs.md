# `research-outputs`

**Type:** skill · **Requires:** `knowledge-base`, `pdf-builder`, `presentation-builder`, and the `research-reviewer` agent for the review loop

## What it is

The contract for turning a finished knowledge base into something a specific reader can
use: a beginner guide, a professional guide, a slide deck, or a cheat sheet. It decides
the shape, keeps the editable Markdown beside the rendered PDF, and runs an independent
review before delivery.

It exists because a knowledge base and a document are different artefacts. The index is
an argument for someone who wants the answer; a guide is an argument for someone who has
to act, learn, or present. Pasting one into the other produces a document that reads like
notes.

## When it triggers

- "Turn this research into a PDF for the team."
- "Write a beginner's guide to X from what we found."
- "Make a cheat sheet I can keep next to me."
- "Build a deck for the board from the knowledge base."
- "Assemble the research into a professional briefing."

It should **not** fire before there is a knowledge base. If the research is one
conversation deep, answer in chat instead; a guide built on three sources is a false
authority.

## How to use it

The skill is loaded by `researcher` when you ask for a deliverable. On its own:

```
@research-outputs turn research/kubernetes-cost-tuning into a 10-page
professional guide for the platform team.
```

It will confirm the artifact and audience, show the outline, render the PDF into
`output/`, and then have the result reviewed by `research-reviewer`.

## The four artifacts

| Artifact | Reader | Shape | Renderer |
| --- | --- | --- | --- |
| Beginner guide | No background | 8–20 pages: terms, mental model, worked example, checklist | `pdf-builder` |
| Professional guide | Knows the field, needs the decision | 10–30 pages: criteria, trade-offs, failure modes, citations | `pdf-builder` |
| Slides | A room, at speaking speed | 10–20 slides: one claim each, speaker notes, dated sources | `presentation-builder` |
| Cheat sheet | Someone at their desk | 1–2 pages: tables, thresholds, commands, decision rules | `pdf-builder` |

PDF is the default for guides and cheat sheets. Slides are `.pptx` when speaker notes or
editing matter, and `.pdf` for a handout or when PDF was explicitly requested.

## What it produces

```
research/<topic>/output/
├── beginner-guide.md
├── beginner-guide.pdf
├── beginner-guide.sources.md
├── beginner-guide.review.md
├── professional-guide.md
├── professional-guide.pdf
├── professional-guide.sources.md
├── professional-guide.review.md
├── slides.md
├── slides.pdf
├── slides.sources.md
├── slides.review.md
├── cheat-sheet.md
├── cheat-sheet.pdf
├── cheat-sheet.sources.md
└── cheat-sheet.review.md
```

Only the artifacts you asked for. The Markdown is the source; the PDF is regenerable. The
`.sources.md` sidecar lists the audience and the source-note IDs, so the reviewer can trace
a claim without the source list bloating the document.

## The review loop

1. The writer spawns `research-reviewer` once per artifact, in parallel when there are
   several, with paths rather than a summary.
2. The reviewer returns a verdict and findings with severities.
3. The writer fixes the Markdown, re-renders, records the report in
   `output/<artifact>.review.md`, and adds the artifact to the root index's
   **Deliverables** table.
4. A blocker gets a second fresh review; minor findings do not.

The reviewer cannot edit, search, or run commands. One writer per artifact, one
independent reader per artifact. If a nested reviewer cannot be spawned in the current
harness, the artifact is reported as `NOT RUN — reviewer unavailable`, never as reviewed.

## Files

| File | When to read it |
| --- | --- |
| `skills/research-outputs/SKILL.md` | Always, when the skill loads |
| `skills/research-outputs/templates/sources.md` | Writing the sidecar source map |
| `skills/pdf-builder/SKILL.md` | Rendering a document or cheat sheet |
| `skills/presentation-builder/SKILL.md` | Rendering a deck |
| `agents/research-reviewer/agent.md` | Before the review, to know what it checks |

## Limitations

- **It cannot make a thin knowledge base deep.** It can only shape what is there; if the
  evidence is weak, the honest output is short and says so.
- **It does not re-research.** A missing fact means a research round, not a creative
  paragraph.
- **No multi-column layout.** The PDF renderer is single-column; a cheat sheet is built
  from tables, short lists, and tight typography, not magazine layout.
- **The review is not fact-checking.** It checks support against the KB, not whether the
  sources are correct.
- **One artifact per request.** Producing all four at once is a way to make all four
  mediocre.
