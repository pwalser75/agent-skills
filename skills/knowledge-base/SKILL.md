---
name: Knowledge Base
description: Structure research so it survives the session — a topic directory with a standalone index, one digest note per source, pristine raw sources, and an open-questions log. Use whenever findings must be reused later, handed to someone else, grown over multiple sessions, or cited in a deliverable. Also use it before starting a second research session on a topic that already has notes, and when reconciling contradictory sources.
---

# Knowledge base

A research session produces two things: an answer, and the evidence behind it. The
answer is cheap to regenerate and the evidence is not. This skill is about keeping
the evidence in a shape that a future reader — or a future agent with no memory of
this session — can pick up and extend.

The test of a good knowledge base is that someone can delete `index.md`, read the
notes alone, and rewrite an equivalent index.

## Layout

```
research/<topic-slug>/
├── brief.md        # what was asked, by whom, with which constraints
├── index.md        # the answer; entry point; written last
├── questions.md    # sub-questions, status, dead ends
├── notes/          # one digest per source
│   └── <source-slug>.md
├── sources/        # raw material, never edited
│   └── <source-slug>.<ext>
└── deliverables/   # rendered PDFs and decks, regenerable
```

`<topic-slug>` is lowercase kebab-case and stable for the life of the topic. Never
rename it — links in `notes/` and in other topics break, and a renamed topic looks
like a new one to every tool.

Start with `templates/brief.md`, `templates/note.md` and `templates/topic-index.md`.
The full field-by-field spec is in `references/kb-schema.md`; read it when adding a
new note type or when a field's meaning is unclear.

## The five files

| File | Question it answers | Written |
| --- | --- | --- |
| `brief.md` | What did we set out to learn, and within what limits? | First, once |
| `questions.md` | What is still open, and what is settled? | Continuously |
| `notes/<slug>.md` | What does this one source say? | On ingestion |
| `index.md` | What is the answer, and how sure are we? | Last, rewritten |
| `deliverables/` | The same answer, shaped for an audience | On request |

`index.md` is not a summary of `notes/`. It is an argument built from them, and it
must stand alone: a reader who never opens `notes/` should still get the answer,
the confidence, and the gaps.

## Rules that carry the value

**One note per source, not per finding.** A note without its source is an
unverifiable claim wearing a filename. If two sources say the same thing, that is
two notes and one line in `index.md` saying "confirmed by two independent sources".

**Raw stays raw.** Never edit anything in `sources/`. If a page changed, fetch it
again under a dated filename (`<slug>-2026-03-14.md`) so the diff is visible. Edits
to raw material destroy the only thing that makes the digest auditable.

**Every claim in `index.md` traces to a note ID.** If it cannot, it is either your
inference — mark it as such — or it does not belong in the index yet.

**Separate fact, inference, opinion.** Notes record what the source says. Inferences
across sources go in the note's `## Analysis` section, clearly labelled, or directly
into `index.md` with the notes they rest on listed. An inference must not inherit
the authority of its inputs.

**Date everything that can go stale.** Publication date, access date, and for
anything regulatory or versioned, the version the claim applies to. "According to
the docs" without a version is a claim about yesterday's docs.

**Record dead ends in `questions.md`.** "No public data on X; checked EUR-Lex, the
ESAs, and three industry surveys" is a result. It saves the next session an hour
and prevents the same empty search being run again.

**Supersede, do not overwrite.** When new evidence contradicts a note, add a dated
`## Update` section and move the disproven claim to `## Retired` with one line on
why. Silent rewrites make the base look like it was always right, which is exactly
the failure mode a knowledge base exists to prevent.

## Digesting without losing meaning

- Paraphrase by default. Quote only when the wording carries the meaning — a legal
  phrase, a formal definition, a number in context — and keep it under 25 words
  with a locator.
- Keep numbers exactly as published, with unit, base, year and definition. A
  percentage without its base is worse than no number.
- Preserve the source's uncertainty. "May", "is expected to", "in preliminary
  findings" are content, not style; flattening them into "will" is a fabrication.
- Do not import the source's framing into your note's title. Title notes by what
  they establish, not by the headline the publisher chose.
- If a note is longer than the source it summarises, you are copying.

## When to split or merge topics

Split when the sub-questions stop sharing sources — that is the signal you have two
topics. Merge when two topics' notes cite the same documents repeatedly. Do not
create a topic per session; the topic is the subject, not the sitting.

## Anti-patterns

| Smell | Why it hurts |
| --- | --- |
| `notes/` full of pasted articles | No digest happened; the reader must re-read everything |
| An index with no citations | Unfalsifiable; indistinguishable from a plausible guess |
| A note with no URL or access date | Cannot be rechecked or dated |
| Contradictions averaged into one claim | Fabricates a consensus that does not exist |
| A `README.md` instead of `index.md` | Not the convention; tools and readers look for the index |
| Renaming or reorganising a topic mid-project | Breaks provenance links across notes |
