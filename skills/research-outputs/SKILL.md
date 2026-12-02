---
name: Research Outputs
description: Turn a finished research knowledge base into a beginner guide, professional guide, slide deck, or cheat sheet — PDF preferred — and have each artifact independently reviewed in a fresh context. Use when the user asks to assemble research into a document, guide, handout, cheat sheet, slides or a deck, or to make a knowledge base readable or presentable.
---

# Research outputs

A knowledge base answers the research question. An output makes that answer work for a
particular reader in a particular situation. They are different artefacts: pasting
`knowledge-base/index.md` into a renderer does not make a guide.

## Preconditions

Read the topic's root `index.md`, the research plan and `knowledge-base/index.md`
first. If the KB is `partial` or `contested`, say so and write the output around the
uncertainty — never smooth it into false confidence. If there are no source notes, stop:
this is a writing task, not a research task.

Derive every claim from the KB and its notes. If the output needs a fact the KB does not
hold, either research it properly and file the note, or leave it out with a stated gap.
Do not invent to fill a page. Shape the artifact around the reader's questions, not
around the order of the source notes; the notes are evidence, not an outline.

## Artifact brief

Before drafting, write `output/<artifact>.brief.md` from `templates/brief.md`. It is the
contract with the reader and with the designer:

- audience and what they must be able to do afterwards;
- format, page or slide budget, and reading context;
- sections and their page allocation;
- tone and register, terminology, banned phrases;
- visual direction: theme, type, colour, cover, icons, diagrams;
- must include and must avoid;
- review gates and who approves.

If the user changes the direction, update the brief and the research log. Do not restyle
the artifact from scratch.

## Contract

- **Write:** `research/<topic>/output/` only. Never render into the project root.
- **Keep the Markdown.** The rendered file is disposable; the Markdown is the editable
  source. Re-render after edits; never hand-patch a PDF.
- **Write a sidecar source map** at `output/<artifact>.sources.md` from
  `templates/sources.md`: the audience, the artifact paths, and the source-note IDs the
  artifact uses. It is not rendered, and it is the reviewer's map from a claim back to its
  evidence.
- **Name by type, not date:** `beginner-guide`, `professional-guide`, `slides`,
  `cheat-sheet`. The date belongs on the title page.
- **One artifact per request.** Ask which one the reader needs. Producing all four
  because you can is how they all become mediocre.
- **PDF is the default for guides and cheat sheets.** For slides, use `.pptx` when speaker
  notes or editing matter, and `.pdf` for a handout or when PDF was requested. Do not
  produce both unless asked.

## Pick the artifact

| Request | Artifact | Shape |
| --- | --- | --- |
| "Explain this to a newcomer" | Beginner guide | 8–20 pages, 3,000–6,000 words: terms, mental model, one worked example, checklist |
| "Give me the professional view" | Professional guide | 10–30 pages, 5,000–9,000 words: decision rules, comparisons, trade-offs, failure modes, citations |
| "Present this to a meeting" | Slides | 10–20 slides: one claim per slide, speaker notes, source and date on the slide |
| "One page I can keep next to me" | Cheat sheet | 1–2 pages, 600–900 words: dense reference, tables, thresholds, commands, decision rules |

### Beginner guide

Assume no background, but do not condescend. Open with who it is for and what they will
be able to do. Define each term the first time it appears, using the field's own
vocabulary. Give one fully worked example with real values. Put a short "what to check
before you start" list near the front and a one-page recap at the end. Move caveats into
a "common mistakes" section instead of interrupting every paragraph.

Use `pdf-builder`. Number sections when the guide exceeds six pages.

### Professional guide

Assume the reader knows the vocabulary and wants the decision. Lead with the answer.
Then cover the options, the criteria that separate them, the trade-offs, and the failure
modes. Use comparison tables, but keep them narrow enough to read. Quote numbers with
their unit, base, year and definition. Cite the source note or the primary source inline
in a compact form, and put the full reference list at the end. Say which parts are
contested and which are settled by a single source.

Use `pdf-builder`.

### Slides

A deck is an argument at speaking speed: one claim per slide, the evidence in the notes.
Title slides with the claim, not the topic. Six bullets maximum, twelve words maximum.
Put the number's source and date on the slide, not only in the speaker notes. Open with
the conclusion; executives leave after slide three.

Use `presentation-builder`. Show the slide titles as a list first — that is the story.
Default to `.pptx` when the deck will be presented with speaker notes; use `.pdf` for a
handout or when PDF was requested. Ask if it is unclear.

### Cheat sheet

One or two pages, built for the wall or the second monitor. No narrative. Use tables,
short commands, thresholds, decision rules and the three URLs worth keeping. Group by
task, not by source. Keep the type small but legible (9–10 pt), and do not shrink below
that to fit more in — cut instead. Every entry must be usable without the guide.

Use `pdf-builder`; a single page is a success, not a failure. The
`--font-size 9 --margin 15` options suit a dense one-pager.

## Length budgets

Count words before rendering. If the draft is over, cut sections; do not shrink the type
below 9 pt or remove the source map.

