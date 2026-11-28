# `knowledge-base`

**Type:** skill · **Requires:** nothing

## What it is

The storage contract for research: a topic directory with a standalone index, one
digest per source, pristine raw material, and an open-questions log.

Its purpose is survivability. A conversation ends, a context window is compacted, a
colleague takes over — the knowledge base is what makes the work outlive all three.
The test it is designed against: delete `index.md`, read only the notes, and you
should be able to rewrite an equivalent index.

## When it triggers

- Starting research that will outlast one session.
- Resuming a topic that already has notes.
- Being handed "here's what I found" and needing to make it reusable.
- Reconciling contradictory sources.
- Producing a deliverable that must cite its evidence (PDF, deck, report).

It should **not** fire for a quick answer you will not need again — a knowledge base
for a single fact is overhead.

## How to use it

The skill is loaded by `researcher` automatically. On its own:

```
@knowledge-base set up research/kubernetes-cost-tuning with a brief
answering: which knobs actually save money, and by how much?
```

Then feed it material:

```
@knowledge-base ingest https://... into that topic — it's a vendor benchmark,
so grade it appropriately.
```

Direct questions it answers well:

| Ask | Gets you |
| --- | --- |
| "Set up a topic for X" | Directory, brief, index skeleton, questions file |
| "Ingest this source" | One note with frontmatter, grade, provenance |
| "What's still open?" | Read of `questions.md` plus mismatches with `index.md` |
| "Reconcile these two" | A conflict section, not an average |
| "What changed since March?" | Superseded claims, dated updates |

## What it produces

```
research/<topic-slug>/
├── brief.md        what was asked, by whom, with which constraints
├── index.md        the answer: confidence, gaps, reading path
├── questions.md    must-answer, nice-to-have, dead ends
├── notes/
│   └── <source-slug>.md      frontmatter + summary + key points + analysis
├── sources/
│   └── <source-slug>.<ext>   raw, never edited
└── deliverables/   rendered guides and decks
```

## Files

| File | When to read it |
| --- | --- |
| `skills/knowledge-base/SKILL.md` | Always, when the skill loads |
| `skills/knowledge-base/references/kb-schema.md` | Adding a note type, or a field is unclear |
| `skills/knowledge-base/templates/brief.md` | Starting a topic |
| `skills/knowledge-base/templates/note.md` | Ingesting a source |
| `skills/knowledge-base/templates/topic-index.md` | Writing the index |

## Limitations

- **It is conventions, not software.** Nothing enforces the schema except the agent's
  adherence. If you need guarantees, point the linter at `research/` too.
- **It does not solve merge conflicts.** Two people editing `index.md` will conflict;
  notes are safer to parallelise because they are per source.
- **Superseding is manual.** The skill instructs the agent to retire claims with a
  date; it cannot detect that a claim went stale.
- **No search.** There is no index engine — the agent greps, and `index.md` is what
  keeps that cheap. A topic with 200 notes needs a real tool.
- **Slugs are forever.** Renaming a topic or note ID breaks provenance links, which
  is the one thing the whole structure exists to protect.

## The rules worth remembering

| Rule | Why |
| --- | --- |
| One note per source | A note without its source is an unverifiable claim |
| Raw stays raw | Editing sources destroys auditability |
| Every index claim traces to a note | Otherwise it is an inference dressed as a fact |
| Separate fact / inference / opinion | Inference must not inherit authority |
| Supersede, never overwrite | Silent rewrites make the base look always-right |
| Record dead ends | Saves the next session an hour and prevents repeat searches |
