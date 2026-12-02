---
name: Knowledge Base
description: Structure research so it survives the session — a topic directory with an intake record, a written plan, chronological round reports, one digest per source with pristine raw excerpts, a knowledge-base index that answers the questions, and a resumable checkpoint. Use when starting a topic that will outlast one session, resuming or extending existing research, ingesting a source, reconciling contradictory notes, or preparing a knowledge base a document must cite.
---

# Knowledge base

A research session produces two things: a record of what was asked and done, and the
evidence that answers it. The record is cheap; the evidence is not. This skill keeps
both in a shape a future reader — or a future agent with no memory of this session — can
pick up and extend.

The test of a good knowledge base: delete `knowledge-base/index.md`, read the source
notes, and rewrite an equivalent index. If you cannot, the index is carrying reasoning
the notes should hold.

## Layout

```
research/<topic-slug>/
├── index.md                  # intake: request, scope, aspects, decisions
├── STATUS.md                 # checkpoint: state, round, sources, next step
├── run.json                  # machine summary: state, answer, budget, rounds, grades
├── process/                  # chronological process record
│   ├── plan.md               # aspects, questions, depth, completion criteria
│   ├── round-01-overview.md
│   ├── round-02-aspects.md
│   ├── round-03-cross-cutting.md
│   ├── round-04-gap-follow-up.md
│   └── research-log.md       # decisions and changes, append-only
├── knowledge-base/           # product — concept-oriented
│   ├── index.md              # the answer; draft after Round 1, rewritten last
│   ├── questions.md          # must-answer, round index, dead ends
│   ├── <aspect>.md           # one synthesis per deep aspect
│   ├── sources/
│   │   ├── index.md          # source register: publisher, grade, date
│   │   ├── <source-slug>.md  # one digest per source
│   │   └── raw/              # user files and dated web excerpts, never edited
│   └── assets/               # images, diagrams, data files
└── output/                   # derived artifacts, source maps and reviews
```

`<topic-slug>` is lowercase kebab-case and stable for the life of the topic. Never
rename it — links in notes and in other topics break, and a renamed topic looks like a
new one to every tool.

`research/` sits at the project root: the current working directory, or the git top
level when you are inside a repository. It never goes inside the skill collection. The
project root is not itself a topic: the topic is always `research/<topic-slug>/`.

Start from the templates in `templates/`: `topic.md`, `status.md`, `run.json`,
`kb-index.md`, `note.md`, `aspect.md`, `round.md` and `research-log.md`. The plan
template belongs to the `research-planning` skill. The field-by-field spec is in
`references/kb-schema.md`; read it when adding a note type or when a field's meaning is
unclear.

## Process is not knowledge

The most common structural failure is turning the knowledge base into a diary, or the
diary into a second knowledge base.

- `process/` is the process record: what was planned, what was searched in each round,
  what changed, what was decided. It is chronological and never rewritten.
- `knowledge-base/` is the product: what is known now, in whatever order makes the topic
  understandable. It is concept-oriented and rewritten as evidence arrives.
- `process/research-log.md` records decisions and changes of state (scope changed, a
  claim retired, a source superseded). The round reports record what one pass
  investigated and found; the log records why the base is the way it is.

A round report may be wrong tomorrow. A knowledge document must be right today.

## Two indexes, two jobs

The second most common failure is letting the two indexes drift into copies of each
other.

| File | Question it answers | Written |
| --- | --- | --- |
| `index.md` | What did we set out to learn, and what did we agree? | After the first answer, updated at each decision |
| `knowledge-base/index.md` | What is the answer, and how sure are we? | Draft after Round 1, rewritten last |
| `knowledge-base/questions.md` | What is still open, and what is settled? | Continuously |
| `knowledge-base/sources/<slug>.md` | What does this one source say? | On ingestion |
| `knowledge-base/<aspect>.md` | What do we know about one slice? | After its source notes exist |
| `process/plan.md` | What are we doing, and when are we done? | At intake, revised honestly |
| `STATUS.md` | Where did the run stop, and what is next? | After every round |
| `run.json` | How much did this run cost, and what state is it in? | At each round and at the end |
| `output/` | The same answer, shaped for one audience | On request |

The root index is a conversation record. It holds the initial prompt, the clarification
answers, the scope, the aspects chosen for depth, reference material, and decisions. It
is not the place for findings.

`knowledge-base/index.md` is not a summary of the source notes. It is an argument built
from them, and it must stand alone: a reader who never opens a note should still get the
answer, the confidence, and the gaps.

## Rules that carry the value

**A provisional answer is mandatory.** After Round 1, write `knowledge-base/index.md`
with `Status: draft`, even if the answer is thin. Rewrite it after every round. The final
run must never end with only a pile of source notes: a budget or provider failure should
still leave the best answer you had.

**Write for a stranger.** `knowledge-base/index.md` is 800–1,500 words of complete
sentences, not a citation-dense outline. Open with a 3–5 sentence **Bottom line**, then
answer each question in one short paragraph, then confidence and gaps. Put dense tables
and nuance in aspect notes. Keep citations to at most two per sentence, using note IDs
rather than full paths. A reader who knows nothing about the topic should be able to
follow it.

