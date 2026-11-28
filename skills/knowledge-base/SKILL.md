---
name: Knowledge Base
description: Structure research so it survives the session — one topic directory with an intake index, a knowledge-base folder holding the answer, source notes, resources and open questions, and an output folder. Use whenever findings must be reused later, handed to someone else, grown over multiple sessions, or turned into a cited document. Also use it before a second research session on an existing topic, and when reconciling contradictory sources.
---

# Knowledge base

A research session produces two things: a record of what was asked, and the evidence
that answers it. The record is cheap; the evidence is not. This skill keeps both in a
shape a future reader — or a future agent with no memory of this session — can pick up
and extend.

The test of a good knowledge base: delete `knowledge-base/index.md`, read the source
notes, and rewrite an equivalent index. If you cannot, the index is carrying reasoning
the notes should hold.

## Layout

```
research/<topic-slug>/
├── index.md                  # intake: request, scope, aspects, decisions
├── knowledge-base/
│   ├── index.md              # the answer; entry point; written last
│   ├── questions.md          # must-answer, round log, dead ends
│   ├── <aspect>.md           # one synthesis per deep aspect
│   ├── sources/
│   │   ├── index.md          # source register: publisher, grade, date
│   │   ├── <source-slug>.md  # one digest per source
│   │   └── raw/              # user files and snapshots, never edited
│   └── assets/               # images, diagrams, data files
└── output/
    ├── <artifact>.md         # editable source
    ├── <artifact>.pdf        # rendered
    ├── <artifact>.sources.md # audience + source-note map
    └── <artifact>.review.md  # independent review
```

`<topic-slug>` is lowercase kebab-case and stable for the life of the topic. Never
rename it — links in notes and in other topics break, and a renamed topic looks like a
new one to every tool.

`research/` sits at the project root: the current working directory, or the git top level
when you are inside a repository. It never goes inside the skill collection.

Start with `templates/topic.md`, `templates/kb-index.md`, `templates/note.md` and
`templates/aspect.md`. The field-by-field spec is in `references/kb-schema.md`; read it
when adding a note type or when a field's meaning is unclear.

## Two indexes, two jobs

The most common failure is letting the two indexes drift into copies of each other.

| File | Question it answers | Written |
| --- | --- | --- |
| `index.md` | What did we set out to learn, and what did we agree? | First, then updated at each decision |
| `knowledge-base/index.md` | What is the answer, and how sure are we? | Last, rewritten |
| `knowledge-base/questions.md` | What is still open, and what is settled? | Continuously |
| `knowledge-base/sources/<slug>.md` | What does this one source say? | On ingestion |
| `knowledge-base/<aspect>.md` | What do we know about one slice? | After its source notes exist |
| `output/` | The same answer, shaped for one audience | On request |

The root index is a conversation record. It holds the initial prompt, the clarification
answers, the scope, the aspects chosen for depth, reference material, and decisions. It is
not the place for findings.

`knowledge-base/index.md` is not a summary of the source notes. It is an argument built
from them, and it must stand alone: a reader who never opens a note should still get
the answer, the confidence, and the gaps.

## Rules that carry the value

**One note per source, not per finding.** A note without its source is an unverifiable
claim wearing a filename. If two sources say the same thing, that is two notes and one
line in the index saying "confirmed by two independent sources".

**Raw stays raw.** Never edit anything in `sources/raw/`. If a provided file changes,
store the new version under a dated filename so the diff is visible. Editing raw
material destroys the only thing that makes the digest auditable.

**Every claim in `knowledge-base/index.md` traces to a note.** If it cannot, it is
either your inference — mark it as such — or it does not belong in the index yet.

**Separate fact, inference, opinion.** Notes record what the source says. Inferences
across sources go in the note's `## Analysis` section, clearly labelled, or directly
into an aspect note with the notes they rest on listed. An inference must not inherit
the authority of its inputs.

**Date everything that can go stale.** Publication date, access date, and for anything
regulatory or versioned, the version the claim applies to. "According to the docs"
without a version is a claim about yesterday's docs.

**Record dead ends in `questions.md`.** "No public data on X; checked EUR-Lex, the ESAs,
and three industry surveys" is a result. It saves the next session an hour and stops
the same empty search being run again.

**Supersede, do not overwrite.** When new evidence contradicts a note, add a dated
`## Update` section and move the disproven claim to `## Retired` with one line on why.
Silent rewrites make the base look like it was always right, which is exactly the
failure mode a knowledge base exists to prevent.

## Digesting without losing meaning

- Paraphrase by default. Quote only when the wording carries the meaning — a legal
  phrase, a formal definition, a number in context — and keep it under 25 words with a
  locator.
- Keep numbers exactly as published, with unit, base, year and definition. A percentage
  without its base is worse than no number.
- Preserve the source's uncertainty. "May", "is expected to", "in preliminary findings"
  are content, not style; flattening them into "will" is a fabrication.
- Do not import the source's framing into your note's title. Title notes by what they
  establish, not by the headline the publisher chose.
- If a note is longer than the source it summarises, you are copying.

## Resuming a topic

Read in this order, and do not re-search a settled question before checking its date:

1. `index.md` — what was asked and agreed.
2. `knowledge-base/index.md` — the current answer and its status.
3. `knowledge-base/questions.md` — what is open, and what already failed.
4. The two or three most load-bearing source notes.

Then decide: extend the evidence, challenge a claim, or produce an output. Do not
create a new topic for a new session on the same subject.

## Migrating an older topic

If a topic still has the old layout — `brief.md`, `notes/`, `sources/`,
`deliverables/` — move it once, before continuing:

1. `brief.md` becomes the root `index.md`.
2. Create `knowledge-base/`; move `notes/*` to `knowledge-base/sources/*`, raw material
   to `knowledge-base/sources/raw/`, and `deliverables/*` to `output/`.
3. Write `knowledge-base/index.md` from the notes, and link it from the root index.

Never rename the topic. Migrate, then continue in the new layout.

## When to split or merge topics

Split when the sub-questions stop sharing sources — that is the signal you have two
topics. Merge when two topics' notes cite the same documents repeatedly. Do not create
a topic per session; the topic is the subject, not the sitting.

## Outputs

Outputs are derived from the knowledge base, never re-researched. Load the
`research-outputs` skill for the four artifact types, the naming contract, and the
fresh-context review loop. Keep the editable Markdown beside the rendered file, and
record the reviewer's verdict in `output/<artifact>.review.md`.

## Anti-patterns

| Smell | Why it hurts |
| --- | --- |
| The root index contains the findings | Two indexes drift; nobody knows which is current |
| `sources/` full of pasted articles | No digest happened; the reader must re-read everything |
| An index with no citations | Unfalsifiable; indistinguishable from a plausible guess |
| A note with no URL or access date | Cannot be rechecked or dated |
| Contradictions averaged into one claim | Fabricates a consensus that does not exist |
| `raw/` edited in place | Destroys the audit trail the note depends on |
| A hand-patched PDF | Source and artifact diverge within a week |
| A topic per session | Splinters provenance across directories |
