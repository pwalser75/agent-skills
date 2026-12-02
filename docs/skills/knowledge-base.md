# `knowledge-base`

**Type:** skill · **Requires:** nothing

## What it is

The storage contract for research: one topic directory with an intake index, a
knowledge-base folder holding the answer, one digest per source, pristine raw material, an
open-questions log, and an output folder for derived documents.

Its purpose is survivability. A conversation ends, a context window is compacted, a
colleague takes over — the knowledge base is what makes the work outlive all three. The
test it is designed against: delete `knowledge-base/index.md`, read only the source
notes, and you should be able to rewrite an equivalent index.

## When it triggers

- Starting research that will outlast one session.
- Resuming a topic that already has notes.
- Being handed "here's what I found" and needing to make it reusable.
- Reconciling contradictory sources.
- Producing a deliverable that must cite its evidence (PDF, deck, report).

It should **not** fire for a quick answer you will not need again — a knowledge base for a
single fact is overhead.

## How to use it

The skill is loaded by `researcher` automatically. On its own:

```
@knowledge-base set up research/kubernetes-cost-tuning with an intake index
asking: which knobs actually save money, and by how much?
```

Then feed it material:

```
@knowledge-base ingest https://... into that topic — it's a vendor benchmark,
so grade it appropriately.
```

Direct questions it answers well:

| Ask | Gets you |
| --- | --- |
| "Set up a topic for X" | Root index, knowledge-base folder, questions file, source register |
| "Ingest this source" | One source note with frontmatter, grade, provenance |
| "What's still open?" | A read of `questions.md` plus mismatches with the KB index |
| "Reconcile these two" | A conflict section, not an average |
| "What changed since March?" | Superseded claims, dated updates |
| "Turn this into a guide" | Hands off to `research-outputs`; the KB is not rewritten |

## What it produces

```
research/<topic-slug>/
├── index.md                  request, scope, aspects, reference material, decisions
├── STATUS.md                 state, round, sources, next step
├── run.json                  state, answer, budget, rounds, grades, open gaps
├── process/                  plan, round reports, decision log
│   ├── plan.md
│   ├── round-01-overview.md
│   ├── round-02-aspects.md
│   ├── round-03-cross-cutting.md
│   ├── round-04-gap-follow-up.md
│   └── research-log.md
├── knowledge-base/           product: the maintained knowledge
│   ├── index.md              the answer: draft after Round 1, rewritten last
│   ├── questions.md          must-answer, round index, dead ends
│   ├── <aspect>.md           synthesis per deep aspect
│   ├── sources/
│   │   ├── index.md          source register: publisher, grade, date
│   │   ├── <source-slug>.md  frontmatter + summary + key points + analysis
│   │   └── raw/              user files and dated web excerpts, never edited
│   └── assets/               images, diagrams, data files
└── output/                   rendered guides, decks, cheat sheets, reviews
```

## Budget, status and readability

- Two independent sources per must-answer question, four maximum; 8–12 sources for a
  `standard` run. The third source is worth opening only when it contradicts, adds a
  number, or is more authoritative.
- `process/plan.md` holds the aspects and completion criteria; `process/` is
  the chronological process record and `knowledge-base/` is the current knowledge. Do not
  let either become a copy of the other.
- Artifact count is proportional to the answer. At `quick` depth that is the plan, one or
  two round reports, the two indexes, `questions.md`, the source notes and the
  checkpoint. Aspect documents are written only when a slice has its own contested
  argument or the index would exceed its readability budget.
- `knowledge-base/index.md` is **800–1,500 words** of complete sentences, with a 3–5
  sentence **Bottom line** and at most two citations per sentence. Dense tables belong in
  aspect notes.
- `STATUS.md` is updated after every round. It is the first file a successor reads.
- A provisional answer is mandatory after Round 1, even if thin. A run must not end with
  notes and no index.
- Save a dated raw excerpt for every cited web source and set `raw_file` in the note. A
  changed page gets a new dated file; raw material is never edited.

## Files

| File | When to read it |
| --- | --- |
| `skills/knowledge-base/SKILL.md` | Always, when the skill loads |
| `skills/knowledge-base/references/kb-schema.md` | Adding a note type, or a field is unclear |
| `skills/knowledge-base/templates/topic.md` | Starting a topic |
| `skills/knowledge-base/templates/note.md` | Ingesting a source |
| `skills/knowledge-base/templates/aspect.md` | Writing an aspect synthesis |
| `skills/knowledge-base/templates/kb-index.md` | Writing the KB index |
| `skills/knowledge-base/templates/round.md` | Writing a round report |
| `skills/knowledge-base/templates/research-log.md` | Recording a decision or change |
| `skills/knowledge-base/templates/status.md` | Updating the run checkpoint |
| `skills/knowledge-base/templates/run.json` | Writing the machine-readable state |

## Migrating an older topic

The pre-0.6 layout (`brief.md`, `notes/`, `sources/`, `deliverables/`) still works as
material, but it is not the current contract. Move it once: `brief.md` becomes
`index.md`, notes become `knowledge-base/sources/`, raw material goes to
`knowledge-base/sources/raw/`, and deliverables go to `output/`. Then write the KB index
from the notes. Do not rename the topic.

## Limitations

- **It is conventions, not software.** Nothing enforces the schema except the agent's
  adherence. If you need guarantees, point the linter at `research/` too.
- **It does not solve merge conflicts.** Two people editing `index.md` will conflict;
  source notes are safer to parallelise because they are per source.
- **Superseding is manual.** The skill instructs the agent to retire claims with a date;
  it cannot detect that a claim went stale.
- **No search.** There is no index engine — the agent greps, and the index is what keeps
  that cheap. A topic with 200 source notes needs a real tool.
- **Budgets are conventions, not enforcement.** The agent counts rounds and sources; it
  cannot see live token cost. A budget can still be overrun by a bad decision.
- **A provisional answer may be thin.** That is deliberate, but it is not the final
  synthesis.
- **Slugs are forever.** Renaming a topic or source ID breaks provenance links, which is
  the one thing the whole structure exists to protect.
- **It does not review outputs.** That is `research-outputs` and `research-reviewer`.

## The rules worth remembering

| Rule | Why |
| --- | --- |
| Two indexes, two jobs | The intake record and the answer drift into copies otherwise |
| A provisional answer after Round 1 | A budget or provider failure must still leave an answer |
| One note per source | A note without its source is an unverifiable claim |
| Raw stays raw | Editing sources destroys auditability |
| Snapshot every cited web source | Link rot makes an unsaved claim unauditable |
| Every KB claim traces to a note | Otherwise it is an inference dressed as a fact |
| Separate fact / inference / opinion | Inference must not inherit authority |
| Two sources per question, four max | More notes are not a better answer |
| Write for a stranger | A citation-dense index is structurally complete and unreadable |
| Supersede, never overwrite | Silent rewrites make the base look always-right |
| Record dead ends | Saves the next session an hour and prevents repeat searches |
