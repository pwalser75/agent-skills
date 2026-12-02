# `research-outputs`

**Type:** skill · **Requires:** `knowledge-base`, `research-planning` and `knowledge-gap-analysis` for the brief, `pdf-builder`, `presentation-builder`, and the `research-reviewer` agent for the review loop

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
| Beginner guide | No background | 8–20 pages, 3,000–6,000 words | `pdf-builder` |
| Professional guide | Knows the field, needs the decision | 10–30 pages, 5,000–9,000 words | `pdf-builder` |
| Slides | A room, at speaking speed | 10–20 slides, one claim each | `presentation-builder` |
| Cheat sheet | Someone at their desk | 1–2 pages, 600–900 words | `pdf-builder` |

PDF is the default for guides and cheat sheets. Slides are `.pptx` when speaker notes or
editing matter, and `.pdf` for a handout or when PDF was explicitly requested.

## Length budgets

Count words before rendering. If the draft is over, cut sections; do not shrink the type
below 9 pt or remove the source map. A cheat sheet is a reference card, not a mini-guide:
if it needs a third page, the selection is wrong, not the font.

| Artifact | Words | Pages / slides | If over |
| --- | ---: | ---: | --- |
| Beginner guide | 3,000–6,000 | 8–20 | Cut background and history |
| Professional guide | 5,000–9,000 | 10–30 | Move detail into a table or appendix |
| Slides | — | 10–20 | Split a slide or cut a supporting claim |
| Cheat sheet | 600–900 | 1–2 | Drop the full recipe, regional list or narrative aside |

## What it produces

```
research/<topic>/output/
├── beginner-guide.brief.md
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

## The artifact brief

Before drafting, write `output/<artifact>.brief.md` from `templates/brief.md`: audience,
use, format, page or slide budget, structure, tone, visual direction, must-include and
must-avoid, and review gates. It is the contract with the reader and the designer; when
the direction changes, update the brief and the research log rather than restyling from
scratch.

## Artifact QA

After rendering, check the page count against the brief; the output path; serif and size
floors; balanced short display text; open tables; diagram spacing and folio collisions;
icon size and licence; contents and internal links; and that every load-bearing claim
still traces to a source note. Fix the outline or the copy, not the type size.

## The review loop

1. The writer spawns `research-reviewer` once per artifact, in parallel when there are
   several, with paths rather than a summary.
2. The reviewer gets the artifact, its Markdown source, the source map, the root index,
   the plan, the KB index and at most 8 source notes. It returns a verdict and findings
   with severities.
3. The writer fixes the Markdown, re-renders, records the report in
   `output/<artifact>.review.md` from `templates/review.md`, and adds the artifact to the
   root index's **Deliverables** table.
4. A blocker gets a second fresh review; minor findings do not.

The reviewer cannot edit, search, or run commands. One writer per artifact, one
independent reader per artifact. If the reviewer cannot run, the writer writes a
`NOT RUN — <reason>` verdict; the artifact is never reported as reviewed.

## Before delivery

- `output/<artifact>.brief.md` exists and matches the artifact.
- The page or slide count is inside the brief and the budget.
- The title page has the title, audience and date.
- `output/<artifact>.sources.md` lists the notes used and the brief coverage.
- `output/<artifact>.review.md` exists and carries a verdict, or says `NOT RUN`.
- The root index **Deliverables** table has a row for the artifact.

## Files

| File | When to read it |
| --- | --- |
| `skills/research-outputs/SKILL.md` | Always, when the skill loads |
| `skills/research-outputs/templates/brief.md` | Writing the artifact brief |
| `skills/research-outputs/templates/sources.md` | Writing the sidecar source map |
| `skills/research-outputs/templates/review.md` | Writing the review report |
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