**Budget the evidence.** Two independent sources per must-answer question, four at most;
8–12 sources for a `standard` run. The third source is worth opening only when it
contradicts, adds a number, or is more authoritative. More notes are not a better answer.

**Snapshot what you cite.** For every cited web source, save a dated excerpt to
`sources/raw/<slug>-YYYY-MM-DD.md` with the URL, access date and locator, and set
`raw_file` in the note. User-provided files are copied in full. Raw material is never
edited; a changed page gets a new dated file.

**Primary over commentary.** Wikipedia, forums and vendor blogs may define terms or point
to sources. They are not the sole source for a ratio, temperature, price, safety claim or
legal obligation. Use `source-evaluation` for the grade.

**Status is a file.** `STATUS.md` says where the run is and what comes next. Update it
after every round, not only when something goes wrong. A future session reads it before
reading the notes. `run.json` is the same information in a form a script can read; keep
the two consistent. `State` and `Answer` are separate: a finished run is
`State: complete` with `Answer: answered`, `partial` or `contested`.

**One note per source, not per finding.** A note without its source is an unverifiable
claim wearing a filename. If two sources say the same thing, that is two notes and one
line in the index saying "confirmed by two independent sources".

**Create only what carries information.** The plan, the two indexes, `questions.md`, the
source notes and the checkpoint are mandatory. Aspect documents are not: write one only
when a slice has its own contested argument, or when the index would exceed its
readability budget. At `quick` depth the index is usually the only knowledge document.
A 600-word answer split into three restating files is ceremony, not structure.

**Raw stays raw.** Never edit anything in `sources/raw/`. If a provided file changes,
store the new version under a dated filename so the diff is visible. Editing raw material
destroys the only thing that makes the digest auditable.

**Every claim in `knowledge-base/index.md` traces to a note.** If it cannot, it is either
your inference — mark it as such — or it does not belong in the index yet.

**Separate fact, inference, opinion.** Notes record what the source says. Inferences
across sources go in the note's `## Analysis` section, clearly labelled, or directly into
an aspect note with the notes they rest on listed. An inference must not inherit the
authority of its inputs.

**Date everything that can go stale.** Publication date, access date, and for anything
regulatory or versioned, the version the claim applies to. "According to the docs"
without a version is a claim about yesterday's docs.

**Record dead ends in `questions.md`.** "No public data on X; checked EUR-Lex, the ESAs,
and three industry surveys" is a result. It saves the next session an hour and stops the
same empty search being run again.

**Supersede, do not overwrite.** When new evidence contradicts a note, add a dated
`## Update` section and move the disproven claim to `## Retired` with one line on why.
Silent rewrites make the base look like it was always right, which is exactly the failure
mode a knowledge base exists to prevent.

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
2. `STATUS.md` — where the last run stopped and what is next.
3. `process/plan.md` — the aspects and the completion criteria.
4. `knowledge-base/index.md` — the current answer and its status.
5. `knowledge-base/questions.md` — what is open, and what already failed.
6. The two or three most load-bearing source notes.

Then decide: extend the evidence, challenge a claim, or produce an output. Do not create
a new topic for a new session on the same subject.

## Migrating an older topic

If a topic still has an old layout — `brief.md`, `notes/`, `sources/`,
`deliverables/` — move it once, before continuing:

1. `brief.md` becomes the root `index.md`.
2. Create `knowledge-base/`; move `notes/*` to `knowledge-base/sources/*`, raw material
   to `knowledge-base/sources/raw/`, and `deliverables/*` to `output/`.
3. Write `knowledge-base/index.md` from the notes, and link it from the root index.
4. Create `research/` and write a minimal plan and log from whatever the old files
   record. Do not invent a history the notes do not support.

Never rename the topic. Migrate, then continue in the new layout.

## When to split or merge topics

Split when the sub-questions stop sharing sources — that is the signal you have two
topics. Merge when two topics' notes cite the same documents repeatedly. Do not create a
topic per session; the topic is the subject, not the sitting.

## Outputs

Outputs are derived from the knowledge base, never re-researched. Load the
`research-outputs` skill for the four artifact types, the naming contract, the length
budgets, and the fresh-context review loop. Keep the editable Markdown beside the
rendered file, and record the reviewer's verdict in `output/<artifact>.review.md`.

## Anti-patterns

| Smell | Why it hurts |
| --- | --- |
| The root index contains the findings | Two indexes drift; nobody knows which is current |
| Round reports rewritten into a tidy story | The audit trail disappears; keep the process honest |
| The index is written only at the end | A budget or provider failure leaves notes with no answer |
| `sources/` full of pasted articles | No digest happened; the reader must re-read everything |
| An index with no citations | Unfalsifiable; indistinguishable from a plausible guess |
| A telegraphic, citation-dense index | Structurally complete, unreadable in practice |
| A note with no URL or access date | Cannot be rechecked or dated |
| A cited web source with no raw excerpt | Link rot makes the claim unauditable |
| Contradictions averaged into one claim | Fabricates a consensus that does not exist |
| `raw/` edited in place | Destroys the audit trail the note depends on |
| A hand-patched PDF | Source and artifact diverge within a week |
| A topic per session | Splinters provenance across directories |