| Artifact | Words | Pages / slides | If over |
| --- | ---: | ---: | --- |
| Beginner guide | 3,000–6,000 | 8–20 | Cut background and history, keep the worked example |
| Professional guide | 5,000–9,000 | 10–30 | Move detail into a table or an appendix |
| Slides | — | 10–20 | Split a slide or cut a supporting claim |
| Cheat sheet | 600–900 | 1–2 | Drop the full recipe, regional list or narrative aside |

A cheat sheet is a reference card, not a mini-guide. If it needs a third page, the
selection is wrong, not the font.

## Render

Load `pdf-builder` or `presentation-builder` and follow its quickstart. The only changes
are the paths: the Markdown input is `output/<artifact>.md`, and `-o` points at
`output/<artifact>.pdf`. For slides, use the presentation renderer the same way. Run the
renderer from the builder skill's directory so its bundled script resolves. Image paths
are relative to the Markdown file, so a shared figure lives in
`knowledge-base/assets/` and is referenced as `../knowledge-base/assets/<name>.png`.

For a human in the loop, show the outline (headings only) or the slide titles and get
agreement before rendering. Restructuring an outline is free; restructuring a PDF is not.

Before you call the render done, open it and check the first page, the widest table, any
figure, and the page count. A renderer warning about clipped text is a blocker, not a
note.

## Artifact QA

Run these checks after rendering and before the independent review:

- **Budget:** page or slide count is inside the brief. If not, revise the outline or
  cut; do not shrink the type.
- **Location:** source, PDF, source map and brief all live in
  `research/<topic>/output/`.
- **Typography:** no serif below display sizes; body and table text at or above the
  agreed minimum; short display blocks have an even rag.
- **Structure:** contents page resolves; headings are in order; no blank or orphan
  pages; tables do not break their header.
- **Space:** diagrams have clear space above and below and do not collide with the
  folio; tables use hairlines rather than frames.
- **Icons:** large enough to read (10–22 mm), consistent stroke, inline SVG, no icon
  fonts, attribution recorded.
- **Claims:** every load-bearing claim still traces to a source note after the copy
  edit.

A failed check is a blocker or a documented limitation, not a note in the margin.

## Review before delivery

Every artifact gets an independent review, in a fresh context, before you show it to the
user. The writer's context is the worst place to catch the writer's assumptions.

1. Spawn `research-reviewer`, one per artifact, in parallel when there are several.
2. Give it **paths**, not a summary of your intent:
   - the rendered artifact and its Markdown source;
   - the sidecar source map `output/<artifact>.sources.md`;
   - the topic root `index.md`, the research plan and `knowledge-base/index.md`;
   - at most 8 source notes, chosen from the source map.
3. Apply the findings to the Markdown, then re-render. Do not edit the PDF.
4. Write the reviewer's report to `output/<artifact>.review.md` from
   `templates/review.md`, with the date and the verdict. That file is the audit trail;
   keep it.
5. Add a row to the root index's **Deliverables** table with the artifact, its path, and
   the review.
6. A `blocker` finding gets a second fresh review after the fix. Minor findings do not.

Do not ask the reviewer to fix, research, or rewrite. Its job is to find what is
unsupported, missing, or misleading. If it returns `BLOCKED`, supply the missing path and
run it again.

If the reviewer cannot run — provider limit, missing tool, nested-subagent restriction —
write `output/<artifact>.review.md` with:

```
## Verdict
NOT RUN — <the reason>
```

Then return `Review: NOT RUN — output/<artifact>.review.md`. An unreviewed artifact can
still be handed over if the user accepts it, but it must be labelled as unreviewed.

## Before you report

- [ ] `output/<artifact>.brief.md` exists and still matches the artifact.
- [ ] The Markdown is the source of truth; the PDF/PPTX was re-rendered from it.
- [ ] The page or slide count is inside the brief and the budget above.
- [ ] The title page has the title, audience and date.
- [ ] `output/<artifact>.sources.md` lists the notes used and the brief coverage.
- [ ] `output/<artifact>.review.md` exists and carries a verdict, or says `NOT RUN`.
- [ ] The root index **Deliverables** table has a row for the artifact.
- [ ] Every claim that matters traces to a source note.

## Output contract

Report:

```
## Output complete
Artifact: research/<topic>/output/<artifact>.pdf | .pptx
Source: research/<topic>/output/<artifact>.md
Brief: research/<topic>/output/<artifact>.brief.md
Source map: research/<topic>/output/<artifact>.sources.md
Length: <n> pages | <n> slides (budget <n>)
Review: PASS | PASS AFTER FIXES | NOT RUN — output/<artifact>.review.md
Open gaps: <what the artifact deliberately does not claim>
```

## Ground rules

- Never publish a claim the KB does not support. A citation in the guide must trace to a
  source note.
- Never hide a `contested` status to make the document read better.
- Never hand-edit the rendered file. Re-render from Markdown.
- Never render into the project root; the artifact and its sidecars belong in `output/`.
- Never claim an artifact was reviewed unless `output/<artifact>.review.md` exists.
- Do not produce a deck from a KB that would not support a one-page brief.
